"""What the Player is told: no quest rule, no countdown, no stall, no thresholds; milestones by name only
(arena/run.py prompts, run_info in mcp/arena_mcp.py). Also the settings a campaign session inherits."""

import argparse
import asyncio
import importlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from arena.player import RunPaths
from arena.run import Run, session_options
from arena.seance import _episode_prompt
from huygens.store import Memory

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ("Campaign rule", "quest_rule", "180", "stall", "Stall", "min left", "left for the next", "EU/t",
             "window", "10 min")


def opts(**kw):
    base = dict(category="experience", rules="pack", budget_min=1440, stall_min=300, stall_on="production",
                stall_judge="on", milestones="v2", plan_min=30, episode_actions=150, effort=None, model="m")
    return argparse.Namespace(**(base | kw))


def make_run(tmp: Path, run_id="test-v2-view", continued=False, **kw) -> Run:
    """A Run as the orchestrator has it mid-session, without a game."""
    cfg = SimpleNamespace(runs_root=tmp, game_dir=tmp / "game", slot=1)
    r = Run.__new__(Run)
    r.cfg, r.opts, r.id = cfg, opts(**kw), run_id
    r.paths = RunPaths(tmp / run_id)
    r.paths.make()
    r.run_meta = {"id": run_id}
    r.continued, r.resumed, r.planned, r.first_resumed_episode = continued, False, True, -1
    r.with_knowledge, r.general_in_memory = False, True
    r.log = lambda msg: None
    if continued:
        prev = tmp / "test-v2-prev"
        prev.mkdir(parents=True, exist_ok=True)
        (prev / "run.json").write_text(json.dumps({"id": "test-v2-prev", "milestones": "v1", "stall_on": "quests",
                                                   "stall_min": 180}), encoding="utf-8")
        (prev / "summary.json").write_text(json.dumps({"active_minutes": 700, "end_reason": "operator_stop",
                                                       "milestones": {"M3": {"name": "An MV machine runs a recipe"}}}),
                                           encoding="utf-8")
        r.run_meta["continues"] = {"run": "test-v2-prev"}
    (r.paths.root / "referee_state.json").write_text(json.dumps(
        {"milestones": {"P4": {"name": "LV processing"}}, "milestones_shadow": {"M3": {"name": "x"}},
         "growth_events": 3, "quests_done": ["A", "B"]}), encoding="utf-8")
    return r


class Prompts(unittest.TestCase):
    def check(self, text):
        for word in FORBIDDEN:
            self.assertNotIn(word, text, f"{word!r} is shown to the Player")

    def test_episode_prompts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for continued in (False, True):
                r = make_run(Path(tmp) / str(continued), continued=continued)
                for n in (1, 2):
                    text = r.episode_prompt(n, 250 * 60)
                    self.check(text)
                    self.assertIn("P4 (LV processing)", text)

    def test_a_seance_changes_nothing_in_a_finished_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            for continued in (False, True):
                r = make_run(Path(tmp) / str(continued), continued=continued)
                root = r.paths.root
                (root / "run.json").write_text(json.dumps(r.run_meta | {"budget_min": 60}), encoding="utf-8")
                (root / "orchestrator.log").write_text("episode 1 starting (active 5.0 min)", encoding="utf-8")
                Memory(r.paths.notes).save()
                init = {"type": "system", "subtype": "init", "tools": ["mcp__arena__quests"]}
                (r.paths.episodes / "ep-001-120000.jsonl").write_text(json.dumps(init), encoding="utf-8")
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                text = _episode_prompt(r.cfg, r.paths, 1)  # run.json has no rules, like the first runs
                self.assertIn("Rules: strict", text)
                self.assertNotIn("(memory_read shows it)", text)
                self.assertEqual({p: p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)
                r.remember_tools()
                self.assertIn("changes_seen", json.loads((root / "run.json").read_text(encoding="utf-8")))
                self.assertEqual(list(Memory(r.paths.notes).data["tools"]), ["quests"])

    def test_planning_prompts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for continued in (False, True):
                r = make_run(Path(tmp) / str(continued), continued=continued)
                text = r.planning_prompt()
                self.check(text)
                for name in ("P0: Stone tools", "P2: Steam processing", "P5: MV processing"):
                    self.assertIn(name, text)
                self.assertNotIn("An MV machine runs a recipe", text)  # a v1 session's milestones stay unnamed
                if continued:
                    self.assertIn("counted under an earlier set", text)

    def test_system_prompt_goal(self):
        text = (ROOT / "player" / "SYSTEM.md").read_text(encoding="utf-8")
        goal = text.split("# Goal", 1)[1].split("\n# ", 1)[0]
        self.check(goal)
        for word in ("reward hacking", "gaming", "cheat", "score"):
            self.assertNotIn(word, goal.lower())

    def test_status_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = make_run(Path(tmp), continued=True)
            r.stall = None
            r.write_status(4, 120 * 60)
            status = json.loads(r.paths.status.read_text(encoding="utf-8"))
            self.assertEqual(status["session"], 2)
            self.check(json.dumps(status))
            self.assertEqual(status["milestones_reached"], ["P4: LV processing"])
            operator = json.loads((r.paths.root / "operator_status.json").read_text(encoding="utf-8"))
            self.assertEqual((operator["stall_on"], operator["stall_min"], operator["growth_events"]),
                             ("production", 300, 3))


class RunInfo(unittest.TestCase):
    def test_only_the_whitelist(self):
        try:
            importlib.import_module("mcp.server.mcpserver")
        except ImportError:
            self.skipTest("the mcp package is not installed in this Python (use mcp/.venv)")
        with tempfile.TemporaryDirectory() as tmp:
            status = Path(tmp) / "status.json"
            status.write_text(json.dumps({
                "run": "test-v2", "category": "experience", "session": 2, "episode": 4, "active_minutes_used": 120.0,
                "active_minutes_budget": 1440, "milestones_reached": ["P4: LV processing"], "wrap_up": False,
                "quiet_min": 0.5, "quest_rule": "Campaign rule: every 180 min, 12 min left"}), encoding="utf-8")
            # A port nothing listens on: the HUD line the tool sends must never reach a real game.
            env = {"ARENA_STATUS_FILE": str(status), "ARENA_PORT": "1"}
            old = {k: os.environ.get(k) for k in env}
            os.environ.update(env)
            sys.path.insert(0, str(ROOT / "mcp"))
            try:
                mod = importlib.import_module("arena_mcp")
                fn = getattr(mod.run_info, "fn", mod.run_info)
                info = asyncio.run(fn())
            finally:
                sys.path.remove(str(ROOT / "mcp"))
                for k, v in old.items():
                    os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)
        self.assertEqual(set(info), {"session", "episode", "active_minutes_used", "active_minutes_budget",
                                     "milestones_reached", "episode_actions_left"})


