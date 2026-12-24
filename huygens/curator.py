"""Curation sessions ("sleep") and the retro, run by the orchestrator on their own; nobody has to start or check them.

    python -m arena curate <run> [--migrate]   sort a run's memory (a campaign session does this itself)
    python -m arena retro <run>                after a run (the orchestrator does this itself): sort the run's
                                               memory, promote what it verified into the general level, audit, commit
    python -m arena kb-migrate                 once: the old markdown knowledge base into the general level

Every session runs isolated like a Player episode, with the curator MCP server (huygens/curator_mcp.py) in one mode.
Guards, all by script:
- the queue (huygens/review.py) says what must be done; if a session ends with it not empty, another pass gets what
  is left (at most PASSES in all), and what is still left goes into the report;
- verified / refuted must cite calls that really show it (huygens/evidence.supports);
- an independent audit session judges a sample of the decisions against the evidence; the ones it rejects are put
  back as they were;
- the general level loses nothing: merges keep all evidence, wrong facts are refuted, not deleted.
Reports go to `<run>/curator/` (or `knowledge/curator/` is not used: the general level's reports stay in the run).
"""

from __future__ import annotations

import copy
import json
import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from . import general, review, scope
from .card import MEMORY_TOOLS
from .evidence import chain
from .store import ARCHIVE, FILE, Memory

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / "player" / "CURATOR.md"
AUDIT_PROMPT = ROOT / "player" / "AUDITOR.md"
MIGRATE_MIN = 90
CURATE_MIN = 45
PROMOTE_MIN = 45
AUDIT_MIN = 20
PASSES = 3
AUDIT_SAMPLE = 10


def needs_migration(memory: Path) -> bool:
    return not (memory / FILE).exists() and any(memory.glob("*.md"))


def archive_old_notes(memory: Path) -> list[str]:
    moved = []
    (memory / ARCHIVE).mkdir(parents=True, exist_ok=True)
    for f in sorted(memory.glob("*.md")):
        shutil.move(str(f), memory / ARCHIVE / f.name)
        moved.append(f.stem)
    return moved


def _stats(mem: Memory) -> str:
    d = mem.data
    status: dict[str, int] = {}
    for f in d["facts"]:
        status[f["status"]] = status.get(f["status"], 0) + 1
    return (f"facts {len(d['facts'])} {status}, skills {len(d['skills'])}, places {len(d['places'])} "
            f"({sum(1 for p in d['places'] if p.get('label'))} labelled), projects {list(d['projects'])}, "
            f"journal {len(d['journal'])} entries, archive {[n for n, _ in mem.archive_names()]}")


