"""Retro after a run: an isolated Player session curates the cross-run knowledge base.

    python -m arena retro <run-id>          write a draft into <run>/knowledge-draft/
    python -m arena retro-apply <run-id>    copy the reviewed draft into knowledge/ (then commit)

The session is isolated exactly like a Player episode, but has no game tools: only its own run notes
(read-only) and the knowledge-base draft. A human-run Developer session reviews the draft before it
is applied, and runs in the "with experience" category record which knowledge commit they used.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from .config import ROOT, Config
from .player import RunPaths, run_episode

RETRO_PROMPT = ROOT / "player" / "RETRO.md"


def _summary(run_dir: Path) -> str:
    try:
        s = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "No summary available."
    reached = ", ".join(f"{k} ({v['name']})" for k, v in s.get("milestones", {}).items()) or "none"
    return (f"Run {s.get('run')}: ended by {s.get('end_reason')} after {s.get('active_minutes')} of "
            f"{s.get('budget_minutes')} active minutes in {s.get('episodes')} episodes. Milestones: {reached}.")


def retro(cfg: Config, run_id: str, model: str) -> Path:
    run_dir = cfg.runs_root / run_id
    if not (run_dir / "memory").exists():
        raise SystemExit(f"no notes for run {run_id}")
    draft = run_dir / "knowledge-draft"
    if draft.exists():
        shutil.rmtree(draft)
    shutil.copytree(ROOT / "knowledge", draft)

    paths = RunPaths(run_dir / "retro")
    paths.make()
    # The run's notes plus the plan as written before the run, so the retro can compare plan and reality.
    notes = paths.root / "notes"
    if notes.exists():
        shutil.rmtree(notes)
    shutil.copytree(run_dir / "memory", notes)
    if (run_dir / "strategy-initial.md").exists():
        shutil.copy2(run_dir / "strategy-initial.md", notes / "strategy-initial.md")
    mcp_config = {"mcpServers": {"arena": {
        "type": "stdio", "command": str(cfg.mcp_python), "args": [str(ROOT / "mcp" / "retro_mcp.py")],
        "env": {"ARENA_NOTES_DIR": str(notes), "ARENA_KNOWLEDGE_DIR": str(draft)},
    }}}
    paths.mcp_config.write_text(json.dumps(mcp_config, indent=2), encoding="utf-8")

    prompt = _summary(run_dir) + "\nDo the retro now."
    res = run_episode(cfg, paths, model, prompt, paths.episodes / "retro.jsonl", system_prompt=RETRO_PROMPT)
    print(res.result_text)
    diff = subprocess.run(["git", "diff", "--no-index", "--stat", str(ROOT / "knowledge"), str(draft)],
                          capture_output=True, text=True).stdout
    print("\nDraft vs knowledge/:\n" + (diff or "(no changes)"))
    print(f"\nReview {draft}, then: python -m arena retro-apply {run_id}")
    return draft


def apply(cfg: Config, run_id: str):
    draft = cfg.runs_root / run_id / "knowledge-draft"
    if not draft.exists():
        raise SystemExit(f"no draft for run {run_id}; run `python -m arena retro {run_id}` first")
    files = sorted(draft.glob("*.md"))
    check = subprocess.run([sys.executable, str(ROOT / "tools" / "check_public.py"), *map(str, files)])
    if check.returncode != 0:
        raise SystemExit("not applied: the draft contains data that must not be public (see above)")
    target = ROOT / "knowledge"
    for old in target.glob("*.md"):
        if old.name.lower() != "readme.md":
            old.unlink()
    for f in files:
        if f.name.lower() != "readme.md":
            shutil.copy2(f, target / f.name)
    print(f"knowledge/ updated from {run_id}; review `git diff knowledge/` and commit")
