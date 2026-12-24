"""The general level of memory: facts and skills true in any world, kept in the repo (`knowledge/huygens.json`).

It replaces the old markdown knowledge base. The retro after every run promotes what the run verified into it
(huygens/curator.py); a run of the *with experience* category starts with it inside its own memory, each entry
linked by `kb` to the general one, so the Player reads and confirms or contradicts it like its own facts. A campaign
session pulls in what is new there. `knowledge/GENERAL.md` is a readable copy, rewritten with every change.
"""

from __future__ import annotations

import os
import sqlite3
import subprocess
from contextlib import contextmanager
from pathlib import Path

from .store import Memory, render_fact, render_skill

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = Path(os.environ.get("HUYGENS_KB_DIR") or ROOT / "knowledge")  # another folder only for tests
READABLE = "GENERAL.md"


def general() -> Memory:
    return Memory(KB_DIR)


def exists() -> bool:
    return (KB_DIR / "huygens.json").exists()


def import_into(run: Memory, kb: Memory, where: str) -> dict[str, int]:
    """Brings the general facts and skills into a run's memory, or refreshes the copies it has. Refuted ones come too:
    they keep a false claim from being learned again. A refreshed skill keeps the run's own counts and status, but a
    skill retired on either level stays retired."""
    added = refreshed = 0
    by_kb = {f.get("kb"): f for f in run.data["facts"] if f.get("kb")}
    for g in kb.data["facts"]:
        # The run may still have copies of the facts that were merged into this one since.
        copies = [by_kb[i] for i in (g["id"], *g.get("merged", [])) if i in by_kb]
        mine = copies[0] if copies else None
        for other in copies[1:]:
            mine["evidence"] += [e for e in other["evidence"] if e not in mine["evidence"]]
            mine["confirm"] += other["confirm"]
            mine["contradict"] += other["contradict"]
            run.data["facts"].remove(other)
        if mine and mine["kb"] != g["id"]:
            mine.update({"kb": g["id"], "kb_version": None})
        if mine is None:
            run.data["facts"].append({
                "id": run._next_id("F"), "kb": g["id"], "kb_version": g["updated"], "topic": g["topic"],
                "text": g["text"], "status": g["status"], "evidence": g["evidence"][-3:], "confirm": g["confirm"],
                "contradict": g["contradict"], "created": where, "updated": where,
                "reviewed": where})  # sorted on the general level already; the run's curator looks at it only once changed
            added += 1
        elif mine.get("kb_version") != g["updated"]:
            mine.update({"text": g["text"], "status": g["status"], "topic": g["topic"], "kb_version": g["updated"],
                         "updated": where, "reviewed": where})
            refreshed += 1
    skills = {s["kb"]: s for s in run.data["skills"] if s.get("kb")}
    for g in kb.data["skills"]:
        body = {k: g[k] for k in ("name", "when", "steps", "expect", "pitfalls")}
        if mine := skills.get(g["id"]):
            if mine.get("kb_version") != g["updated"]:
                mine.update({**body, "kb_version": g["updated"], "updated": where})
                if g["status"] == "retired":
                    mine["status"] = "retired"
                refreshed += 1
            continue
        if g["status"] == "retired":
            continue
        if any(s["name"].lower() == g["name"].lower() for s in run.data["skills"]):
            continue
        run.data["skills"].append({**body, "status": g["status"], "id": run._next_id("S"), "kb": g["id"],
                                   "kb_version": g["updated"], "uses": 0, "ok": 0, "failures": [],
                                   "created": where, "updated": where})
        added += 1
    run.save()
    return {"added": added, "refreshed": refreshed}


def write_readable(kb: Memory):
    live = [f for f in kb.data["facts"] if f["status"] != "refuted"]
    lines = ["# General knowledge (generated from huygens.json; do not edit by hand)", "",
             f"{len(live)} facts, {len(kb.data['facts']) - len(live)} refuted, {len(kb.data['skills'])} skills. "
             "Statuses: verified = checked against the Players' own tool calls; observed = seen in play, not checked; "
             "refuted = shown wrong (kept so it is not learned again).", "", kb.render("facts"), "", "## refuted",
             kb.render("refuted"), "", "## skills", ""]
    lines += [render_skill(s, full=True) + "\n" for s in kb.data["skills"]]
    (KB_DIR / READABLE).write_text("\n".join(lines), encoding="utf-8")


def commit(message: str) -> str:
    """Commits only the general level's files; nothing else in the shared working tree."""
    if KB_DIR != ROOT / "knowledge":
        return "not committed (test folder)"
    files = [str(KB_DIR / "huygens.json"), str(KB_DIR / READABLE)]
    subprocess.run(["git", "add", *files], cwd=ROOT, capture_output=True)
    res = subprocess.run(["git", "commit", "-m", message, "--", *files], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (res.stdout + res.stderr).strip()
    if res.returncode == 0:
        return out.splitlines()[0] if out else "committed"
    if "nothing to commit" in out or "no changes added" in out:
        return "nothing to commit"
    # The public-repo hook refused (a path, an IP, ...): the general level stays uncommitted, and says why, loudly.
    return "COMMIT REFUSED, knowledge/ left uncommitted: " + " | ".join(out.splitlines()[-6:])


__all__ = ["general", "exists", "import_into", "write_readable", "commit", "render_fact"]


@contextmanager
def lock(wait_s: float = 4 * 3600):
    """One writer of the general level at a time: the two runs of a pair end together and both promote.

    SQLite holds an operating system lock on an empty file, so it is gone with a killed process."""
    path = KB_DIR / ".lock"
    db = sqlite3.connect(path, timeout=wait_s, isolation_level=None)
    try:
        try:
            db.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as e:
            raise TimeoutError(f"the general level is locked by another retro ({path}): {e}") from e
        yield
    finally:
        db.close()


def exclude(kb: Memory, ids: list[str], reason: str, where: str) -> list[str]:
    """Takes facts off the general level without losing them: they move to `excluded` with the reason, are never
    loaded into a run, and stay in the file for the record."""
    out = []
    for fid in ids:
        f = kb.fact(fid)
        kb.data["facts"].remove(f)
        kb.data.setdefault("excluded", []).append({**f, "excluded": {"why": reason, "where": where}})
        out.append(fid)
    kb.save()
    return out