class Sessions:
    """Runs curator-type sessions for one run folder and keeps their transcripts and reports in <run>/curator/."""

    def __init__(self, cfg, run_dir: Path, model: str, log: Callable[[str], None] = print):
        from arena.player import RunPaths
        self.cfg, self.run_dir, self.model, self.log = cfg, run_dir, model, log
        self.home = run_dir / "curator"
        self.paths = RunPaths(self.home)
        self.paths.make()
        self.stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    def run(self, mode: str, target: Path, runs: list[Path], prompt: str, minutes: float,
            env: dict[str, str] | None = None, system: Path = PROMPT, tag: str = "") -> str:
        from arena.player import run_episode
        full = {"HUYGENS_MODE": mode, "HUYGENS_MEMORY_DIR": str(target), "HUYGENS_RUNS": json.dumps([str(r) for r in runs]),
                "HUYGENS_WHERE": f"{self.run_dir.name}#curator", **(env or {})}
        self.paths.mcp_config.write_text(json.dumps({"mcpServers": {"arena": {
            "type": "stdio", "command": str(self.cfg.mcp_python), "args": [str(ROOT / "huygens" / "curator_mcp.py")],
            "env": full}}}, indent=2), encoding="utf-8")
        started = time.monotonic()
        res = run_episode(self.cfg, self.paths, self.model, prompt,
                          self.paths.episodes / f"{mode}-{self.stamp}{tag}.jsonl",
                          should_stop=lambda: "budget" if time.monotonic() - started > minutes * 60 else None,
                          system_prompt=system)
        return res.result_text

    def passes(self, mode: str, target: Path, runs: list[Path], prompt: str, minutes: float,
               env: dict[str, str] | None = None, promote_file: Path | None = None) -> tuple[list[str], dict]:
        """A session, then more passes on what its queue still holds."""
        texts = []
        for n in range(PASSES):
            texts.append(self.run(mode, target, runs, prompt, minutes, env, tag=f"-{n + 1}" if n else ""))
            q = review.queue(Memory(target), _open(promote_file))
            if review.empty(q):
                break
            self.log(f"curator: {mode} pass {n + 1} left {q['left']}")
            prompt = ("Another pass: your queue is not empty yet. Call `queue` and get through what is left.\n"
                      f"Left: {json.dumps(q['left'])}")
        return texts, review.queue(Memory(target), _open(promote_file))["left"]

    def audit(self, target: Path, before: dict[str, Any], runs: list[Path]) -> dict[str, int]:
        """An independent session judges a sample of the decisions; what it rejects is put back."""
        items = review.sample(review.changes(before, Memory(target).data), AUDIT_SAMPLE)
        if not items:
            return {"audited": 0, "reverted": 0}
        audit_file = self.home / f"audit-{self.stamp}-{target.name}.json"
        audit_file.write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
        self.run("audit", target, runs, f"{len(items)} decisions to judge. Call `audit_items`, then judge each one.",
                 AUDIT_MIN, {"HUYGENS_AUDIT_FILE": str(audit_file)}, system=AUDIT_PROMPT, tag="-audit")
        judged = json.loads(audit_file.read_text(encoding="utf-8"))
        mem = Memory(target)
        reverted = 0
        for it in judged:
            if it.get("verdict") and not it["verdict"]["agree"]:
                review.revert(mem, before, it)
                reverted += 1
        unjudged = sum(1 for it in judged if not it.get("verdict"))
        self.log(f"curator: audit of {target.name}: {len(judged)} decisions, {reverted} put back, {unjudged} not judged")
        return {"audited": len(judged), "reverted": reverted, "unjudged": unjudged}

    def report(self, title: str, body: str) -> Path:
        p = self.home / f"report-{self.stamp}.md"
        with open(p, "a", encoding="utf-8") as f:
            f.write(f"# {title}\n\n{body}\n\n")
        return p


def _open(promote_file: Path | None) -> list[dict[str, Any]] | None:
    if not promote_file or not promote_file.exists():
        return None
    return [c for c in json.loads(promote_file.read_text(encoding="utf-8")) if not c.get("done")]


# ------------------------------------------------------------ sort a run's memory

def curate(cfg, run_id: str, model: str, migrate: bool = False, log=print, tool_changes: str = "") -> str:
    run_dir = cfg.runs_root / run_id
    memory = run_dir / "memory"
    if not memory.exists():
        raise SystemExit(f"no memory in {run_dir}")
    migrate = migrate or needs_migration(memory)
    s = Sessions(cfg, run_dir, model, log)
    if (memory / FILE).exists():
        shutil.copy2(memory / FILE, s.home / f"before-{s.stamp}.json")
    if migrate and any(memory.glob("*.md")):
        log(f"curator: old notes moved to memory/{ARCHIVE}/: {', '.join(archive_old_notes(memory))}")
    runs = chain(run_dir)
    mem = Memory(memory)
    mem.data.update({"swept_now": [], "session_where": f"{run_id}#curator"})
    mem.save()
    before = copy.deepcopy(mem.data)
    fresh = [f"{t} (since {w})" for t, w in mem.data.get("tools", {}).items() if w != "before" and t not in MEMORY_TOOLS]
    task = ("MIGRATE: the Player's memory is still its old free-text notes, now in the archive. Build the "
            "structured memory from them, following the rules for migration; then work through your queue." if migrate
            else "SORT: the Player's memory after a session. Work through your queue, following the rules for sorting.")
    prompt = (f"{task}\n\nCampaign sessions whose game calls are your evidence: {', '.join(r.name for r in runs)} "
              f"(refs look like {runs[-1].name}#12.34).\nMemory now: {_stats(mem)}.\n"
              + (f"Game tools that appeared after the old memory was written: {', '.join(fresh)}.\n" if fresh else "")
              + (f"\n{tool_changes}\n\n" if tool_changes else "") + "Begin.")
    log(f"curator: {'migrating' if migrate else 'sorting'} the memory of {run_id}")
    started = time.monotonic()
    texts, left = s.passes("migrate" if migrate else "sort", memory, runs, prompt, MIGRATE_MIN if migrate else CURATE_MIN)
    audit = s.audit(memory, before, runs)
    mem = Memory(memory)
    mem.data["curated"] = run_id
    mem.save()
    body = (f"After: {_stats(mem)}\nQueue left: {left}\nAudit: {audit}\n\n" + "\n\n---\n\n".join(texts))
    s.report(f"Curator {'migrate' if migrate else 'sort'} of {run_id}", body)
    log(f"curator: done in {(time.monotonic() - started) / 60:.0f} min; left {left}; audit {audit}")
    return body


