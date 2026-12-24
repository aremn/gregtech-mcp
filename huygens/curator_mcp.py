"""MCP server of the curator: the sessions that sort memory ("sleep"), promote a run into the general level, and
audit what they decided. No game.

It can do what the Player cannot: mark facts verified or refuted, merge them, fold the journal. A verdict about truth
must cite the calls it rests on and quote what they showed (checked by script against the evidence), and nothing on
the general level disappears without a trace (merges keep all evidence; a wrong fact is refuted, not deleted).

Environment, set by huygens/curator.py:
    HUYGENS_MODE          sort | migrate | promote | migrate-kb | audit
    HUYGENS_MEMORY_DIR    the memory being worked on (a run's memory, or knowledge/ for the general level)
    HUYGENS_SOURCE_DIR    promote: the run's memory whose entries are candidates
    HUYGENS_PROMOTE_FILE  promote: JSON list of the candidates (ids in the run's memory)
    HUYGENS_AUDIT_FILE    audit: JSON list of the decisions to judge
    HUYGENS_RUNS          JSON list of run folders whose transcripts are evidence
    HUYGENS_WHERE         how the edits are stamped, e.g. "short-24h-1-7#curator"
    ARENA_KNOWLEDGE_DIR   the old markdown knowledge base (read-only; the source in migrate-kb)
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
from huygens import review, scope  # noqa: E402
from huygens.card import overview  # noqa: E402
from huygens.evidence import Evidence, supports  # noqa: E402
from huygens.store import TOPICS, Memory, Refused  # noqa: E402

MODE = os.environ.get("HUYGENS_MODE", "sort")
MEMORY_DIR = Path(os.environ["HUYGENS_MEMORY_DIR"])
SOURCE_DIR = Path(os.environ["HUYGENS_SOURCE_DIR"]) if os.environ.get("HUYGENS_SOURCE_DIR") else None
PROMOTE_FILE = Path(os.environ["HUYGENS_PROMOTE_FILE"]) if os.environ.get("HUYGENS_PROMOTE_FILE") else None
AUDIT_FILE = Path(os.environ["HUYGENS_AUDIT_FILE"]) if os.environ.get("HUYGENS_AUDIT_FILE") else None
RUNS = [Path(p) for p in json.loads(os.environ.get("HUYGENS_RUNS", "[]"))]
WHERE = os.environ.get("HUYGENS_WHERE", "curator")
KNOWLEDGE_DIR = Path(os.environ["ARENA_KNOWLEDGE_DIR"]) if os.environ.get("ARENA_KNOWLEDGE_DIR") else None
GENERAL = MODE in ("promote", "migrate-kb")  # the general level: nothing is deleted, only merged or refuted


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


mcp = MCPServer(name="curator", instructions="Sort a memory, checking it against the evidence of what the Player "
                                             "really saw.")


def _ok(**kw: Any) -> dict[str, Any]:
    return {"ok": True, **kw}


def _err(e: Exception) -> dict[str, Any]:
    return {"ok": False, "error": str(e)}


def mem() -> Memory:
    return Memory(MEMORY_DIR)


def source() -> Memory:
    if SOURCE_DIR is None:
        raise Refused("there is no run memory in this mode")
    return Memory(SOURCE_DIR)


def _check(seen: str):
    ok, why = supports(evidence(), seen)
    if not ok:
        raise Refused(f"not accepted: {why}")


def _check_last(f: dict[str, Any]):
    """A verified or refuted status needs a call that supports it: this status, not the opposite one."""
    says = "against" if f["status"] == "refuted" else "for"
    _check(next((e["seen"] for e in reversed(f["evidence"])
                 if e.get("says") == says and re.search(r"#\d+\.\d+", e["seen"])), ""))


def _topic(topic: str) -> str:
    """The memory shows only known topics: a fact under another one would never be seen again."""
    topic = topic.strip().lower()
    if topic and topic not in TOPICS:
        raise Refused(f"topic must be one of: {', '.join(TOPICS)}")
    return topic


def _promote_queue() -> list[dict[str, Any]]:
    if not PROMOTE_FILE or not PROMOTE_FILE.exists():
        return []
    return [c for c in json.loads(PROMOTE_FILE.read_text(encoding="utf-8")) if not c.get("done")]


def _promote_done(run_id: str, how: str):
    items = json.loads(PROMOTE_FILE.read_text(encoding="utf-8"))
    for c in items:
        if c["id"].lower() == run_id.strip().lower():
            c["done"] = how
    PROMOTE_FILE.write_text(json.dumps(items, indent=1), encoding="utf-8")


# ------------------------------------------------------------ reading

@mcp.tool()
async def queue() -> dict[str, Any]:
    """What this session must get through (worked out by script): candidates to promote, facts to review, candidate
    duplicate pairs to decide, topics to read as a whole. Call it first and again until everything is 0."""
    m = mem()
    return _ok(**review.queue(m, _promote_queue() if MODE == "promote" else None))


@mcp.tool()
async def memory_read(what: str = "") -> dict[str, Any]:
    """Read the memory being worked on: "" (overview) | now | facts | facts:<topic> | refuted | skills | places |
    places:<x> <z> [r] | projects | project:<name> | journal[:n] | archive | archive:<name> | ids "F3 S2 P10"."""
    try:
        m = mem()
        return _ok(text=overview(m) if not what.strip() else m.render(what))
    except (Refused, ValueError) as e:
        return _err(e)


@mcp.tool()
async def memory_search(query: str, limit: int = 15) -> dict[str, Any]:
    """Search the memory being worked on, archive included."""
    try:
        return _ok(hits=mem().search(query, limit))
    except Refused as e:
        return _err(e)


@mcp.tool()
async def source_read(what: str = "") -> dict[str, Any]:
    """promote: read the run's memory the candidates come from (same `what` as memory_read)."""
    try:
        m = source()
        return _ok(text=overview(m) if not what.strip() else m.render(what))
    except (Refused, ValueError) as e:
        return _err(e)


