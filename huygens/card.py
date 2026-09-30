"""The memory card: what every episode starts with, built by a script from the memory file and the last transcript.

No model writes it. It holds the Player's own goal and next steps, its summary of the last episode, how the last
episode really ended (its last calls, from the transcript), and an index of the rest of the memory.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .store import TOPICS, Memory, render_fact, render_journal, render_skill

HANDOFF_CALLS = 10
LABELLED_SHOWN = 40


def overview(mem: Memory) -> str:
    d = mem.data
    out = ["## Now (your goal and next steps; now_set changes them)", mem.render("now")]
    if d["journal"]:
        out += ["", "## Your summary of the last episode", render_journal(d["journal"][-1])]
    out += ["", "## What your memory holds (memory_read / memory_search; all free)"]
    live = [f for f in d["facts"] if f["status"] != "refuted"]
    by_topic = Counter(f["topic"] for f in live)
    if live:
        verified = sum(1 for f in live if f["status"] == "verified")
        out.append(f"- facts: {len(live)} ({verified} verified), by topic: "
                   + ", ".join(f"{t} {by_topic[t]}" for t in TOPICS if by_topic[t])
                   + " -> memory_read(\"facts:<topic>\")")
    else:
        out.append("- facts: none yet (fact_add)")
    refuted = len(d["facts"]) - len(live)
    if refuted:
        out.append(f"- refuted facts (claims found wrong; kept so they are not learned again): {refuted} -> "
                   "memory_read(\"refuted\")")
    disputed = [f for f in live if f["status"] == "disputed"]
    if disputed:
        out.append("- DISPUTED facts (the game showed something against them; settle them when you can):")
        out += [f"  {render_fact(f)}" for f in disputed[:8]]
    skills = [s for s in d["skills"] if s["status"] != "retired"]
    if skills:
        out.append(f"- skills ({len(skills)}; memory_read(\"S<n>\") shows the steps):")
        out += [f"  {render_skill(s)}" for s in skills]
    else:
        out.append("- skills: none yet (skill_add packages a routine you repeat)")
    places = d["places"]
    labelled = [p for p in places if p.get("label")]
    out.append(f"- places: {len(places)} ({len(labelled)} labelled by you; the arena keeps what you last saw at each) "
               "-> memory_read(\"places\") or (\"places:<x> <z> [r]\")")
    if labelled:
        out.append("  " + "; ".join(f"{p['id']} {p['label']} {' '.join(map(str, p['pos']))}"
                                    for p in labelled[:LABELLED_SHOWN]))
    if d["projects"]:
        out.append("- projects: " + ", ".join(f"project:{n} ({len(p['text'])} chars)" for n, p in d["projects"].items()))
    out.append(f"- journal: {len(d['journal'])} entries -> memory_read(\"journal:<n>\")")
    archive = mem.archive_names()
    if archive:
        out.append("- archive (your old notes from before this memory; search them with memory_search): "
                   + ", ".join(f"archive:{n}" for n, _ in archive))
    return "\n".join(out)


def _brief(value: Any, limit: int = 110) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + "…"


def last_calls(transcript: Path, n: int = HANDOFF_CALLS) -> list[str]:
    """The last game calls of an episode, each with how it came back."""
    uses: dict[str, tuple[str, dict]] = {}
    calls: list[str] = []
    try:
        lines = transcript.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    for raw in lines:
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        content = (event.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if block.get("type") == "tool_use":
                uses[block["id"]] = (block.get("name", "").removeprefix("mcp__arena__"), block.get("input") or {})
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in uses:
                name, args = uses.pop(block["tool_use_id"])
                if name.startswith(("memory_", "fact_", "skill_", "now_set", "journal_", "place_note", "project_",
                                    "knowledge_", "notes_", "run_info", "recipes", "uses", "search_items",
                                    "item_info", "multiblock", "quests")):
                    continue
                result = block.get("content")
                if isinstance(result, list):
                    result = " ".join(str(c.get("text", "")) for c in result if isinstance(c, dict))
                try:
                    parsed = json.loads(result) if isinstance(result, str) else {}
                except json.JSONDecodeError:
                    parsed = {}
                if isinstance(parsed, dict) and (parsed.get("ok") is False or "error" in parsed):
                    outcome = "FAILED: " + _brief(parsed.get("error") or parsed.get("result") or "", 120)
                else:
                    outcome = "ok"
                args_text = " ".join(f"{k}={_brief(v, 40)}" for k, v in args.items())
                calls.append(f"{name} {args_text} -> {outcome}")
    return calls[-n:]


def card(mem: Memory, previous: Path | None, fresh_tools: list[tuple[str, str]] | None = None) -> str:
    parts = ["# Your memory", overview(mem)]
    if fresh_tools:
        parts += ["", "## Tools newer than most of your memory",
                  "These appeared after much of your memory was written: " + ", ".join(t for t, _ in fresh_tools) + ". "
                  "Skills, facts and access notes written before them may describe a workaround one of them now does "
                  "in one step (read their descriptions in your tool list). Prefer the tool; when a skill or fact is "
                  "outdated by it, update or retire it."]
    if previous is not None and previous.exists():
        calls = last_calls(previous)
        if calls:
            parts += ["", "## How the last episode ended (the arena's record of its last game calls)",
                      *[f"{i}. {c}" for i, c in enumerate(calls, 1)],
                      "If it ended in the middle of something (a screen, items on the cursor, a half-filled machine), "
                      "finish or undo that first."]
    return "\n".join(parts)


# ------------------------------------------------------------ tools that came after the memory

MEMORY_TOOLS = {"memory_read", "memory_search", "now_set", "journal_write", "fact_add", "fact_update", "skill_add",
                "skill_update", "place_note", "project_write"}
RECENT_SESSIONS = 2  # a tool counts as new for this many sessions after it first appeared


def transcript_tools(transcript: Path) -> list[str]:
    """The tool list a session started with (the CLI's init event, the transcript's first lines)."""
    try:
        with open(transcript, encoding="utf-8") as f:
            for _, raw in zip(range(5), f):
                event = json.loads(raw)
                if event.get("type") == "system" and event.get("subtype") == "init":
                    return sorted(t.removeprefix("mcp__arena__") for t in event.get("tools") or [])
    except (OSError, json.JSONDecodeError):
        pass
    return []


def _where(transcript: Path) -> str:
    m = re.match(r"ep-(\d+)", transcript.name)
    return f"{transcript.parent.parent.name}#{int(m.group(1)) if m else 0}"


def note_tools(mem: Memory, latest: Path | None, baseline: Path | None = None):
    """Keeps, in the memory file, when each game tool first showed up (from the transcripts' tool lists), so the card
    can say which tools are newer than most of the memory. The first time, `baseline` (the oldest transcript at hand)
    stands for "before": the Player's old notes were written with those tools."""
    tools = mem.data.setdefault("tools", {})
    changed = False
    if not tools and baseline is not None:
        for t in transcript_tools(baseline):
            tools[t] = "before"
            changed = True
    if latest is not None:
        for t in transcript_tools(latest):
            if t not in tools:
                tools[t] = _where(latest)
                changed = True
    if changed:
        mem.save()


def new_tools(mem: Memory, sessions: list[str]) -> list[tuple[str, str]]:
    """Game tools that first appeared in the given (recent) sessions, oldest first."""
    recent = set(sessions)
    return [(t, w) for t, w in mem.data.get("tools", {}).items()
            if w != "before" and w.split("#")[0] in recent and t not in MEMORY_TOOLS]