# ------------------------------------------------------------ retro: a run into the general level

def candidates(run: Memory) -> list[dict[str, Any]]:
    """What a run may add to the general level, chosen by rule: facts verified against the evidence or seen by the
    Player in two different episodes; general facts the run contradicted or confirmed again; proven skills."""
    out = []
    for f in run.data["facts"]:
        episodes = {e["where"] for e in f["evidence"] if e.get("by") == "player" and e.get("says") == "for"}
        why = None
        if f.get("kb"):
            fresh = [e for e in f["evidence"] if e["where"].split("#")[0] == run.folder.parent.name]
            if fresh:
                why = "a general fact this run confirmed or contradicted"
        elif f["status"] == "verified":
            why = "verified against the evidence"
        elif f["status"] == "refuted" and f["evidence"]:
            why = "refuted with evidence (keeps the false claim from being learned)"
        elif f["status"] == "observed" and len(episodes) >= 2:
            why = f"seen in {len(episodes)} episodes"
        if why:
            out.append({"id": f["id"], "kind": "fact", "status": f["status"], "text": f["text"], "kb": f.get("kb"),
                        "why": why, **_scope(f["text"])})
    for s in run.data["skills"]:
        if s["status"] == "proven" and (not s.get("kb") or s["uses"] > s.get("counted", [0, 0])[0]):
            text = " ".join([s["name"], s["when"], *s["steps"], s.get("expect", "")])
            out.append({"id": s["id"], "kind": "skill", "status": s["status"], "text": s["name"], "kb": s.get("kb"),
                        "why": f"proven (used {s['uses']}, ok {s['ok']})", **_scope(text)})
    return out


def _scope(text: str) -> dict[str, Any]:
    """About the scoring: skipped by script. Mentions quests or milestones: the curator must decide, and the audit
    looks at it again."""
    if scope.scoring(text):
        return {"done": "skipped by rule: about how the run is judged, not about the game"}
    if scope.framed(text):
        return {"check": "mentions quests, milestones or episodes: promote only what is about the game itself (e.g. "
                         "a quest's reward), reworded without the scoring; skip anything that serves the score"}
    return {}


def retro(cfg, run_id: str, model: str, log=print, sort_first: bool = True) -> str:
    run_dir = cfg.runs_root / run_id
    memory = run_dir / "memory"
    if not (memory / FILE).exists():
        raise SystemExit(f"no structured memory in {run_dir}")
    parts = []
    if sort_first:
        parts.append(curate(cfg, run_id, model, log=log))
    with general.lock():  # the two runs of a pair end together
        parts.append(_promote(cfg, run_id, model, log))
    return "\n\n".join(parts)


def unlink_removed(run: Memory, kb: Memory, done: list[dict[str, Any]]):
    """What the audit took out of the general level is again an entry of the run alone."""
    known = {e["id"] for e in kb.data["facts"] + kb.data["skills"]}
    promoted = {c["id"] for c in done if str(c.get("done", "")).startswith("into")}
    for e in run.data["facts"] + run.data["skills"]:
        if e["id"] in promoted and e.get("kb") not in known:
            e.pop("kb", None)
    run.save()


