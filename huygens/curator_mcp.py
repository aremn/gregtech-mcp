"""MCP server of the curator: the session between campaign sessions that sorts the Player's memory ("sleep").

It can do what the Player cannot: mark facts verified or refuted, but only from evidence, i.e. the tool calls the
Player made and what came back (never the Referee's data), merge and delete entries, fold the journal. No game.

Environment, set by `python -m arena curate`:
    HUYGENS_MEMORY_DIR    the run's memory folder
    HUYGENS_RUNS          JSON list of run folders whose transcripts are evidence (the campaign so far)
    HUYGENS_WHERE         how the curator's edits are stamped, e.g. "short-24h-1-7#curator"
    ARENA_KNOWLEDGE_DIR   the knowledge base the Player reads (optional, read-only)
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
from huygens.card import overview  # noqa: E402
from huygens.evidence import Evidence  # noqa: E402
from huygens.store import Memory, Refused  # noqa: E402

MEMORY_DIR = Path(os.environ["HUYGENS_MEMORY_DIR"])
RUNS = [Path(p) for p in json.loads(os.environ.get("HUYGENS_RUNS", "[]"))]
WHERE = os.environ.get("HUYGENS_WHERE", "curator")
KNOWLEDGE_DIR = Path(os.environ["ARENA_KNOWLEDGE_DIR"]) if os.environ.get("ARENA_KNOWLEDGE_DIR") else None


def _player_tools() -> set[str]:
    """The Player's tool names: skill steps must name them."""
    src = (ROOT / "mcp" / "arena_mcp.py").read_text(encoding="utf-8") + (ROOT / "huygens" / "tools.py").read_text(
        encoding="utf-8")
    return set(re.findall(r"async def ([a-z_]+)\(", src)) - {"inner"}


TOOLS = _player_tools()
_evidence: Evidence | None = None


def evidence() -> Evidence:
    global _evidence
    if _evidence is None:
        _evidence = Evidence(RUNS)
    return _evidence


mcp = MCPServer(name="curator", instructions="Sort the Player's memory between campaign sessions, checking it "
                                             "against the evidence of what the Player really saw.")


def _ok(**kw: Any) -> dict[str, Any]:
    return {"ok": True, **kw}


def _err(e: Exception) -> dict[str, Any]:
    return {"ok": False, "error": str(e)}


def mem() -> Memory:
    return Memory(MEMORY_DIR)


@mcp.tool()
async def memory_read(what: str = "") -> dict[str, Any]:
    """Read the memory: "" (overview) | now | facts | facts:<topic> | refuted | skills | places | places:<x> <z> [r] |
    projects | project:<name> | journal[:n] | archive | archive:<name> (the Player's old notes) | ids "F3 S2 P10"."""
    try:
        m = mem()
        return _ok(text=overview(m) if not what.strip() else m.render(what))
    except (Refused, ValueError) as e:
        return _err(e)


@mcp.tool()
async def memory_search(query: str, limit: int = 15) -> dict[str, Any]:
    """Search the whole memory, archive included."""
    try:
        return _ok(hits=mem().search(query, limit))
    except Refused as e:
        return _err(e)


@mcp.tool()
async def evidence_search(query: str, tool: str = "", limit: int = 15) -> dict[str, Any]:
    """Search every game tool call the Player made in this campaign, and what came back, for words (optionally one
    tool, e.g. "machine", "use_block", "craft"). Lines start with the call's ref: run#episode.call."""
    hits = evidence().search(query, tool, max(1, min(limit, 40)))
    return _ok(calls=len(evidence().calls), hits=hits)


@mcp.tool()
async def evidence_episodes() -> dict[str, Any]:
    """Every episode in the evidence (run#episode) with its number of game calls."""
    return _ok(episodes=evidence().episodes())


@mcp.tool()
async def evidence_episode(episode: str, start: int = 0, limit: int = 80) -> dict[str, Any]:
    """One episode's game calls in order (episode like "short-24h-1-6#31"), one short line each: how it went."""
    return _ok(calls=evidence().episode(episode, max(0, start), max(1, min(limit, 150))))