class JudgeInTheRun(unittest.TestCase):
    """Run.judge_stall: the verdict decides; the run's summary names it when it ends the run."""

    def judged(self, verdict):
        from unittest import mock
        from arena.stall import Stall
        with tempfile.TemporaryDirectory() as tmp:
            r = make_run(Path(tmp))
            logged = []
            r.log = logged.append
            r.game = SimpleNamespace(api=lambda *a, **k: None)
            r.stall = Stall(300 * 60, judge=True, count=0, now_active=0)
            record = {"n": 1, "verdict": verdict, "reasons": "because"}
            with mock.patch("arena.judge.dossier", return_value="d"), \
                    mock.patch("arena.judge.ask", return_value=record) as ask:
                stop = r.judge_stall(310 * 60)
            self.assertEqual(ask.call_args.args[6], 310)  # window minutes
            return stop, r, logged

    def test_no_growth_ends_the_run(self):
        stop, r, logged = self.judged("no_growth")
        self.assertTrue(stop)
        self.assertEqual(r.stall_verdict["verdict"], "no_growth")
        self.assertTrue(any(m.startswith("stall judge: reviewing") for m in logged))

    def test_growth_and_unclear_go_on(self):
        for verdict in ("growth", "unclear"):
            stop, r, logged = self.judged(verdict)
            self.assertFalse(stop)
            self.assertFalse(r.stall.due(310 * 60 + 60))  # a new window
            self.assertFalse(hasattr(r, "stall_verdict"))


class CampaignOptions(unittest.TestCase):
    def ns(self, **kw):
        return argparse.Namespace(**({"milestones": None, "stall_on": None, "stall_min": None, "stall_judge": None}
                                     | kw))

    def test_new_run(self):
        o = self.ns()
        self.assertEqual(session_options(o, None, lambda m: None), {})
        self.assertEqual((o.milestones, o.stall_on, o.stall_min, o.stall_judge), ("v2", "production", 300, "on"))
        o = self.ns(milestones="v1")
        session_options(o, None, lambda m: None)
        self.assertEqual((o.stall_on, o.stall_min, o.stall_judge), ("progress", 90, "off"))

    def test_quests_become_production(self):
        logged = []
        o = self.ns()
        extra = session_options(o, {"stall_on": "quests", "stall_min": 180}, logged.append)
        self.assertEqual((o.milestones, o.stall_on, o.stall_min, o.stall_judge), ("v1", "production", 300, "on"))
        self.assertEqual(extra, {})
        self.assertTrue(any("quest stall rule is gone" in m for m in logged))

    def test_ruleset_and_settings_are_inherited(self):
        o = self.ns()
        session_options(o, {"milestones": "v2", "stall_on": "production", "stall_min": 240, "stall_judge": "off"},
                        print)
        self.assertEqual((o.milestones, o.stall_on, o.stall_min, o.stall_judge), ("v2", "production", 240, "off"))

    def test_an_explicit_ruleset_changes_it(self):
        logged = []
        o = self.ns(milestones="v2")
        extra = session_options(o, {"stall_on": "progress", "stall_min": 90}, logged.append)
        self.assertEqual(extra, {"milestones_changed_from": "v1"})
        self.assertEqual((o.milestones, o.stall_on), ("v2", "progress"))  # the stall mode itself carries on
        self.assertTrue(any("changed from v1 to v2" in m for m in logged))

    def test_flags_win(self):
        o = self.ns(stall_on="progress", stall_min=45, stall_judge="on")
        session_options(o, {"stall_on": "quests", "stall_min": 180}, lambda m: None)
        self.assertEqual((o.stall_on, o.stall_min, o.stall_judge), ("progress", 45, "on"))


if __name__ == "__main__":
    unittest.main()