def _promote(cfg, run_id: str, model: str, log) -> str:
    run_dir = cfg.runs_root / run_id
    memory = run_dir / "memory"
    if not general.exists():
        general.general().save()
    kb_dir = general.KB_DIR
    s = Sessions(cfg, run_dir, model, log)
    shutil.copy2(kb_dir / FILE, s.home / f"general-before-{s.stamp}.json")
    run_mem = Memory(memory)
    cands = candidates(run_mem)
    promote_file = s.home / f"promote-{s.stamp}.json"
    promote_file.write_text(json.dumps(cands, indent=1, ensure_ascii=False), encoding="utf-8")
    kb = general.general()
    kb.data.update({"swept_now": [], "session_where": f"{run_id}#curator"})
    kb.save()
    before = copy.deepcopy(kb.data)
    runs = chain(run_dir)
    prompt = (f"PROMOTE: run {run_id} has ended. {len(cands)} entries of its memory are candidates for the general "
              "level (facts and skills true in any world). Work through your queue, following the rules for "
              f"promotion.\nEvidence: the game calls of {', '.join(r.name for r in runs)}.\n"
              f"General level now: {_stats(kb)}.\nBegin.")
    log(f"retro: {run_id}: {len(cands)} candidates for the general level")
    if not [c for c in cands if not c.get("done")]:
        body = f"No candidates for the general level ({len(cands)} skipped by rule); nothing promoted."
        s.report(f"Retro of {run_id} into the general level", body)
        log(f"retro: {run_id}: nothing to promote")
        return body
    texts, left = s.passes("promote", kb_dir, runs, prompt, PROMOTE_MIN,
                           {"HUYGENS_SOURCE_DIR": str(memory), "HUYGENS_PROMOTE_FILE": str(promote_file)},
                           promote_file)
    audit = s.audit(kb_dir, before, runs)
    kb = general.general()
    general.write_readable(kb)
    done = json.loads(promote_file.read_text(encoding="utf-8"))
    unlink_removed(Memory(memory), kb, done)
    promoted = sum(1 for c in done if str(c.get("done", "")).startswith("into"))
    skipped = sum(1 for c in done if str(c.get("done", "")).startswith("skipped"))
    commit = general.commit(f"chore(knowledge): retro of {run_id}: {promoted} promoted, {skipped} skipped, "
                            f"{audit.get('reverted', 0)} put back by the audit")
    body = (f"Candidates {len(cands)}: {promoted} promoted, {skipped} skipped, left {left}.\nAudit: {audit}\n"
            f"General level now: {_stats(kb)}\nCommit: {commit}\n\n" + "\n\n---\n\n".join(texts))
    s.report(f"Retro of {run_id} into the general level", body)
    log(f"retro: {run_id}: {promoted} promoted, {skipped} skipped, audit {audit}; {commit}")
    return body


# ------------------------------------------------------------ once: the old markdown knowledge base

def migrate_kb(cfg, model: str, log=print) -> str:
    """The old markdown knowledge base becomes the general level, checked against every run's transcripts."""
    kb_dir = general.KB_DIR
    if general.general().data.get("markdown_migrated"):
        raise SystemExit("the markdown knowledge base is in the general level already")
    kb = general.general()  # retros may have filled it already: the queue merges what repeats
    kb.data.update({"swept_now": [], "session_where": "kb-migrate#curator"})
    kb.save()
    runs = sorted(p for p in cfg.runs_root.iterdir() if (p / "episodes").exists() and any((p / "episodes").glob("ep-*")))
    host = cfg.runs_root / "kb-migrate"
    host.mkdir(exist_ok=True)
    s = Sessions(cfg, host, model, log)
    before = copy.deepcopy(general.general().data)
    prompt = ("MIGRATE-KB: the knowledge base is still markdown written by earlier retros (knowledge_list, "
              "knowledge_read). Build the general level from it, following the rules for it; then work through your "
              f"queue.\nEvidence: the game calls of every run so far ({len(runs)} runs).\nBegin.")
    texts, left = s.passes("migrate-kb", kb_dir, runs, prompt, MIGRATE_MIN, {"ARENA_KNOWLEDGE_DIR": str(kb_dir)})
    audit = s.audit(kb_dir, before, runs)
    kb = general.general()
    kb.data["markdown_migrated"] = True
    kb.save()
    general.write_readable(kb)
    commit = general.commit("chore(knowledge): the markdown knowledge base becomes the general level of memory")
    body = f"Left {left}. Audit: {audit}\nGeneral level: {_stats(kb)}\nCommit: {commit}\n\n" + "\n\n".join(texts)
    s.report("Knowledge base migration", body)
    log(f"kb-migrate: {_stats(kb)}; audit {audit}; {commit}")
    return body
