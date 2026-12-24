"""The run registry in docs/RUNS.md: every run name ever used, so none is reused.

    python -m arena registry    rewrite the table from the runs on this machine and the published ones
"""

import json
import re
from pathlib import Path

from .config import ROOT, Config

DOC = ROOT / "docs" / "RUNS.md"
BEGIN, END = "<!-- registry:begin -->", "<!-- registry:end -->"
# Throwaway runs (tests, dry runs) are not listed; their names may be reused.
LISTED = re.compile(r"^(trial|pair|short|long)-")


def listed_ids() -> set[str]:
    if not DOC.exists():
        return set()
    text = DOC.read_text(encoding="utf-8")
    if BEGIN not in text:
        return set()
    table = text.split(BEGIN, 1)[1].split(END, 1)[0]
    return {m.group(1) for m in re.finditer(r"^\| `([^`]+)` \|", table, re.M)}


def _furthest(ids: list[str]) -> str:
    """The highest milestone by the order of its ruleset's file, not the last awarded (P3 steel may come before P2)."""
    order = []
    for name in ("milestones.json", "milestones_v2.json"):
        path = ROOT / "referee" / name
        if path.exists():
            order += [m["id"] for m in json.loads(path.read_text(encoding="utf-8"))]
    return max(ids, key=lambda i: order.index(i) if i in order else -1)


def _row(run_dir: Path, published: bool, notes: dict[str, str]) -> str:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8")) if (run_dir / "summary.json").exists() else {}
    milestones = summary.get("milestones") or {}
    last = _furthest(list(milestones)) if isinstance(milestones, dict) and milestones else "-"
    cont = (run.get("continues") or {}).get("run")
    status = notes.get(run_dir.name) or ("published" if published else "not published")
    return (f"| `{run_dir.name}` | {run.get('started', '')[:10]} | {run.get('budget_min')} | {run.get('category')} | "
            f"{run.get('rules', 'strict')} | {cont or '-'} | {summary.get('active_minutes', '-')} | "
            f"{summary.get('end_reason', 'running')} | {last} | {status} |")


def rewrite(cfg: Config):
    text = DOC.read_text(encoding="utf-8")
    head, rest = text.split(BEGIN, 1)
    old_table, tail = rest.split(END, 1)
    # The status column is hand-kept (dev, dropped ...): carry it over, except what this script writes itself.
    notes = {m.group(1): m.group(2).strip() for m in
             re.finditer(r"^\| `([^`]+)` \|(?:[^|]*\|){8}([^|]*)\|", old_table, re.M)
             if m.group(2).strip() not in ("published", "not published")}
    published = {p.name for p in (ROOT / "runs").iterdir() if p.is_dir()}
    dirs = {d.name: d for d in cfg.runs_root.iterdir() if d.is_dir() and (d / "run.json").exists()}
    for name in published:
        dirs.setdefault(name, ROOT / "runs" / name)
    def started(n):
        return json.loads((dirs[n] / "run.json").read_text(encoding="utf-8")).get("started", ""), n
    rows = [_row(dirs[n], n in published, notes) for n in sorted(dirs, key=started) if LISTED.match(n)]
    table = ("\n| Run | Started | Budget min | Category | Rules | Continues | Active min | End | Furthest | Status |\n"
             "|---|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    DOC.write_text(head + BEGIN + table + END + tail, encoding="utf-8")
    print(f"{DOC}: {len(rows)} runs")
