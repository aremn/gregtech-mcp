"""A full run: fresh world, Referee, and Player episodes until the budget or a stop condition."""

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from . import desktop, judge
from .config import ROOT, Config
from .config import load as load_config
from .game import Game
from .player import EpisodeResult, RunPaths, run_episode, write_mcp_config
from .recorder import Recorder
from .stall import Stall
from huygens import changes, general
from huygens.card import card as memory_card, note_tools
from huygens.curator import curate, needs_migration, retro
from huygens.store import Memory

CHANGES_FILE = ROOT / "player" / "CHANGES.md"  # what changed in the Player's tools, announced once per session
RATE_LIMIT_FALLBACK_WAIT_S = 15 * 60
MAX_FAILED_EPISODES = 3
IDLE_EPISODE_CALLS = 10
IDLE_EPISODE_S = 60
IDLE_EPISODE_ACTIONS = 3  # an episode with fewer calls that act on the world is near-empty
MAX_IDLE_EPISODES = 3
MIN_EPISODE_S = 120  # do not start an episode with less budget than this left
NETWORK_WAIT_MAX_S = 12 * 3600  # an outage longer than this ends the run
NETWORK_CHECK_S = 60  # how often a running episode checks that the Claude API is reachable
GAME_BUSY_MAX_S = 300  # a client whose process is alive may not answer for this long before it is restarted
PLANNING_PROMPT = ROOT / "player" / "PLANNING.md"
SESSION_PLANNING_PROMPT = ROOT / "player" / "PLANNING-SESSION.md"  # before each later session of a campaign


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


DEFAULT_BUDGET_MIN = 120
DEFAULT_STALL_MIN = 90
# Stall on production (docs/RULES.md): no growth of what the base can produce for this long makes a candidate, which
# the stall judge looks at (arena/judge.py). Long on purpose: a false stop costs a session.
PRODUCTION_STALL_MIN = 300
# Milestone rulesets (docs/RULES.md): v1 from the snapshot (machine names), v2 from the production ledger.
MILESTONE_FILES = {"v1": ROOT / "referee" / "milestones.json", "v2": ROOT / "referee" / "milestones_v2.json"}


def session_options(opts, prev: dict | None, log) -> dict:
    """The milestone ruleset and the stall settings of a run or session, into `opts`. `prev` is the run.json of the
    session this one continues (or of this run, resumed); None for a new run. Returns what else run.json records.

    A new run: ruleset v2, stall on production (300 min, judge on); a v1 run stalls on progress (90 min, no judge).
    A later session keeps the ruleset and stall settings unless given; the stall mode "quests" is gone and becomes
    "production"."""
    extra = {}
    if prev is None:
        opts.milestones = getattr(opts, "milestones", None) or "v2"
    else:
        before = prev.get("milestones", "v1")
        if getattr(opts, "milestones", None) and opts.milestones != before:
            log(f"milestone ruleset changed from {before} to {opts.milestones}")
            extra["milestones_changed_from"] = before
        opts.milestones = getattr(opts, "milestones", None) or before
    prev_on = prev.get("stall_on") if prev else None
    if prev_on == "quests":
        log("the quest stall rule is gone: this session stalls on production (with the stall judge)")
    if opts.stall_on is None:
        opts.stall_on = ("production" if prev_on == "quests" else prev_on) or (
            "production" if opts.milestones == "v2" else "progress")
    same = bool(prev) and prev.get("stall_on") == opts.stall_on
    if opts.stall_min is None:
        opts.stall_min = prev["stall_min"] if same and "stall_min" in prev else (
            PRODUCTION_STALL_MIN if opts.stall_on == "production" else DEFAULT_STALL_MIN)
    if getattr(opts, "stall_judge", None) is None:
        opts.stall_judge = (prev.get("stall_judge") if same else None) or (
            "on" if opts.stall_on == "production" else "off")
    return extra


# Run names (docs/RUNS.md): <code>-<budget hours>h-<number>[-<session>|-<letter>]; a long run always carries its
# session number, from 1, so a video part (<run>-<k>) never looks like a session; test runs start with test- or dev-.
RUN_ID = re.compile(r"^(trial|pair|short)-\d+h-\d+(-\d+|-[a-z])?$|^long-\d+h-\d+-\d+$|^(test|dev)-[a-z0-9-]+$")


def check_run_id(cfg: Config, run_id: str):
    """A run name follows the taxonomy and is never reused: not by a run on this machine, not by a published one."""
    if not RUN_ID.match(run_id):
        raise SystemExit(f"run id {run_id!r} does not follow docs/RUNS.md: <code>-<hours>h-<number>[-<session>|-<letter>]"
                         " with code trial, pair, short or long (long always with its session, from 1; test-/dev- for throwaway runs)")
    if (ROOT / "runs" / run_id).exists():
        raise SystemExit(f"run id {run_id} is already taken by a published run (runs/{run_id})")
    from .registry import listed_ids
    if run_id in listed_ids():
        raise SystemExit(f"run id {run_id} is already in the registry (docs/RUNS.md)")

# What the Player is told about the ruleset (docs/RULES.md).
RULES_NOTE = {
    "pack": ("Rules: as the pack's author allows, keepInventory is on (you keep your items when you die) and you may "
             "teleport to your own marks (`set_mark`, `teleport`: your named marks, death point, spawn, places you "
             "have been, veins on your map)."),
    "strict": "Rules: strict (no keepInventory, no teleport): when you die your items stay where you died.",
}