@mcp.tool()
async def evidence_search(query: str, tool: str = "", limit: int = 15) -> dict[str, Any]:
    """Search every game tool call the Player made, and what came back, for words (optionally one tool, e.g.
    "machine", "use_block", "craft"). Lines start with the call's ref: run#episode.call."""
    return _ok(calls=len(evidence().calls), hits=evidence().search(query, tool, max(1, min(limit, 40))))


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
async def knowledge_list() -> dict[str, Any]:
    """The old markdown knowledge base (read-only)."""
    if not KNOWLEDGE_DIR:
        return _ok(entries=[])
    return _ok(entries=[{"name": p.stem, "bytes": p.stat().st_size} for p in sorted(KNOWLEDGE_DIR.glob("*.md"))
                        if p.name != "GENERAL.md"])


@mcp.tool()
async def knowledge_read(name: str) -> dict[str, Any]:
    """Read an entry of the old markdown knowledge base."""
    stem = name.removesuffix(".md")
    p = (KNOWLEDGE_DIR / f"{stem}.md") if KNOWLEDGE_DIR else None
    if not p or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", stem) or not p.exists():
        return _err(Refused(f"no entry {name}"))
    return _ok(content=p.read_text(encoding="utf-8"))


# ------------------------------------------------------------ facts

@mcp.tool()
async def fact_add(topic: str, text: str, seen: str = "", status: str = "") -> dict[str, Any]:
    """Add a fact. topic: one of tools, baritone, screens, machines, power, steam, fluids, ores, mining, crafting,
    items, world, danger, quests, time. seen: the evidence, citing the call(s) (run#episode.call) and what they showed.
    status: hypothesis | observed | verified | refuted; verified and refuted are accepted only if `seen` cites calls
    that really show it (checked)."""
    try:
        if status and status not in ("hypothesis", "observed", "verified", "refuted"):
            raise Refused("status: hypothesis, observed, verified or refuted")
        if status in ("verified", "refuted"):
            _check(seen)
        if GENERAL and scope.scoring(text):
            raise Refused(f"not accepted: {scope.RULE}")
        m = mem()
        res = m.add_fact(WHERE, topic, text, seen, by="curator", status=status or None)
        review.mark_reviewed(res["fact"])
        m.save()
        return _ok(fact=res["fact"]["id"], status=res["fact"]["status"], related=res["related"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def fact_set(id: str, op: str, text: str = "", seen: str = "", topic: str = "") -> dict[str, Any]:
    """op: verify | refute (seen must cite the calls, run#episode.call, and quote what they showed: checked) |
    keep (reviewed, nothing to change) | reset (back to hypothesis) | confirm | contradict | edit (text / topic) |
    delete (only duplicates and junk in a run's memory; never on the general level; a wrong claim is refuted)."""
    try:
        m = mem()
        op = op.strip().lower()
        if op == "delete":
            if GENERAL:
                raise Refused("nothing is deleted on the general level: merge duplicates, refute what is wrong")
            m.delete_fact(id)
            return _ok(deleted=id)
        if op == "keep":
            f = m.fact(id)
        else:
            if op in ("verify", "refute", "retract"):
                _check(seen)
            f = m.update_fact(WHERE, id, op, text, seen, topic, by="curator")
        review.mark_reviewed(f)
        m.save()
        return _ok(fact=f["id"], status=f["status"])
    except Refused as e:
        return _err(e)


def _merge(m: Memory, ids: list[str], text: str, topic: str = "") -> dict[str, Any]:
    old = [m.fact(i) for i in ids]
    if len(old) < 2:
        raise Refused("merge needs at least two ids")
    rank = ["refuted", "hypothesis", "disputed", "observed", "verified"]
    status = max((f["status"] for f in old), key=rank.index)
    if any(f["status"] == "disputed" for f in old):
        status = "disputed"
    for f in old:
        m.data["facts"].remove(f)
    merged = {"id": m._next_id("F"), "topic": _topic(topic) or old[0]["topic"], "text": " ".join(text.split())[:280],
              "status": status, "evidence": [e for f in old for e in f["evidence"]],
              "confirm": sum(f["confirm"] for f in old), "contradict": sum(f["contradict"] for f in old),
              "created": min(f["created"] for f in old), "updated": WHERE,
              # every fact behind it, through merges of merges: the audit sees them all and can restore them
              "merged": [i for f in old for i in (f["id"], *f.get("merged", []))]}
    copy = next((f for f in old if f.get("kb")), None)
    if copy:  # with its version, or the next import would take the merged text for an outdated copy
        merged.update({k: copy[k] for k in ("kb", "kb_version") if k in copy})
    review.mark_reviewed(merged)
    m.data["facts"].append(merged)
    return merged


@mcp.tool()
async def facts_merge(ids: list[str], text: str, topic: str = "") -> dict[str, Any]:
    """Merge facts that say the same thing (in whatever words) into one: all their evidence and counts are kept; the
    status is the best among them unless one is disputed. The old ids disappear."""
    try:
        m = mem()
        ids = [m.fact(i)["id"] for i in ids]
        merged = _merge(m, ids, text, topic)
        m.data.setdefault("decided", []).extend([[a, b, "merged"] for i, a in enumerate(ids) for b in ids[i + 1:]])
        m.save()
        return _ok(fact=merged["id"], status=merged["status"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def pair_verdict(a: str, b: str, verdict: str, text: str = "") -> dict[str, Any]:
    """Decide a candidate pair from the queue. verdict: merge (text = the merged claim) | distinct (they say different
    things) | contradict (they disagree: settle it with fact_set now, or both become disputed)."""
    try:
        m = mem()
        verdict = verdict.strip().lower()
        a, b = m.fact(a)["id"], m.fact(b)["id"]  # as the queue spells them
        if verdict == "merge":
            if not text:
                raise Refused("merge needs `text`: the one claim both say")
            merged = _merge(m, [a, b], text)
            m.data.setdefault("decided", []).append([a, b, "merged"])
            m.save()
            return _ok(fact=merged["id"])
        if verdict not in ("distinct", "contradict"):
            raise Refused("verdict: merge, distinct or contradict")
        fa, fb = m.fact(a), m.fact(b)
        if verdict == "contradict":
            for f in (fa, fb):
                if f["status"] not in ("refuted", "verified"):
                    f["status"] = "disputed"
        m.data.setdefault("decided", []).append([a, b, verdict])
        m.save()
        return _ok(decided=[a, b, verdict])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def topic_swept(topic: str) -> dict[str, Any]:
    """Say you read all facts of a topic together (memory_read("facts:<topic>")) and merged every group that says the
    same thing in other words, and settled every pair that disagrees."""
    m = mem()
    swept = m.data.setdefault("swept_now", [])
    if topic not in swept:
        swept.append(topic)
    m.save()
    return _ok(swept=swept)


# ------------------------------------------------------------ promote (run -> general level)

@mcp.tool()
async def promote_fact(run_id: str, into: str = "", text: str = "", topic: str = "") -> dict[str, Any]:
    """Bring a candidate fact from the run's memory (run_id, e.g. "F12") into the general level: into="" adds it as a
    new general fact; into="F7" adds its evidence and counts to general fact F7 (same claim, maybe other words), with
    `text` rewording F7 if the run said it better. Coordinates and anything about one world do not belong here: skip
    those. A verified or refuted status comes only with evidence that passes the check."""
    try:
        m, src = mem(), source()
        f = src.fact(run_id)
        if scope.scoring(text or f["text"]):
            raise Refused(f"not accepted: {scope.RULE}. Reword it to the game fact alone, or skip it")
        if into:
            g = m.fact(into)
            seen, confirm, contradict = f["evidence"], f["confirm"], f["contradict"]
            # The run's copy of g, or of a fact merged into g: its counts already hold those of the general level.
            if f.get("kb") in (g["id"], *g.get("merged", [])):
                seen = [e for e in seen if e["where"].split("#")[0] == src.folder.parent.name
                        and e not in g["evidence"]]  # a retro that is run again counts nothing twice
                confirm = sum(e.get("says") == "for" for e in seen)
                contradict = sum(e.get("says") == "against" for e in seen)
            g["evidence"] = g["evidence"] + seen
            g["confirm"] += confirm
            g["contradict"] += contradict
            if text:
                g["text"] = " ".join(text.split())[:280]
            if f["status"] == "verified" and g["status"] in ("hypothesis", "observed"):
                _check_last(f)
                g["status"] = "verified"
            if f["status"] in ("refuted", "disputed") and g["status"] != "refuted":
                g["status"] = "disputed"
            g["updated"] = WHERE
            review.mark_reviewed(g)
            gid = g["id"]
        else:
            if f["status"] in ("verified", "refuted"):  # a Player may withdraw a fact without any evidence
                _check_last(f)
            new = {**{k: f[k] for k in ("topic", "status", "evidence", "confirm", "contradict")},
                   "id": m._next_id("F"), "text": " ".join((text or f["text"]).split())[:280],
                   "created": WHERE, "updated": WHERE}
            if topic:
                new["topic"] = _topic(topic)
            review.mark_reviewed(new)
            m.data["facts"].append(new)
            gid = new["id"]
        f["kb"] = gid
        src.save()
        m.save()
        _promote_done(run_id, f"into {gid}")
        return _ok(general=gid)
    except (Refused, KeyError) as e:
        return _err(e)


@mcp.tool()
async def promote_skill(run_id: str, into: str = "") -> dict[str, Any]:
    """Bring a proven skill from the run's memory into the general level (into="S3" replaces general skill S3 with it
    if it is the better version of the same routine)."""
    try:
        m, src = mem(), source()
        s = src.skill(run_id)
        body = {k: s[k] for k in ("name", "when", "steps", "expect", "pitfalls")}
        if scope.scoring(" ".join([body["name"], body["when"], *body["steps"], body["expect"]])):
            raise Refused(f"not accepted: {scope.RULE}")
        if into:
            g = m.skill(into)
            g.update(body)
            uses, ok = s.get("counted", [0, 0])  # a session that continues a run brings its promoted skills along
            g["uses"], g["ok"] = g["uses"] + s["uses"] - uses, g["ok"] + s["ok"] - ok
            g["updated"] = WHERE
            gid = g["id"]
        else:
            g = m.add_skill(WHERE, TOOLS, **body)
            g.update({"status": s["status"], "uses": s["uses"], "ok": s["ok"]})
            gid = g["id"]
        m.save()
        s["kb"], s["counted"] = gid, [s["uses"], s["ok"]]
        src.save()
        _promote_done(s["id"], f"into {gid}")
        return _ok(general=gid)
    except (Refused, KeyError) as e:
        return _err(e)


@mcp.tool()
async def skip(run_id: str, why: str) -> dict[str, Any]:
    """Leave a promotion candidate out of the general level (why: e.g. "about this world only", "already there as
    F4", "evidence does not hold")."""
    if not why.strip():
        return _err(Refused("say why"))
    _promote_done(run_id, f"skipped: {why.strip()[:200]}")
    return _ok(skipped=run_id)


# ------------------------------------------------------------ skills, places, plans, journal

@mcp.tool()
async def skill_add(name: str, when: str, steps: list[str], expect: str = "", pitfalls: list[str] | None = None,
                    proven: bool = False) -> dict[str, Any]:
    """Add a skill (same rules as the Player's: steps name tools, no coordinates, no item ids, true at every tier).
    proven=True only if the evidence shows it working several times."""
    try:
        m = mem()
        s = m.add_skill(WHERE, TOOLS, name, when, steps, expect, pitfalls)
        if proven:
            m.update_skill(WHERE, TOOLS, s["id"], "prove", by="curator")
        return _ok(skill=s["id"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def skill_set(id: str, op: str, note: str = "", name: str = "", when: str = "", steps: list[str] | None = None,
                    expect: str = "", pitfalls: list[str] | None = None) -> dict[str, Any]:
    """op: edit | retire | prove | delete (delete not on the general level: retire instead)."""
    try:
        m = mem()
        if op == "delete":
            if GENERAL:
                raise Refused("nothing is deleted on the general level: retire it")
            m.data["skills"].remove(m.skill(id))
            m.save()
            return _ok(deleted=id)
        s = m.update_skill(WHERE, TOOLS, id, op, note, by="curator", name=name, when=when, steps=steps, expect=expect,
                           pitfalls=pitfalls)
        return _ok(skill=s["id"], status=s["status"])
    except Refused as e:
        return _err(e)


@mcp.tool()
async def place_note(x: int, y: int, z: int, label: str | None = None, access: str | None = None,
                     what: str = "", forget: bool = False) -> dict[str, Any]:
    """Label a place and say how to get at it (access); `what` is the block there if the evidence shows it.
    forget=True removes it."""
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


# ------------------------------------------------------------ audit

@mcp.tool()
async def audit_items() -> dict[str, Any]:
    """audit: the decisions to judge, each with the evidence it cites."""
    items = json.loads(AUDIT_FILE.read_text(encoding="utf-8")) if AUDIT_FILE and AUDIT_FILE.exists() else []
    return _ok(items=[{k: v for k, v in it.items() if k != "verdict"} | {"n": i} for i, it in enumerate(items)])


@mcp.tool()
async def audit_verdict(n: int, agree: bool, why: str) -> dict[str, Any]:
    """audit: your judgement of item n. agree=False if the cited evidence does not show the claim, or shows
    something else (it will be put back as it was)."""
    if not AUDIT_FILE or not AUDIT_FILE.exists():
        return _err(Refused("nothing to audit"))
    items = json.loads(AUDIT_FILE.read_text(encoding="utf-8"))
    if not 0 <= n < len(items):
        return _err(Refused(f"no item {n}"))
    items[n]["verdict"] = {"agree": bool(agree), "why": why.strip()[:400]}
    AUDIT_FILE.write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
    return _ok(left=sum(1 for it in items if "verdict" not in it))


# Each mode sees only its own tools.
_ALLOWED = {
    "audit": {"audit_items", "audit_verdict", "evidence_search", "evidence_read", "evidence_episode", "evidence_episodes"},
    "promote": None, "migrate-kb": None, "sort": None, "migrate": None,
}
_NOT_IN = {"sort": {"source_read", "promote_fact", "promote_skill", "skip", "audit_items", "audit_verdict"},
           "migrate": {"source_read", "promote_fact", "promote_skill", "skip", "audit_items", "audit_verdict"},
           "promote": {"place_note", "project_write", "now_set", "journal_session", "audit_items", "audit_verdict"},
           "migrate-kb": {"source_read", "promote_fact", "promote_skill", "skip", "place_note", "project_write",
                          "now_set", "journal_session", "audit_items", "audit_verdict"}}
for _name in list(mcp._tool_manager._tools):
    allowed = _ALLOWED.get(MODE)
    if (allowed is not None and _name not in allowed) or _name in _NOT_IN.get(MODE, set()):
        mcp.remove_tool(_name)

if __name__ == "__main__":
    mcp.run()
