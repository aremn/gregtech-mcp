"""The curator session ("sleep"): between campaign sessions an isolated session sorts the Player's memory.

    python -m arena curate <run> [--migrate]

It runs isolated like a Player episode, with the curator MCP server (huygens/curator_mcp.py): the memory, the
evidence (every game call of the campaign and what came back) and the knowledge base. It merges duplicates, settles
disputed facts, verifies or refutes claims against the evidence, folds the journal, and prunes. `--migrate` (or a
memory folder that still holds old-style notes) first moves the old notes into `memory/archive/` and builds the
structured memory from them.

A copy of the memory before the session and the curator's report are kept in `<run>/curator/`.
"""

from __future__ import annotations

import json
import shutil
import time
from datetime import datetime
from pathlib import Path

from .card import MEMORY_TOOLS
from .evidence import chain
from .store import ARCHIVE, FILE, Memory

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / "player" / "CURATOR.md"
MIGRATE_MIN = 90
CURATE_MIN = 45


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


def curate(cfg, run_id: str, model: str, migrate: bool = False, log=print, tool_changes: str = "") -> str:
    from arena.player import RunPaths, run_episode

    run_dir = cfg.runs_root / run_id
    memory = run_dir / "memory"
    if not memory.exists():
        raise SystemExit(f"no memory in {run_dir}")
    migrate = migrate or needs_migration(memory)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    home = run_dir / "curator"
    paths = RunPaths(home)
    paths.make()
    if (memory / FILE).exists():
        shutil.copy2(memory / FILE, home / f"before-{stamp}.json")
    if migrate and any(memory.glob("*.md")):
        moved = archive_old_notes(memory)
        log(f"curator: old notes moved to memory/{ARCHIVE}/: {', '.join(moved)}")
    runs = chain(run_dir)
    knowledge = run_dir / "knowledge"
    env = {"HUYGENS_MEMORY_DIR": str(memory), "HUYGENS_RUNS": json.dumps([str(r) for r in runs]),
           "HUYGENS_WHERE": f"{run_id}#curator"}
    if knowledge.exists():
        env["ARENA_KNOWLEDGE_DIR"] = str(knowledge)
    paths.mcp_config.write_text(json.dumps({"mcpServers": {"arena": {
        "type": "stdio", "command": str(cfg.mcp_python), "args": [str(ROOT / "huygens" / "curator_mcp.py")],
        "env": env}}}, indent=2), encoding="utf-8")

    mem = Memory(memory)
    sessions = ", ".join(r.name for r in runs)
    task = ("MIGRATE: the Player's memory is still its old free-text notes, now in the archive. Build the "
            "structured memory from them, following the rules for migration." if migrate else
            "SORT: the Player's memory after a session. Follow the rules for sorting.")
    fresh = [f"{t} (since {w})" for t, w in mem.data.get("tools", {}).items() if w != "before" and t not in MEMORY_TOOLS]
    prompt = (f"{task}\n\nCampaign sessions whose game calls are your evidence: {sessions} "
              f"(refs look like {runs[-1].name}#12.34).\nMemory now: {_stats(mem)}.\n"
              + (f"Game tools that appeared after the old memory was written: {', '.join(fresh)}.\n" if fresh else "")
              + (f"\n{tool_changes}\n\n" if tool_changes else "")
              + "Begin.")
    limit_s = (MIGRATE_MIN if migrate else CURATE_MIN) * 60
    started = time.monotonic()
    log(f"curator: {'migrating' if migrate else 'sorting'} the memory of {run_id} (up to {limit_s // 60} min)")
    res = run_episode(cfg, paths, model, prompt, paths.episodes / f"curator-{stamp}.jsonl",
                      should_stop=lambda: "budget" if time.monotonic() - started > limit_s else None,
                      system_prompt=PROMPT)
    mem.reload()
    report = (f"# Curator {stamp} ({'migrate' if migrate else 'sort'})\n\nAfter: {_stats(mem)}\n\n"
              f"{res.result_text}\n")
    (home / f"report-{stamp}.md").write_text(report, encoding="utf-8")
    log(f"curator: done in {(time.monotonic() - started) / 60:.0f} min; {_stats(mem)}")
    return report