class Run:
    _referee_state: dict = {"milestones": {}, "progress_events": 0}  # the last one read

    def __init__(self, cfg: Config, opts):
        self.cfg = cfg
        self.opts = opts
        self.id = opts.id or datetime.now().strftime("%Y%m%d-%H%M%S")
        self.paths = RunPaths(cfg.runs_root / self.id)
        self.session_started = datetime.now()
        self.resumed = bool(getattr(opts, "resume", False))
        if self.resumed and not (self.paths.root / "summary.json").exists():
            close_crashed(cfg, self.id)  # its orchestrator was killed outright
        if self.paths.root.exists() and not self.resumed:
            raise SystemExit(f"run {self.id} already exists at {self.paths.root}")
        if not self.resumed:
            check_run_id(cfg, self.id)
        self.paths.make()
        self.log_file = open(self.paths.root / "orchestrator.log", "a", encoding="utf-8")
        self.game = Game(cfg, log=self.log)
        self.recorder = Recorder(cfg.recording, self.id, log=self.log, obs=cfg.obs)
        self.world = f"arena-{self.id}"

    def log(self, msg: str):
        line = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
        print(line, flush=True)
        self.log_file.write(line + "\n")
        self.log_file.flush()

    # ------------------------------------------------------------ setup

    def discard(self):
        """The run was refused before it began: its folder would keep the id taken."""
        self.log_file.close()
        shutil.rmtree(self.paths.root)

    def prepare(self):
        cap = self.cfg.max_budget_min
        if cap is not None and self.opts.budget_min > cap:
            raise SystemExit(f"budget {self.opts.budget_min} min exceeds max_budget_min {cap} in arena.local.json; "
                             "longer runs need the machine owner's approval")
        dirty = clean_tree(self.opts.dev)
        with_knowledge = self.opts.category == "experience"
        # The general level of memory (huygens/general.py) goes into the Player's own memory (load_general); the old
        # markdown knowledge base is copied only while there is no general level yet.
        self.general_in_memory = with_knowledge and general.exists()
        if with_knowledge and not self.general_in_memory:
            shutil.copytree(ROOT / "knowledge", self.paths.knowledge, dirs_exist_ok=True)
        run = {
            "id": self.id, "world": self.world, "category": self.opts.category, "rules": self.opts.rules,
            "official": not dirty and not self.opts.dev,
            "commit": git("rev-parse", "HEAD"), "dirty": dirty,
            "knowledge_commit": git("log", "-1", "--format=%H", "--", "knowledge") if with_knowledge else None,
            "seed": self.opts.seed, "difficulty": self.opts.difficulty, "model": self.opts.model,
            "budget_min": self.opts.budget_min, "stall_min": self.opts.stall_min, "stall_on": self.opts.stall_on,
            "stall_judge": self.opts.stall_judge, "milestones": self.opts.milestones,
            "episode_actions": self.opts.episode_actions, "effort": self.opts.effort,
            "slot": self.cfg.slot, "partner": getattr(self.opts, "partner", None),
            "started": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        (self.paths.root / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
        with_knowledge = with_knowledge and not self.general_in_memory
        write_mcp_config(self.cfg, self.paths, self.opts.episode_actions, with_knowledge, rules=self.opts.rules)
        self.with_knowledge = with_knowledge
        self.planned = False
        self.run_meta = run
        self.log(f"run {self.id} prepared at {self.paths.root} (official={run['official']})")
        if not getattr(self.opts, "continue_from", None):  # a campaign session loads it after copying the memory
            self.load_general()

    def load_general(self):
        """With experience: the general level's facts and skills into the Player's memory, linked to it (again after
        a campaign session has copied its predecessor's memory: what is new there comes in, the rest is refreshed)."""
        if not getattr(self, "general_in_memory", False) or needs_migration(self.paths.notes):
            return  # old notes are migrated first (plan()), then this runs again
        self.paths.notes.mkdir(parents=True, exist_ok=True)
        stats = general.import_into(Memory(self.paths.notes), general.general(), f"{self.id}#0")
        self.log(f"general level into memory: {stats['added']} added, {stats['refreshed']} refreshed")

    def prepare_resume(self) -> tuple[float, int]:
        """A new session of an ended run (a campaign day): same world, notes and protocol; the knowledge base is
        refreshed (the retro of the last session). Returns the active seconds and the episode number to go on from."""
        run = json.loads((self.paths.root / "run.json").read_text(encoding="utf-8"))
        ended = json.loads((self.paths.root / "summary.json").read_text(encoding="utf-8"))
        if run.get("slot", 1) != self.cfg.slot:
            raise SystemExit(f"{self.id} was played in slot {run.get('slot', 1)}; its world is there")
        run.setdefault("rules", "strict")  # runs from before the option, as the Referee reads them
        cap = self.cfg.max_budget_min
        if self.opts.budget_min is not None and cap is not None and self.opts.budget_min > cap:
            raise SystemExit(f"budget {self.opts.budget_min} min exceeds max_budget_min {cap} in arena.local.json")
        dirty = clean_tree(self.opts.dev)
        if dirty or self.opts.dev:
            run["official"] = False
        sessions = run.setdefault("sessions", [])
        n = len(sessions) + 2
        (self.paths.root / "summary.json").rename(self.paths.root / f"summary-session{n - 1}.json")
        for leftover in ("referee.stop", "stop"):
            (self.paths.root / leftover).unlink(missing_ok=True)
        # The run's own settings; only the budget (total active minutes over all sessions) may be raised.
        for key in ("category", "rules", "episode_actions", "effort", "model", "difficulty"):
            setattr(self.opts, key, run.get(key, getattr(self.opts, key)))
        run.update(session_options(self.opts, run, self.log))
        run.update({"stall_min": self.opts.stall_min, "stall_on": self.opts.stall_on,
                    "stall_judge": self.opts.stall_judge, "milestones": self.opts.milestones})
        if self.opts.budget_min is None:
            self.opts.budget_min = run["budget_min"]
        run["budget_min"] = self.opts.budget_min
        with_knowledge = self.opts.category == "experience"
        self.general_in_memory = with_knowledge and general.exists()
        if with_knowledge and not self.general_in_memory:
            shutil.rmtree(self.paths.knowledge, ignore_errors=True)
            shutil.copytree(ROOT / "knowledge", self.paths.knowledge)
        sessions.append({
            "session": n, "started": datetime.now().astimezone().isoformat(timespec="seconds"),
            "commit": git("rev-parse", "HEAD"), "dirty": dirty,
            "knowledge_commit": git("log", "-1", "--format=%H", "--", "knowledge") if with_knowledge else None,
            "active_minutes_before": ended.get("active_minutes"), "previous_end": ended.get("end_reason"),
        })
        (self.paths.root / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
        with_knowledge = with_knowledge and not self.general_in_memory
        write_mcp_config(self.cfg, self.paths, self.opts.episode_actions, with_knowledge, rules=self.opts.rules)
        self.with_knowledge = with_knowledge
        self.load_general()
        self.planned = True
        self.run_meta = run
        self.world = run["world"]
        log_text = (self.paths.root / "orchestrator.log").read_text(encoding="utf-8")
        self.recorder.part = log_text.count("recording to ")  # the next segment continues the numbering
        episodes = last_episode(self.paths.episodes) + 1
        self.first_resumed_episode = episodes
        active_s = float(ended.get("active_minutes", 0)) * 60
        self.log(f"resuming run {self.id}: session {n} from {active_s / 60:.1f} active min, episode {episodes}, "
                 f"budget {self.opts.budget_min} min (previous session ended: {ended.get('end_reason')})")
        return active_s, episodes

    def prepare_continue(self, prev_id: str):
        """A campaign session: a new run that goes on in the world of an ended run, with its notes and the Referee's
        record of what was reached; the new protocol's first entry names the previous run and its last hash."""
        prev = self.cfg.runs_root / prev_id
        if not (prev / "summary.json").exists():
            # Its orchestrator was killed outright (no chance to end the run): close it now.
            self.log(f"{prev_id} has no summary; closing it as crashed")
            close_crashed(self.cfg, prev_id)
        prev_run = json.loads((prev / "run.json").read_text(encoding="utf-8"))
        prev_summary = json.loads((prev / "summary.json").read_text(encoding="utf-8"))
        if prev_run.get("slot", 1) != self.cfg.slot:
            raise SystemExit(f"{prev_id} was played in slot {prev_run.get('slot', 1)}; its world is there")
        prev_run.setdefault("rules", "strict")  # runs from before the option, as the Referee reads them
        # A campaign keeps its conditions: these always come from the previous session, and a different value on the
        # command line (or its default) is ignored, said in the log so that nobody believes it applied.
        for key in ("category", "rules", "episode_actions", "effort", "model", "difficulty"):
            if key in prev_run:
                if getattr(self.opts, key, None) not in (None, prev_run[key]):
                    self.log(f"{key}: {prev_run[key]} as in {prev_id} (the command line's {getattr(self.opts, key)} "
                             "is ignored in a continued session)")
                setattr(self.opts, key, prev_run[key])
        # The ruleset and the stall settings go on from the previous session; given on the command line, they win.
        extra = session_options(self.opts, prev_run, self.log)
        if self.opts.budget_min is None:
            self.opts.budget_min = prev_run["budget_min"]
        last_hash = None
        for line in (prev / "protocol.jsonl").read_text(encoding="utf-8").splitlines():
            last_hash = json.loads(line)["hash"]
        self.prepare()
        # Same world, the notes as they were, and what the Referee already saw (milestones are not awarded twice).
        self.world = prev_run["world"]
        # --memory-from: a memory the curator already built from these notes elsewhere (e.g. a migration tried on a
        # copy), so the session does not migrate the same notes twice.
        source = Path(self.opts.memory_from) if getattr(self.opts, "memory_from", None) else prev / "memory"
        if not (source / "huygens.json").exists() and source != prev / "memory":
            raise SystemExit(f"--memory-from {source}: no huygens.json there")
        shutil.copytree(source, self.paths.notes, dirs_exist_ok=True)
        self.load_general()
        if (prev / "referee_state.json").exists():
            state = json.loads((prev / "referee_state.json").read_text(encoding="utf-8"))
            state["violations"] = []  # a new protocol; teleports_seen stays, or old teleports would be logged again
            for key in ("judge_seen", "session_marked"):  # verdicts and sessions are numbered from 1 in every run
                state.pop(key, None)
            (self.paths.root / "referee_state.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
        self.run_meta.update({
            "world": self.world, "seed_value": prev_run.get("seed_value"),
            "continues": {"run": prev_id, "protocol_last_hash": last_hash,
                          "active_minutes": prev_summary.get("active_minutes"),
                          "end_reason": prev_summary.get("end_reason")},
            **extra,
        })
        if source != prev / "memory":
            self.run_meta["memory_from"] = source.parent.name  # where the memory came from instead of prev
        (self.paths.root / "run.json").write_text(json.dumps(self.run_meta, indent=2), encoding="utf-8")
        # The session starts with its own planning episode (play() runs it) and its own budget from zero.
        self.continued = True
        self.first_resumed_episode = 1
        self.log(f"run {self.id} continues {prev_id} in world {self.world} (it ended {prev_summary.get('end_reason')} "
                 f"at {prev_summary.get('active_minutes')} active min); budget {self.opts.budget_min} min")

    def campaign(self) -> list[dict]:
        """The earlier sessions of this campaign, oldest first: run, active minutes, end, milestones reached in it."""
        chain, run_id = [], (self.run_meta.get("continues") or {}).get("run")
        while run_id:
            d = self.cfg.runs_root / run_id
            run = json.loads((d / "run.json").read_text(encoding="utf-8"))
            summary = json.loads((d / "summary.json").read_text(encoding="utf-8"))
            chain.append({"run": run_id, "active_minutes": summary.get("active_minutes"),
                          "end_reason": summary.get("end_reason"), "milestones": summary.get("milestones") or {},
                          "ruleset": run.get("milestones", "v1")})
            run_id = (run.get("continues") or {}).get("run")
        chain.reverse()
        seen: set[str] = set()
        for s in chain:  # a later session's record includes what earlier ones reached
            s["new"] = [f"{k} ({v['name']})" for k, v in s["milestones"].items() if k not in seen]
            seen.update(s["milestones"])
        return chain

    def resume_world(self):
        if self.game.api("GET", "/ping") is not None:
            self.game.kill()
            time.sleep(5)
        self.game.ensure_running(on_window=self.recorder.start, env=self.recorder.launch_env())
        self.follow_window()
        self.game.load_world(self.world)
        self.game.pause()
        self.log(f"world {self.world} loaded; paused until the Player starts")
        self.follow_window()

    def start_world(self):
        # Always a fresh client, recorded from its first window: the video then shows the title screen,
        # world creation with its seed and generation, so a random seed is verifiably random.
        if self.game.api("GET", "/ping") is not None:
            self.log("restarting the client so the recording covers launch and world creation")
            self.game.kill()
            time.sleep(5)
        self.game.ensure_running(on_window=self.recorder.start, env=self.recorder.launch_env())
        self.follow_window()
        res = self.game.create_world(self.world, self.opts.seed, self.opts.difficulty,
                                     keep_inventory=self.opts.rules == "pack")
        self.run_meta["seed_value"] = res.get("seed")
        (self.paths.root / "run.json").write_text(json.dumps(self.run_meta, indent=2), encoding="utf-8")
        self.game.pause()
        self.log(f"world {self.world} created, seed {res.get('seed')}; paused until the Player starts")
        self.follow_window()

    def follow_window(self):
        """Keeps recording the game window; starts a new segment if the client replaced it."""
        hwnd = self.game.window_handle()
        if hwnd and hwnd != self.recorder.hwnd:
            self.recorder.start(hwnd)

    def start_broadcast(self):
        """With OBS configured, a child process keeps the broadcast's scene in step with this run (arena.stream)."""
        self.broadcast = None
        if not self.cfg.obs or getattr(self.opts, "no_broadcast", False):
            return
        self.broadcast = subprocess.Popen(
            [sys.executable, "-u", "-m", "arena", "stream", "watch", self.id], cwd=ROOT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), stdin=subprocess.DEVNULL,
            stdout=open(self.cfg.runs_root / f"{self.id}.stream.log", "a", encoding="utf-8"), stderr=subprocess.STDOUT)
        self.log(f"broadcast scenes follow this run (pid {self.broadcast.pid})")

    def stop_broadcast(self):
        if getattr(self, "broadcast", None) is not None:
            time.sleep(3)  # it polls every 2 s: let it put up the end card first
            self.broadcast.terminate()

    def start_referee(self):
        self.referee = subprocess.Popen(
            [sys.executable, "-m", "referee", "--run-dir", str(self.paths.root), "--port", str(self.cfg.api_port)],
            cwd=ROOT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            stdout=open(self.paths.root / "referee.log", "a"), stderr=subprocess.STDOUT)
        self.log(f"referee started (pid {self.referee.pid})")

    # ------------------------------------------------------------ status

    def referee_state(self) -> dict:
        path = self.paths.root / "referee_state.json"
        try:
            self._referee_state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass  # not there yet, or the Referee is writing it: counts that drop to 0 would look like growth
        return self._referee_state

    def write_status(self, episode: int, active_s: float, wrap_up: bool = False):
        ref = self.referee_state()
        # status.json is read by the Player's MCP server (run_info shows part of it; the memory tools take the run,
        # episode and minute from it). Nothing about how the session is judged goes in here: that is in
        # operator_status.json, which the MCP server never reads.
        status = {
            "run": self.id, "category": self.opts.category, "session": self.session_no(), "episode": episode,
            "active_minutes_used": round(active_s / 60, 1), "active_minutes_budget": self.opts.budget_min,
            "milestones_reached": [f"{k}: {v['name']}" for k, v in ref.get("milestones", {}).items()],
            "wrap_up": wrap_up,
            # Minutes since the Player last wrote a line of text; the MCP server reminds it past a few minutes.
            "quiet_min": round((time.monotonic() - self.last_text) / 60, 1) if getattr(self, "last_text", None) else 0,
        }
        self.paths.status.write_text(json.dumps(status, indent=2), encoding="utf-8")
        stall = getattr(self, "stall", None)
        operator = {
            "run": self.id, "episode": episode, "active_minutes_used": round(active_s / 60, 1),
            "milestones_ruleset": getattr(self.opts, "milestones", None),
            "milestones_shadow": list(ref.get("milestones_shadow", {})),
            "stall_on": self.opts.stall_on, "stall_min": self.opts.stall_min,
            "stall_judge": getattr(self.opts, "stall_judge", None),
            "growth_events": ref.get("growth_events", 0), "last_growth": ref.get("last_growth"),
            "minutes_without_growth": round(stall.quiet(active_s) / 60, 1) if stall else None,
            "judge_verdicts": getattr(self, "judge_verdicts", []),
            "quests_this_session": len(set(ref.get("quests_done", [])) - getattr(self, "quests_at_start", set())),
        }
        (self.paths.root / "operator_status.json").write_text(json.dumps(operator, indent=2), encoding="utf-8")
        self.last_status = (episode, active_s)

    def session_no(self) -> int:
        """Which session of the campaign (or of the resumed run) this is; 1 for a new run."""
        if not hasattr(self, "_session_no"):
            if getattr(self, "continued", False):
                self._session_no = len(self.campaign()) + 1
            elif getattr(self, "resumed", False) and self.run_meta.get("sessions"):
                self._session_no = self.run_meta["sessions"][-1].get("session", 1)
            else:
                self._session_no = 1
        return self._session_no

    def hud_status(self, episode: int, active_s: float):
        ref = self.referee_state().get("milestones", {})
        last = f" · {list(ref)[-1]} {list(ref.values())[-1]['name']}" if ref else ""
        seed = self.run_meta.get("seed_value")
        self.game.api("POST", "/hud", {"status": f"Episode {episode} · {active_s / 60:.0f}/{self.opts.budget_min} min"
                                                 f"{last}{self.activity_line()}", "seed": str(seed), "run": self.id},
                      timeout=3)

    ACTIVITY_SHOWN_AFTER_S = 8  # a pause shorter than this is not worth a line
    MEMORY_KINDS = {"journal_write": "updating its journal", "place_note": "writing down what it knows about the world",
                    "fact_add": "noting a lesson", "fact_update": "noting a lesson", "skill_add": "packaging a skill",
                    "skill_update": "noting how a skill went", "now_set": "updating its plan",
                    "project_write": "updating its plan", "memory_read": "recalling", "memory_search": "recalling"}

    def on_activity(self, what: str | None):
        """What the Player is busy with while nothing shows on screen (from the message being written)."""
        if what is None:
            self.activity = None
            return
        if what == "thinking":
            label = "thinking"
        elif what in self.MEMORY_KINDS:
            label = self.MEMORY_KINDS[what]
        elif what in ("knowledge_read", "knowledge_list"):
            label = "reading the knowledge base"
        elif what in ("recipes", "uses", "search_items", "multiblock", "quests", "item_info"):
            label = "looking things up"
        else:
            label = "deciding what to do next"
        started = self.activity[1] if getattr(self, "activity", None) and self.activity[0] == label else time.monotonic()
        self.activity = (label, started)

    def next_turn(self):
        self.turn = getattr(self, "turn", 0) + 1
        (self.paths.root / "turn").write_text(str(self.turn), encoding="utf-8")

    def activity_line(self) -> str:
        act = getattr(self, "activity", None)
        if not act:
            return ""
        quiet = time.monotonic() - act[1]
        return f" · {act[0]}... {quiet:.0f} s" if quiet >= self.ACTIVITY_SHOWN_AFTER_S else ""

    def progress_count(self) -> int:
        """What the stall rule counts: every progress event (stall_on "progress"), or growth of what the base can
        produce (stall_on "production": a milestone, or a first recipe or item near the tier frontier)."""
        ref = self.referee_state()
        if getattr(self.opts, "stall_on", "progress") == "production":
            return ref.get("growth_events", 0)
        return ref.get("progress_events", 0)

    def watch_session(self, ref: dict | None = None):
        """Operator lines: what counted as growth (production mode) and every quest completed, with the count this
        session. Quests stop nothing."""
        ref = ref if ref is not None else self.referee_state()
        done = set(ref.get("quests_done", []))
        if not hasattr(self, "quests_at_start"):
            self.quests_at_start, self.quests_known = set(done), set(done)
        for q in sorted(done - self.quests_known):
            self.log(f"quest completed: {q} ({len(done - self.quests_at_start)} this session)")
        self.quests_known = done
        if self.opts.stall_on == "production":
            last = (ref.get("last_growth") or {}).get("what")
            if ref.get("growth_events", 0) != getattr(self, "growth_logged", None):
                if hasattr(self, "growth_logged") and last:
                    self.log(f"growth: {last}")
                self.growth_logged = ref.get("growth_events", 0)

    def hud_intent(self, text: str):
        # First line only: the Player's short statement of what it is doing and why.
        self.last_text = time.monotonic()
        line = text.splitlines()[0].strip()
        self.game.api("POST", "/hud", {"intent": line[:400]}, timeout=3)  # the HUD wraps it to up to 8 lines

    def episode_prompt(self, n: int, active_s: float) -> str:
        ref = self.referee_state()
        reached = ", ".join(f"{k} ({v['name']})" for k, v in ref.get("milestones", {}).items()) or "none yet"
        continued = getattr(self, "continued", False)
        first_of_session = (continued and n == 1) or (self.resumed and n == getattr(self, "first_resumed_episode", -1))
        if continued and n == 1:
            start = ("A new session of this campaign: the world is as you left it. Before it you took stock and wrote "
                     "this session's plan into your memory." if self.planned else
                     "A new session of this campaign: the world and your memory are as you left them. The knowledge "
                     "base was updated after the last session.")
        elif self.resumed and n == getattr(self, "first_resumed_episode", -1):
            start = ("A new session of this run: the world and your memory are as you left them. The knowledge base "
                     "was updated after the last session.")
        elif n > 1:
            start = "Your memory is below: it is all you remember."
        elif self.planned:
            start = "This is a brand-new world. Before the run you read the quest book and wrote a plan into your memory."
        else:
            start = "This is a brand-new world and your memory is empty."
        return "\n".join([
            f"Episode {n}.",
            f"Active time used: {active_s / 60:.0f} of {self.opts.budget_min} minutes"
            + (f" (session {len(self.campaign()) + 1} of a campaign: this budget is the session's, and the world and "
               "your memory carries over to the next one; build to last, but the time every milestone takes is measured)."
               if continued else "."),
            f"Milestones reached: {reached}.",
            RULES_NOTE[self.opts.rules],
            start,
            *(["", news] if first_of_session and (news := self.tool_changes()) else []),
            "",
            self.memory_card(),
        ])

    def tool_changes(self) -> str:
        """What changed in the Player's tools since its last session (player/CHANGES.md, written by the Developer):
        told once, at the start of a session (planning and its first episode), and only when there is something."""
        if hasattr(self, "_tool_changes"):
            return self._tool_changes
        entries = changes.parse(CHANGES_FILE)
        since = None
        if getattr(self, "continued", False):
            prev = self.cfg.runs_root / self.run_meta["continues"]["run"] / "run.json"
            since = json.loads(prev.read_text(encoding="utf-8")).get("changes_seen", "") if prev.exists() else ""
        elif self.resumed:
            since = self.run_meta.get("changes_seen", "")
        # A brand-new run starts from the tools as they are: nothing to announce, but later sessions count from here.
        self._tool_changes = changes.render(entries, since) if since is not None else ""
        return self._tool_changes

    def remember_tools(self):
        """Saves which tools the Player has had, before a prompt is built. Building a prompt writes nothing: a seance
        rebuilds the prompts of finished runs."""
        self.tool_changes()  # what is new since the last session, before all of it is marked as seen
        if entries := changes.parse(CHANGES_FILE):
            self.run_meta["changes_seen"] = entries[-1][0]
            (self.paths.root / "run.json").write_text(json.dumps(self.run_meta, indent=2), encoding="utf-8")
        mine, theirs, _ = self.transcripts()
        try:
            # When each game tool first showed up: the curator looks for entries a newer tool made obsolete.
            note_tools(Memory(self.paths.notes), (mine or theirs or [None])[-1], (theirs or mine or [None])[0])
        except Exception as e:  # noqa: BLE001 - the run can go on without it
            self.log(f"the tool list was not saved: {e}")

    def transcripts(self) -> tuple[list[Path], list[Path], list[Path]]:
        """This run's episodes, those of the session it continues, and the played ones to look back at."""
        mine = sorted(self.paths.episodes.glob("ep-*.jsonl"))
        prev_run = (self.run_meta.get("continues") or {}).get("run") if getattr(self, "continued", False) else None
        theirs = sorted((self.cfg.runs_root / prev_run / "episodes").glob("ep-*.jsonl")) if prev_run else []
        played = [p for p in mine if "-plan-" not in p.name] or [p for p in theirs if "-plan-" not in p.name]
        return mine, theirs, played

    def memory_card(self) -> str:
        """The Player's memory as the episode starts: built by a script (huygens/card.py), not by a model."""
        _, _, played = self.transcripts()
        try:
            mem = Memory(self.paths.notes)
            return memory_card(mem, played[-1] if played else None)
        except Exception as e:  # noqa: BLE001 - a broken card must not stop the run; the tools still read memory
            self.log(f"memory card failed: {e}")
            return "# Your memory\n(memory_read shows it)"

    # ------------------------------------------------------------ planning

    def planning_prompt(self) -> str:
        ruleset = getattr(self.opts, "milestones", None) or "v1"
        milestones = json.loads(MILESTONE_FILES[ruleset].read_text(encoding="utf-8"))
        extra = {}
        if getattr(self, "continued", False):
            chain = self.campaign()
            # Sessions scored with another set of milestones are not listed by milestone: their names would only
            # confuse (and v1's names say how they were checked).
            extra = {"session": len(chain) + 1, "history": "\n".join(
                f"- session {i}: {s['active_minutes']} active minutes, ended by {s['end_reason']}; "
                + (f"milestones reached: {', '.join(s['new']) or 'none'}" if s.get("ruleset", "v1") == ruleset
                   else "its milestones were counted under an earlier set")
                for i, s in enumerate(chain, 1))}
        template = SESSION_PLANNING_PROMPT if extra else PLANNING_PROMPT
        return template.read_text(encoding="utf-8").format(
            budget=self.opts.budget_min, plan_min=self.opts.plan_min, **extra,
            milestones="\n".join(f"- {m['id']}: {m['name']}" for m in milestones),
            knowledge=("What earlier Players in this pack verified is in your memory: facts and skills marked as from "
                       "earlier runs." if getattr(self, "general_in_memory", False) else
                       "A knowledge base written by earlier Players in this pack is available (`knowledge_list`, "
                       "`knowledge_read`)." if self.with_knowledge else "There is no knowledge base in this category.")
            + " " + RULES_NOTE[self.opts.rules]) + (f"\n\n{news}" if (news := self.tool_changes()) else "") \
            + "\n\n" + self.memory_card()

    def plan(self) -> float:
        """Episode 0: with the game paused, the Player reads the quest book (and the knowledge base) and writes
        a plan into its memory. Its time counts as active time. Returns the seconds used.
        A campaign session first lets the curator sort the memory (huygens/curator.py); that time is not counted."""
        prev_run = (self.run_meta.get("continues") or {}).get("run")
        sorted_already = Memory(self.paths.notes).data.get("curated") == prev_run  # its retro sorted it at the end
        if getattr(self, "continued", False) and not getattr(self.opts, "no_curate", False) and not sorted_already:
            self.game.api("POST", "/hud", {"status": "Between sessions: the Player's memory is being sorted"}, timeout=3)
            try:
                curate(self.cfg, self.id, self.opts.model, migrate=needs_migration(self.paths.notes), log=self.log,
                      tool_changes=self.tool_changes())
            except Exception as e:  # noqa: BLE001 - the session can go on with the memory as it was
                self.log(f"curator failed: {e}")
            self.load_general()  # a memory migrated just now had no general facts yet
        if self.opts.plan_min <= 0:
            return 0.0
        write_mcp_config(self.cfg, self.paths, self.opts.episode_actions, self.with_knowledge, planning=True,
                         rules=self.opts.rules)
        self.write_status(0, 0.0)
        plan_min = min(self.opts.plan_min, self.opts.budget_min)  # its time counts
        cap_s = plan_min * 60
        started = time.monotonic()

        def should_stop():
            reason = None
            if self.stop_requested():
                reason = self.stop_reason()
            elif time.monotonic() - started >= cap_s:
                reason = "budget"
            self.write_status(0, time.monotonic() - started, wrap_up=bool(reason))
            self.game.guard_window()
            return reason

        before = self.plan_snapshot()  # a campaign session inherits one
        self.log(f"planning episode starting (up to {plan_min} min, game paused)")
        self.game.api("POST", "/hud", {"status": "Planning: reading the quest book (game paused)"}, timeout=3)
        transcript = self.paths.episodes / f"ep-000-plan-{datetime.now():%H%M%S}.jsonl"
        self.remember_tools()
        res = run_episode(self.cfg, self.paths, self.opts.model, self.planning_prompt(), transcript, should_stop,
                          on_text=self.hud_intent, effort=self.opts.effort,
                              on_activity=self.on_activity, on_turn=self.next_turn)
        self.record_episode(0, res)
        write_mcp_config(self.cfg, self.paths, self.opts.episode_actions, self.with_knowledge, rules=self.opts.rules)
        after = self.plan_snapshot()
        if after.strip() and after != before:
            # Kept for the retro: the plan as it was before the run met reality.
            (self.paths.root / "strategy-initial.md").write_text(after, encoding="utf-8")
            self.planned = True
        else:
            self.log("planning episode wrote no plan into memory")
        return res.seconds

    def retro(self):
        """After the run: its memory is sorted and what it verified goes into the general level (huygens/curator.py),
        audited and committed, with nobody to start or check it. Not after an interrupt, or with --no-retro."""
        summary = self.paths.root / "summary.json"
        end = json.loads(summary.read_text(encoding="utf-8")).get("end_reason") if summary.exists() else None
        if getattr(self.opts, "no_retro", False) or end in (None, "interrupted", "crashed"):
            self.log(f"retro skipped (end: {end})")
            return
        if not (self.paths.notes / "huygens.json").exists():
            return
        try:
            retro(self.cfg, self.id, self.opts.model, log=self.log)
        except Exception as e:  # noqa: BLE001 - the run is over; a failed retro is logged and can be run again
            self.log(f"retro failed: {e}; run it again with: python -m arena retro {self.id}")

    def plan_snapshot(self) -> str:
        """The plan in memory: the goal and next steps, and the `strategy` project."""
        mem = Memory(self.paths.notes)
        text = mem.render("now")
        if "strategy" in mem.data["projects"]:
            text += "\n\n" + mem.render("project:strategy")
        return text if (mem.data["now"]["goal"] or mem.data["projects"]) else ""

    # ------------------------------------------------------------ main loop

    def play(self, resume_from: tuple[float, int] | None = None):
        budget_s = self.opts.budget_min * 60
        stall_s = self.opts.stall_min * 60
        active_s = resume_from[0] if resume_from else self.plan()
        self.stall = Stall(stall_s, getattr(self.opts, "stall_judge", "off") == "on", self.progress_count(), active_s)
        self.watch_session()
        episode = resume_from[1] if resume_from else 1
        failures = 0
        idle_streak = 0
        idle_mark = self.referee_state().get("progress_events", 0)
        end_reason = None

        try:
            end_reason, active_s = self._play(budget_s, active_s, episode, failures, idle_streak, idle_mark, end_reason)
        except KeyboardInterrupt:
            # Ctrl+C, Ctrl+Break, a closed console: end the run the normal way, with the time counted so far.
            episode, active_s = getattr(self, "last_status", (episode, active_s))
            self.log(f"interrupted in episode {episode}; ending the run")
            end_reason = "interrupted"
        self.finish(end_reason or "budget", active_s)

    def _play(self, budget_s, active_s, episode, failures, idle_streak, idle_mark, end_reason):
        while active_s < budget_s:
            if self.stop_requested():
                end_reason = self.stop_reason()
                break
            # Between episodes, with the game paused: a window without growth is stopped, or put to the judge.
            self.stall.observe(self.progress_count(), active_s)
            if self.stall.due(active_s) and (not self.stall.judge or self.judge_stall(active_s)):
                end_reason = "stalled"
                break
            if budget_s - active_s < MIN_EPISODE_S:
                self.log(f"less than {MIN_EPISODE_S // 60} min of budget left; not starting another episode")
                break
            self.write_status(episode, active_s)
            self.game.resume()
            ep_started = time.monotonic()
            down_since: list[float] = []
            # Network outage inside an episode: the CLI keeps retrying; the game waits paused, and that time is
            # not active time. net = [seconds excluded so far, outage start or None, last check]
            net = [0.0, None, time.monotonic()]

            def excluded() -> float:
                return net[0] + (time.monotonic() - net[1] if net[1] is not None else 0.0)

            def should_stop():
                if time.monotonic() - net[2] >= NETWORK_CHECK_S:
                    net[2] = time.monotonic()
                    ok = self.network_ok()
                    if not ok and net[1] is None:
                        net[1] = time.monotonic()
                        self.game.pause()
                        self.log(f"episode {episode}: the Claude API is unreachable; game paused (not counted)")
                    elif ok and net[1] is not None:
                        net[0] += time.monotonic() - net[1]
                        net[1] = None
                        self.game.resume()
                        self.log(f"episode {episode}: network back; game resumed")
                now_active = active_s + (time.monotonic() - ep_started) - excluded()
                self.stall.observe(self.progress_count(), now_active)
                self.watch_session()
                reason = None
                self.game.guard_window()  # corner + input lock, in case anything undid them
                self.guard_referee()
                if self.stop_requested():
                    reason = self.stop_reason()
                elif now_active >= budget_s:
                    reason = "budget"
                elif stall := self.stall.during_episode(now_active):
                    reason = stall  # "stalled" (no judge), or "stall_check": the judge looks after this episode
                elif self.game.api("GET", "/ping", timeout=5) is None:
                    down_since.append(time.monotonic())
                    # A live client can be busy (long request, world save); only a vanished one is down quickly.
                    alive = desktop.listener_pid(self.cfg.api_port) is not None
                    if time.monotonic() - down_since[0] > (GAME_BUSY_MAX_S if alive else 60):
                        reason = "game_down"
                else:
                    down_since.clear()
                if reason:
                    self.log(f"episode {episode}: stop requested ({reason})")
                # Keep run_info current for the Player, not just at episode start.
                self.write_status(episode, now_active, wrap_up=bool(reason))
                self.hud_status(episode, now_active)
                return reason

            transcript = self.paths.episodes / f"ep-{episode:03d}-{datetime.now():%H%M%S}.jsonl"
            self.log(f"episode {episode} starting (active {active_s / 60:.1f} min)")
            self.hud_status(episode, active_s)
            # Baritone keeps selections for the whole session. A Player that does not remember an old selection ran
            # `sel cleararea` on it and wrecked its own base (pair-10h-2-a and -b), so each episode starts with none.
            self.game.api("POST", "/baritone", {"command": "sel clear"}, timeout=5)
            self.last_text = time.monotonic()
            self.remember_tools()
            res = run_episode(self.cfg, self.paths, self.opts.model, self.episode_prompt(episode, active_s),
                              transcript, should_stop, on_text=self.hud_intent, effort=self.opts.effort,
                              on_activity=self.on_activity, on_turn=self.next_turn)
            self.game.pause()
            self.record_episode(episode, res)
            self.restart_client_if_asked()
            if res.init.get("model") and "model_resolved" not in self.run_meta:
                self.run_meta["model_resolved"] = res.init["model"]
                self.run_meta["claude_code_version"] = res.init.get("claude_code_version")
                (self.paths.root / "run.json").write_text(json.dumps(self.run_meta, indent=2), encoding="utf-8")
            active_s += max(0.0, res.seconds - excluded())

            if res.stopped_by in ("budget", "stalled", "operator_stop", "partner_ended"):
                end_reason = res.stopped_by
                break
            if res.stopped_by == "game_down" or self.game.api("GET", "/ping", timeout=5) is None:
                self.recover()
            if res.rate_limited:
                wait = (res.reset_at - time.time() + 60) if res.reset_at else RATE_LIMIT_FALLBACK_WAIT_S
                wait = max(60.0, wait)
                self.log(f"rate limited; game paused, waiting {wait / 60:.0f} min (not counted)")
                until = time.monotonic() + wait
                while time.monotonic() < until and not self.stop_requested():
                    time.sleep(10)
                if self.stop_requested():
                    end_reason = self.stop_reason()
                    break
                episode += 1  # it has its transcript and its line in the index
                continue  # the wait itself is not counted

            if res.exit_code not in (0, None) and not self.network_ok():
                # The API or the proxy is unreachable: not the Player's failure. Wait with the game paused.
                if not self.wait_for_network():
                    end_reason = self.stop_reason() if self.stop_requested() else "network_down"
                    break
                episode += 1  # the failed session is over; the next one starts from the notes
                continue
            if res.exit_code not in (0, None) and res.tool_calls == 0:
                failures += 1
                if failures >= MAX_FAILED_EPISODES:
                    end_reason = "player_failing"
                    self.log(f"{failures} failed episodes in a row; last output: {res.result_text[:300]}")
                    break
            else:
                failures = 0
            # A Player that keeps yielding at once without progress only burns session start-ups.
            # pair-10h-1-a gave up on M2 and spent 10+ one-minute episodes only reading notes: count actions.
            near_empty = (res.tool_calls < IDLE_EPISODE_CALLS or res.seconds < IDLE_EPISODE_S
                          or res.acting_calls < IDLE_EPISODE_ACTIONS)
            if near_empty and self.referee_state().get("progress_events", 0) == idle_mark:
                idle_streak += 1
                if idle_streak >= MAX_IDLE_EPISODES:
                    end_reason = "player_idle"
                    self.log(f"{idle_streak} near-empty episodes in a row without progress; ending the run")
                    break
            else:
                idle_streak = 0
                idle_mark = self.referee_state().get("progress_events", 0)
            episode += 1
        return end_reason, active_s

    def record_episode(self, n: int, res: EpisodeResult):
        entry = {"episode": n, "seconds": round(res.seconds, 1), "exit": res.exit_code,
                 "tool_calls": res.tool_calls, "stopped_by": res.stopped_by,
                 "rate_limited": res.rate_limited, "is_error": res.is_error, "usage": res.usage,
                 "result": res.result_text[:2000]}
        with open(self.paths.episodes / "index.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        self.log(f"episode {n} ended after {res.seconds / 60:.1f} min, {res.tool_calls} tool calls, "
                 f"exit {res.exit_code}, stop {res.stopped_by}")

    def restart_client_if_asked(self):
        """`arena restart-client <run> [--install]`: between two episodes, a fresh client, optionally with the mod
        built meanwhile (so a tool fix need not wait for the end of a long run). Not counted as active time."""
        request = self.paths.root / "restart_client"
        if not request.exists():
            return
        install = request.read_text(encoding="utf-8").strip() == "install"
        request.unlink()
        self.log("restarting the client on request" + (" with the newly built mod" if install else ""))
        self.game.kill()
        time.sleep(5)
        if install:
            from .__main__ import install_mod
            self.log(install_mod(self.cfg))
        self.game.ensure_running(on_window=self.recorder.start, env=self.recorder.launch_env())
        self.game.load_world(self.world)
        self.game.pause()
        self.follow_window()

    def recover(self):
        self.log("game unreachable: restarting the client and reloading the world")
        self.game.kill()
        time.sleep(5)
        # The old window is gone: new video segment, and the new client writes a new sound file.
        self.game.ensure_running(on_window=self.recorder.start, env=self.recorder.launch_env())
        self.game.load_world(self.world)
        self.game.pause()
        self.follow_window()

    def judge_stall(self, active_s: float) -> bool:
        """A window without growth, between episodes (the game is paused, so this time is not counted): an isolated
        judge reads the game evidence (arena/judge.py). True ends the run as stalled; growth or unclear go on."""
        window_min = self.stall.quiet(active_s) / 60
        n = len(list((self.paths.root / "judge").glob("verdict-*.json"))) + 1
        self.log(f"stall judge: reviewing the last {window_min:.0f} active minutes without growth "
                 "(game paused; not counted)")
        self.game.api("POST", "/hud", {"status": "Between episodes: the referee reviews the session"}, timeout=3)
        now = datetime.now().astimezone()
        text = judge.dossier(self.paths.root, self.cfg.game_dir, self.stall.since_wall, now, window_min)
        record = judge.ask(self.cfg, self.paths.root, n, text, self.opts.model, self.opts.effort, window_min,
                           log=self.log)
        self.judge_verdicts = [*getattr(self, "judge_verdicts", []),
                               {"n": n, "verdict": record["verdict"], "active_min": round(active_s / 60, 1)}]
        if hasattr(self, "last_status"):
            self.write_status(*self.last_status)  # operator_status.json shows the verdict even if the run ends here
        if self.stall.after(record["verdict"], active_s):
            self.stall_verdict = {"n": n, "verdict": record["verdict"], "reasons": record["reasons"],
                                  "dossier": f"judge/dossier-{n}.md"}
            return True
        self.log(f"stall judge: the session goes on ({record['verdict']}); a new window starts")
        return False

    def guard_referee(self):
        """The referee is a separate process; if it died, start it again (its protocol chain continues)."""
        if self.referee.poll() is not None:
            self.log(f"referee exited with {self.referee.returncode}; restarting it")
            self.start_referee()

    def network_ok(self) -> bool:
        """Whether the Claude API answers at all (any HTTP status counts), through the configured proxy."""
        import urllib.error
        import urllib.request
        handlers = [urllib.request.ProxyHandler({"https": self.cfg.proxy, "http": self.cfg.proxy})] if self.cfg.proxy else []
        try:
            urllib.request.build_opener(*handlers).open("https://api.anthropic.com/", timeout=15)
            return True
        except urllib.error.HTTPError:
            return True
        except Exception:
            return False

    def wait_for_network(self) -> bool:
        """Game paused, poll with growing pauses (not counted as active time). False if it never came back."""
        started = time.monotonic()
        delay = 30
        self.log("the Claude API is unreachable; game paused, waiting for the network (not counted)")
        while time.monotonic() - started < NETWORK_WAIT_MAX_S:
            if self.stop_requested():
                return False
            time.sleep(delay)
            self.guard_referee()
            if self.network_ok():
                self.log(f"network back after {(time.monotonic() - started) / 60:.0f} min")
                return True
            delay = min(delay * 2, 600)
        self.log(f"network still down after {NETWORK_WAIT_MAX_S / 3600:.0f} h; ending the run")
        return False

    def stop_requested(self) -> bool:
        """`python -m arena stop <run>` drops this file; the run then ends cleanly with a summary."""
        return (self.paths.root / "stop").exists()

    def stop_reason(self) -> str:
        """The stop file may name its reason: a parallel run that ended writes "partner_ended"."""
        try:
            text = (self.paths.root / "stop").read_text(encoding="utf-8").strip()
        except OSError:
            text = ""
        return text.split()[0] if text else "operator_stop"

    # A run that ends on its own (budget, idle Player, stall, game down) leaves the partner playing: pair-10h-2-b
    # gave up with 19 minutes left and took 16 minutes from pair-10h-2-a. Only an operator stop or a crash ends both.
    STOPS_PARTNER = ("operator_stop", "crashed")

    def stop_partner(self, reason: str):
        """When this run is stopped by the operator or crashes, the partner gets a stop that still lets its Player
        write its final notes (the usual wrap-up of an episode)."""
        partner = getattr(self.opts, "partner", None)
        if not partner or reason not in self.STOPS_PARTNER:
            return
        other = self.cfg.runs_root / partner
        if other.exists() and not (other / "summary.json").exists() and not (other / "stop").exists():
            (other / "stop").write_text(f"partner_ended {self.id} ended ({reason})", encoding="utf-8")
            self.log(f"asked the parallel run {partner} to end")

    def post_run(self):
        """Starts the machine-local "post_run" command (e.g. video processing) with the run id, detached: it outlives
        the orchestrator and must not slow the next run's start."""
        if not self.cfg.post_run or getattr(self.opts, "no_post_run", False):
            return
        if not self.recorder.files:  # the post-run command processes the run's video; nothing was recorded
            self.log("post-run skipped: no recording")
            return
        flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        out = open(self.cfg.runs_root / f"{self.id}.post_run.log", "a", encoding="utf-8")  # outside the published run dir
        cmd = [*self.cfg.post_run, self.id]
        for extra in (0x01000000, 0):  # CREATE_BREAKAWAY_FROM_JOB when the job allows it
            try:
                subprocess.Popen(cmd, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                 creationflags=flags | extra)
                self.log(f"post-run started: {' '.join(cmd)}")
                return
            except OSError as e:
                err = e
        self.log(f"post-run could not start: {err}")

    def copy_action_log(self):
        """The mod logs every API call per day and game instance (<game_dir>/arena/logs/actions-<date>.jsonl); this
        session's part goes into the run folder (actions.jsonl), so the evidence travels with the run."""
        logs = self.cfg.game_dir / "arena" / "logs"
        since = self.session_started.strftime("%Y-%m-%dT%H:%M:%S")
        lines = []
        for f in sorted(logs.glob("actions-*.jsonl")):
            if f.stem.removeprefix("actions-") < self.session_started.strftime("%Y-%m-%d"):
                continue
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                m = re.match(r'\{"ts":"([0-9T:-]{19})', line)
                if m and m.group(1) >= since:
                    lines.append(line)
        if lines:
            with open(self.paths.root / "actions.jsonl", "a", encoding="utf-8") as out:
                out.write("\n".join(lines) + "\n")
        self.log(f"mod action log: {len(lines)} calls copied into actions.jsonl")

    def finish(self, reason: str, active_s: float):
        self.game.api("POST", "/hud", {"clear": True}, timeout=3)
        self.game.pause()  # the recording is finished after the client closes (see start())
        self.game.set_locked(False)
        (self.paths.root / "referee.stop").touch()
        try:
            self.referee.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self.referee.kill()
        ref = self.referee_state()
        summary = {
            "run": self.id, "end_reason": reason, "episodes": last_episode(self.paths.episodes),
            "active_minutes": round(active_s / 60, 1), "budget_minutes": self.opts.budget_min,
            "milestones": ref.get("milestones", {}), "violations": ref.get("violations", []),
            "official": self.run_meta["official"],
            "recordings": [Path(f).name for f in self.recorder.files],
            "milestones_ruleset": ref.get("milestones_ruleset", getattr(self.opts, "milestones", None)),
            "milestones_shadow": ref.get("milestones_shadow", {}),
        }
        if getattr(self, "stall_verdict", None):
            summary["stall_judge"] = self.stall_verdict
        (self.paths.root / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        try:
            self.copy_action_log()
        except OSError as e:
            self.log(f"mod action log not copied: {e}")
        self.log(f"run finished: {reason}; milestones {list(summary['milestones'])}; "
                 f"violations {len(summary['violations'])}")
        self.stop_partner(reason)


def clean_tree(dev: bool) -> bool:
    """Whether the working tree is dirty; then only --dev lets a session start, and the run is unofficial."""
    dirty = bool(git("status", "--porcelain"))
    if dirty and not dev:
        raise SystemExit("working tree is dirty: commit first, or pass --dev for an unofficial run")
    return dirty


def last_episode(folder: Path) -> int:
    """The number of the last episode that was started; planning is episode 0."""
    return max((int(f.name[3:6]) for f in folder.glob("ep-*.jsonl")), default=0)


def close_crashed(cfg: Config, run_id: str):
    """Ends a run whose orchestrator died (a crash, a killed terminal) so that it can be continued: the world is saved
    and the client closed, the unfinished video segment goes into the manifest, and summary.json says "crashed".
    The protocol has no run_end: the Referee died with the orchestrator, and the next session's run_start names
    this protocol's last hash."""
    root = cfg.runs_root / run_id
    if (root / "summary.json").exists():
        raise SystemExit(f"run {run_id} has already ended")
    status_file = root / "status.json"
    if not status_file.exists():
        raise SystemExit(f"no status.json in {root}: nothing to close")
    alive = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match "
                            "'arena run.*--id\"?[ =]+\"?" + re.escape(run_id) + "(\"|\\s|$)' } | Select-Object -ExpandProperty ProcessId"],
                           capture_output=True, text=True, timeout=60,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.split()
    # `arena run --resume` closes its own run: the match is this process, and the launcher of a virtual environment.
    alive = [pid for pid in alive if int(pid) not in (os.getpid(), os.getppid())]
    if alive:
        raise SystemExit(f"the orchestrator of {run_id} is running (pid {', '.join(alive)}): stop it with `arena stop`")
    slot = json.loads((root / "run.json").read_text(encoding="utf-8")).get("slot", 1)
    if slot != cfg.slot:
        cfg = load_config(slot)  # the run's own game
    # A Player session outlives a killed orchestrator when it was not in its process tree: stop it first.
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*"
                    + str(root / "mcp.json")
                    + "*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                   capture_output=True, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    game = Game(cfg)
    if game.api("GET", "/ping") is not None:
        game.pause()  # saves the world
        game.set_locked(False)
        game.kill()
        time.sleep(5)  # the client's sound file is complete once it has closed
    (root / "referee.stop").touch()
    orch = root / "orchestrator.log"
    log_text = orch.read_text(encoding="utf-8")
    recorder = Recorder(cfg.recording, run_id, log=print, obs=cfg.obs)
    files = []
    if recorder.via_obs:
        # OBS kept recording after the orchestrator died.
        m = re.findall(r"recording to (.+?\.mp4) \(OBS", log_text)
        if m:
            recorder.video, recorder.obs_recording = Path(m[-1]), True
            recorder.video_started = os.path.getctime(recorder.video) if recorder.video.exists() else time.time()
            recorder.part = len(m)
            recorder._obs_stop()
            files.append(recorder.video.name)
    elif recorder.enabled:
        known = json.loads(recorder.manifest.read_text(encoding="utf-8")) if recorder.manifest.exists() else []
        seen = {s["video"] for s in known}
        for m in re.finditer(r"recording to (.+?\.mp4)(?: \(\+ game sound (\S+)\))?$", log_text, re.M):  # ffmpeg
            video = Path(m.group(1))
            files.append(video.name)
            if str(video) in seen or not video.exists():
                continue
            # ffmpeg creates the file right after it starts: the segment's start, as Recorder.start() records it.
            recorder.video, recorder.video_started = video, os.path.getctime(video)
            recorder.wav = recorder.tmp_dir / m.group(2) if m.group(2) else None
            recorder.part = int(re.search(r"-part(\d+)\.mp4$", video.name).group(1)) if "-part" in video.name else 1
            recorder._record_segment()
    summary = crash_summary(root, files)
    with open(orch, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} run closed after its orchestrator died: "
                f"{summary['active_minutes']} active min, episode {summary['episodes']} unfinished\n")
    print(f"{run_id} closed as crashed at {summary['active_minutes']} active min; it can be continued")


def crash_summary(root: Path, recordings: list[str]) -> dict:
    """summary.json of a run that did not end the normal way, from its last status."""
    run = json.loads((root / "run.json").read_text(encoding="utf-8"))
    status = json.loads((root / "status.json").read_text(encoding="utf-8")) if (root / "status.json").exists() else {}
    ref = json.loads((root / "referee_state.json").read_text(encoding="utf-8")) \
        if (root / "referee_state.json").exists() else {}
    summary = {
        "run": root.name, "end_reason": "crashed", "episodes": last_episode(root / "episodes"),
        "active_minutes": status.get("active_minutes_used", 0), "budget_minutes": run.get("budget_min"),
        "milestones": ref.get("milestones", {}), "violations": ref.get("violations", []),
        "official": run.get("official"), "recordings": recordings,
        "milestones_ruleset": ref.get("milestones_ruleset", run.get("milestones", "v1")),
        "milestones_shadow": ref.get("milestones_shadow", {}),
    }
    (root / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _interrupt(signum, frame):
    raise KeyboardInterrupt


def start(cfg: Config, opts):
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, _interrupt)
    run = Run(cfg, opts)
    continued = bool(getattr(opts, "continue_from", None))
    try:
        resume_from = run.prepare_resume() if run.resumed else None
        if continued:
            run.prepare_continue(opts.continue_from)
        elif not run.resumed:
            if opts.budget_min is None:
                opts.budget_min = DEFAULT_BUDGET_MIN
            session_options(opts, None, run.log)
            run.prepare()
    except SystemExit:
        if not run.resumed:
            run.discard()
        raise
    # From launch to the end of the run the person at the computer cannot touch the game window.
    run.game.locked = True
    run.start_broadcast()
    try:
        run.resume_world() if run.resumed or continued else run.start_world()
        run.start_referee()
        run.play(resume_from)
    except BaseException as e:
        run.stop_partner("crashed")
        if run.paths.root.exists() and not (run.paths.root / "summary.json").exists():
            (run.paths.root / "referee.stop").touch()
            crash_summary(run.paths.root, [Path(f).name for f in run.recorder.files])
            run.log(f"run ended by a crash ({type(e).__name__}: {e}); summary written, it can be continued")
        raise
    finally:
        run.game.set_locked(False)
        # Close the client: it would keep writing its sound file, and every run starts a fresh one anyway.
        run.game.kill()
        time.sleep(3)
        run.recorder.stop(final=True)
        run.stop_broadcast()
        run.post_run()
    run.retro()
    return run