@mcp.tool()
async def evidence_read(ref: str, around: int = 2) -> dict[str, Any]:
    """One call in full (ref from evidence_search), with the calls around it and what the Player said before each.
    A ref that is not a game call (e.g. a notes read) shows the nearest game call of that episode."""
    try:
        return _ok(text=evidence().read(ref, max(0, min(around, 6))))
    except KeyError as e:
        return _err(e)


@mcp.tool()
async def fact_add(topic: str, text: str, seen: str = "", status: str = "") -> dict[str, Any]:
    """Add a fact. topic: one of tools, baritone, screens, machines, power, steam, fluids, ores, mining, crafting,
    items, world, danger, quests, time. seen: the evidence, starting with its ref
    (e.g. "short-24h-1-6#31.21: machine showed ..."). status: hypothesis | observed | verified | refuted
    (verified only with evidence you read)."""
    try:
        if status and status not in ("hypothesis", "observed", "verified", "refuted"):
            raise Refused("status: hypothesis, observed, verified or refuted")
        if status == "verified" and not re.search(r"#\d+\.\d+", seen):
            raise Refused("verified needs `seen` citing the call it rests on (run#episode.call)")
        res = mem().add_fact(WHERE, topic, text, seen, by="curator", status=status or None)
        return _ok(fact=res["fact"]["id"], status=res["fact"]["status"], related=res["related"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def fact_set(id: str, op: str, text: str = "", seen: str = "", topic: str = "") -> dict[str, Any]:
    """op: verify | refute (seen must cite the call, run#episode.call, and say what it showed) | reset (back to
    hypothesis) | confirm | contradict | edit (text / topic) | retract | delete (gone without a trace: only for
    duplicates and junk, never for a wrong claim: refute those so they are not learned again)."""
    try:
        m = mem()
        op = op.strip().lower()
        if op == "delete":
            m.delete_fact(id)
            return _ok(deleted=id)
        if op in ("verify", "refute") and not re.search(r"#\d+\.\d+", seen):
            raise Refused(f"{op} needs `seen` citing the call it rests on (run#episode.call) and what it showed")
        f = m.update_fact(WHERE, id, op, text, seen, topic, by="curator")
        return _ok(fact=f["id"], status=f["status"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def facts_merge(ids: list[str], text: str, topic: str = "") -> dict[str, Any]:
    """Merge duplicates into one fact (keeps all their evidence and counts; the best status among them that is not
    contradicted). The old ids disappear."""
    try:
        m = mem()
        old = [m.fact(i) for i in ids]
        if len(old) < 2:
            raise Refused("merge needs at least two ids")
        rank = ["refuted", "hypothesis", "disputed", "observed", "verified"]
        status = max((f["status"] for f in old), key=rank.index)
        if any(f["status"] == "disputed" for f in old) and status == "verified":
            status = "disputed"
        for f in old:
            m.data["facts"].remove(f)
        m.data["facts"].append({
            "id": m._next_id("F"), "topic": topic or old[0]["topic"], "text": " ".join(text.split())[:280],
            "status": status, "evidence": [e for f in old for e in f["evidence"]][-8:],
            "confirm": sum(f["confirm"] for f in old), "contradict": sum(f["contradict"] for f in old),
            "created": min(f["created"] for f in old), "updated": WHERE, "merged": ids})
        m.save()
        return _ok(fact=m.data["facts"][-1]["id"], status=status)
    except Refused as e:
        return _err(e)


@mcp.tool()
async def skill_add(name: str, when: str, steps: list[str], expect: str = "", pitfalls: list[str] | None = None,
                    proven: bool = False) -> dict[str, Any]:
    """Add a skill (same rules as the Player's: steps name tools, no coordinates, no item ids, true at every tier).
    proven=True only if the evidence shows it working several times."""
    try:
        m = mem()
        s = m.add_skill(WHERE, TOOLS, name, when, steps, expect, pitfalls)
        if proven:
            m.update_skill(WHERE, TOOLS, s["id"], "prove")
        return _ok(skill=s["id"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def skill_set(id: str, op: str, note: str = "", name: str = "", when: str = "", steps: list[str] | None = None,
                    expect: str = "", pitfalls: list[str] | None = None) -> dict[str, Any]:
    """op: edit | retire | prove | delete."""
    try:
        m = mem()
        if op == "delete":
            m.data["skills"].remove(m.skill(id))
            m.save()
            return _ok(deleted=id)
        s = m.update_skill(WHERE, TOOLS, id, op, note, name=name, when=when, steps=steps, expect=expect,
                           pitfalls=pitfalls)
        return _ok(skill=s["id"], status=s["status"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def place_note(x: int, y: int, z: int, label: str | None = None, access: str | None = None,
                     what: str = "", forget: bool = False) -> dict[str, Any]:
    """Label a place and say how to get at it (access), as the Player's notes say; `what` is the block there if the
    evidence shows it. forget=True removes it."""
    try:
        m = mem()
        p = m.note_place(WHERE, [x, y, z], label, access, forget)
        if p and what:
            p["what"] = what
            m.save()
        return _ok(place=p["id"] if p else None)
    except Refused as e:
        return _err(e)


@mcp.tool()
async def project_write(name: str, text: str) -> dict[str, Any]:
    """Write (or delete, with empty text) a project: a longer plan text, up to 6000 characters, at most 8."""
    try:
        p = mem().write_project(WHERE, name, text)
        return _ok(project=name, chars=len(p["text"]) if p else 0)
    except Refused as e:
        return _err(e)


@mcp.tool()
async def now_set(goal: str | None = None, next_steps: list[str] | None = None,
                  blockers: list[str] | None = None) -> dict[str, Any]:
    """The Player's current goal, next steps (at most 8) and blockers (at most 5)."""
    try:
        return _ok(now=mem().set_now(WHERE, goal, next_steps, blockers))
    except Refused as e:
        return _err(e)


@mcp.tool()
async def journal_session(text: str, session: str, fold: bool = False, keep_last: int = 3) -> dict[str, Any]:
    """Add a summary of one session (run id, e.g. "short-24h-1-4") to the journal, up to 2800 characters.
    fold=True replaces that session's episode entries with it, except its last `keep_last` ones. Writing a session's
    summary again replaces the old one."""
    try:
        m = mem()
        journal = m.data["journal"]
        mine = [i for i, e in enumerate(journal) if e.get("kind") == "episode" and e["where"].startswith(session + "#")]
        entry = {"where": session, "min": None, "kind": "session", "text": " ".join(text.split())[:2800]}
        same = [i for i, e in enumerate(journal) if e.get("kind") == "session" and e["where"] == session]
        if same:  # a session has one summary: writing it again replaces it
            journal[same[0]] = entry
        elif fold and mine:
            drop = set(mine[: max(0, len(mine) - keep_last)])
            at = mine[0]
            journal[:] = [e for i, e in enumerate(journal) if i not in drop]
            journal.insert(min(at, len(journal)), entry)
        else:
            later = [i for i, e in enumerate(journal) if e.get("kind") == "session" and e["where"] > session]
            journal.insert(later[0] if later else len(journal), entry)
        m.save()
        return _ok(entries=len(journal))
    except Refused as e:
        return _err(e)


@mcp.tool()
async def knowledge_list() -> dict[str, Any]:
    """The knowledge base the Player can read (so memory does not copy it)."""
    if not KNOWLEDGE_DIR:
        return _ok(entries=[])
    return _ok(entries=[{"name": p.stem, "bytes": p.stat().st_size} for p in sorted(KNOWLEDGE_DIR.glob("*.md"))])


@mcp.tool()
async def knowledge_read(name: str) -> dict[str, Any]:
    """Read a knowledge-base entry."""
    p = (KNOWLEDGE_DIR / f"{name.removesuffix('.md')}.md") if KNOWLEDGE_DIR else None
    if not p or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", p.stem) or not p.exists():
        return _err(Refused(f"no entry {name}"))
    return _ok(content=p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    mcp.run()
