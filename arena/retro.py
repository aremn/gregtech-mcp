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
from huygens.store import Memory, export_markdown

RETRO_PROMPT = ROOT / "player" / "RETRO.md"


def _summary(run_dir: Path) -> str:
    try:
        s = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "No summary available."
    reached = ", ".join(f"{k} ({v['name']})" for k, v in s.get("milestones", {}).items()) or "none"
    return (f"Run {s.get('run')}: ended by {s.get('end_reason')} after {s.get('active_minutes')} of "
            f"{s.get('budget_minutes')} active minutes in {s.get('episodes')} episodes. Milestones: {reached}.")


PARALLEL_NOTE = (
    "These {n} runs were played in parallel, at the same time, each in its own world with a different random "
    "seed, all starting from the same knowledge base and the same tools. Every note name starts with its run id "
    "(e.g. `{example}__lessons`). Compare the runs: what worked in one and not the other, what depended on the "
    "world and what did not, and take the best of each into the knowledge base.")


def retro(cfg: Config, run_id: str, model: str) -> Path:
    """Retro of one run, or of a pair of parallel runs (`run_id` is then the pair id)."""
    root = cfg.runs_root / run_id
    pair = root / "pair.json"
    runs = json.loads(pair.read_text(encoding="utf-8"))["runs"] if pair.exists() else [run_id]
    for r in runs:
        if not (cfg.runs_root / r / "memory").exists():
            raise SystemExit(f"no notes for run {r}")
    draft = root / "knowledge-draft"
    if draft.exists():
        shutil.rmtree(draft)
    shutil.copytree(ROOT / "knowledge", draft)

    paths = RunPaths(root / "retro")
    paths.make()
    # The runs' notes plus the plans as written before play, so the retro can compare plan and reality.
    notes = paths.root / "notes"
    if notes.exists():
        shutil.rmtree(notes)
    notes.mkdir()
    for r in runs:
        run_dir = cfg.runs_root / r
        prefix = f"{r}__" if len(runs) > 1 else ""
        for f in sorted((run_dir / "memory").glob("*.md")):
            shutil.copy2(f, notes / f"{prefix}{f.name}")
        if (run_dir / "memory" / "huygens.json").exists():  # the structured memory (huygens/), as readable notes
            for name, text in export_markdown(Memory(run_dir / "memory")).items():
                (notes / f"{prefix}{name}.md").write_text(text, encoding="utf-8")
        if (run_dir / "strategy-initial.md").exists():
            shutil.copy2(run_dir / "strategy-initial.md", notes / f"{prefix}strategy-initial.md")
    mcp_config = {"mcpServers": {"arena": {
        "type": "stdio", "command": str(cfg.mcp_python), "args": [str(ROOT / "mcp" / "retro_mcp.py")],
        "env": {"ARENA_NOTES_DIR": str(notes), "ARENA_KNOWLEDGE_DIR": str(draft)},
    }}}
    paths.mcp_config.write_text(json.dumps(mcp_config, indent=2), encoding="utf-8")

    summaries = [_summary(cfg.runs_root / r) for r in runs]
    if len(runs) > 1:
        summaries.append(PARALLEL_NOTE.format(n=len(runs), example=runs[0]))
    prompt = "\n".join(summaries) + "\nDo the retro now."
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
