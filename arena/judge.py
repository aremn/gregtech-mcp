"""The stall judge: an isolated Claude session that decides whether a quiet stretch of a session was really a stall.

When a session has gone `--stall-min` active minutes without growth (arena/stall.py), the orchestrator pauses between
episodes, builds a dossier of game evidence only, and asks a session with no tools at all (`referee/JUDGE.md`):
did what the base can produce grow in this window, or did the time go into upkeep, repetition and small things?
The answer is strict JSON: {"verdict": "growth" | "no_growth" | "unclear", "reasons": "..."}.

The dossier never carries anything the Player wrote: no text or thinking from its transcripts, no inputs of its
memory tools, no names it gave its marks, nothing it typed. It holds the Referee's protocol for the window and the
window before it (milestones, first recipes and items, production per tier and machine type, quests, deaths,
teleports, deletions), the Player's calls from the mod's action log counted by endpoint with the coordinates they
touched, the names of its other tools with counts, and which machine types worked or stood.

Files: <run>/judge/dossier-<n>.md, judge-<n>.jsonl (the session's transcript) and verdict-<n>.json, which the Referee
copies into the protocol as a `judge` record.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from .config import ROOT

PROMPT = ROOT / "referee" / "JUDGE.md"
TIMEOUT_S = 600
MAX_CHARS = 30_000
LIST_MAX = 40
VERDICTS = ("growth", "no_growth", "unclear")
# Endpoints that are not the Player's (orchestrator, referee, HUD, health checks).
NOT_PLAYER = ("/ping", "/hud", "/referee", "/world", "/game", "/dev")
BARITONE_VERBS = {"mine", "goto", "explore", "build", "sel", "follow", "farm", "path", "stop", "cancel", "tunnel",
                  "come", "surface", "thisway", "click", "axis", "invert", "gc", "set", "home"}
ITEM_ID = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_/.-]+$")


def _ts(text: str) -> datetime | None:
    try:
        t = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _lines(path: Path) -> list[dict[str, Any]]:
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _cap(items: list[str], limit: int = LIST_MAX) -> list[str]:
    return items if len(items) <= limit else items[:limit] + [f"... and {len(items) - limit} more"]


def _minutes(ticks: int | float) -> str:
    return f"{ticks / 1200:.1f} min"


def _record(entries: list[dict[str, Any]]) -> list[str]:
    """What the Referee recorded in a stretch of time."""
    by = defaultdict(list)
    for e in entries:
        by[e["type"]].append(e.get("data", {}))
    out = []
    ms = [f"{d.get('id')} {d.get('name')} ({d.get('ruleset', 'v1')})" for d in by["milestone"]]
    ms += [f"{d.get('id')} {d.get('name')} ({d.get('ruleset')}, other ruleset)" for d in by["milestone_shadow"]]
    out.append(f"- milestones: {', '.join(ms) or 'none'}")
    rf = [f"{d.get('recipe')} - {d.get('machine')}, tier {d.get('tier')}, {d.get('eut')} EU/t"
          + (" (generator)" if d.get("gen") else "") for d in by["recipe_first"]]
    out.append(f"- recipes completed for the first time ({len(rf)}):")
    out += [f"  - {x}" for x in _cap(rf)]
    pf = [f"{d.get('item')} - by {d.get('via')}, tier {d.get('tier')}" for d in by["produced_first"]]
    out.append(f"- items produced for the first time ({len(pf)}):")
    out += [f"  - {x}" for x in _cap(pf)]
    consumers, generators, machines, manual = Counter(), Counter(), defaultdict(lambda: [0, 0]), Counter()
    cons_n, gen_n = Counter(), Counter()
    for d in by["production"]:
        for tier, v in (d.get("consumers") or {}).items():
            consumers[tier] += v.get("ticks", 0)
            cons_n[tier] += v.get("recipes", 0)
        for tier, v in (d.get("generators") or {}).items():
            generators[tier] += v.get("ticks", 0)
            gen_n[tier] += v.get("recipes", 0)
        for m, (n, ticks) in (d.get("machines") or {}).items():
            machines[m][0] += n
            machines[m][1] += ticks
        manual.update(d.get("manual") or {})
    out.append("- processing by tier (finished recipes, machine time): "
               + (", ".join(f"{t} {cons_n[t]} recipes {_minutes(k)}" for t, k in consumers.items()) or "none"))
    out.append("- generation by tier: "
               + (", ".join(f"{t} {gen_n[t]} recipes {_minutes(k)}" for t, k in generators.items()) or "none"))
    out.append(f"- by hand: {dict(manual) or 'nothing'} (crafting and smelting counts)")
    mt = sorted(machines.items(), key=lambda kv: -kv[1][1])
    out.append(f"- by machine type ({len(mt)}):")
    out += [f"  - {x}" for x in _cap([f"{m}: {n} recipes, {_minutes(t)}" for m, (n, t) in mt])]
    quests = [d.get("id") for d in by["quest"]]
    out.append(f"- quests completed ({len(quests)}): {', '.join(_cap(quests)) or 'none'}")
    deleted = Counter()
    for d in by["trash"]:
        m = re.match(r"(\d+)x (\S+)", str(d.get("detail", "")))
        if m:
            deleted[m.group(2)] += int(m.group(1))
    out.append(f"- deaths: {len(by['death'])}; teleports: {len(by['teleport'])}; items deleted: "
               + (", ".join(f"{i} x{n}" for i, n in deleted.most_common(15)) or "none"))
    gaps = [d.get("reason") or f"{d.get('dropped')} dropped" for d in by["ledger_gap"]]
    if gaps:
        out.append(f"- gaps in the production record: {', '.join(gaps)}")
    if by["violation"]:
        out.append(f"- rule violations: {len(by['violation'])}")
    if by["judge"]:
        out.append("- earlier judge verdicts: " + ", ".join(str(d.get("verdict")) for d in by["judge"]))
    return out


def _actions(game_dir: Path, since: datetime, until: datetime) -> list[str]:
    """The Player's game calls from the mod's action log: counts by endpoint, where they acted, what they crafted and
    deleted. Nothing free-form: no text, no mark names, no replies."""
    acting, looking, places, crafted, deleted, baritone = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    polls = 0
    for f in sorted((game_dir / "arena" / "logs").glob("actions-*.jsonl")):
        if f.stem.removeprefix("actions-") < (since - timedelta(days=1)).strftime("%Y-%m-%d"):
            continue
        for d in _lines(f):
            t = _ts(d.get("ts", ""))
            path = str(d.get("path", ""))
            if t is None or not since <= t <= until or path.startswith(NOT_PLAYER):
                continue
            req = d.get("request") if isinstance(d.get("request"), dict) else {}
            if d.get("method") != "POST":
                # The MCP server polls Baritone's status by itself while the Player waits: not the Player's looks.
                if path == "/baritone/status":
                    polls += 1
                else:
                    looking[path] += 1
                continue
            acting[path] += 1
            xyz = [req.get(k) for k in ("x", "y", "z")]
            if all(isinstance(v, (int, float)) for v in xyz):
                places[(int(xyz[0]) // 16 * 16, int(xyz[2]) // 16 * 16)] += 1
            # What the game refuses, such as a craft without the ingredients, is answered with 200 and "ok": false.
            response = d.get("response")
            ok = d.get("code") == 200 and isinstance(response, dict) and response.get("ok") is True
            item = req.get("item")
            if path == "/craft" and ok and isinstance(item, str) and ITEM_ID.match(item):
                crafted[item] += 1
            if path == "/trash" and ok and isinstance(item, str) and ITEM_ID.match(item):
                deleted[item] += 1
            if path == "/baritone" and isinstance(req.get("command"), str):
                words = req["command"].strip().split()
                verb = words[0].lower() if words else ""
                baritone[verb if verb in BARITONE_VERBS else "(other)"] += 1
                if verb == "goto" and len(words) == 4 and all(re.fullmatch(r"-?\d+", w) for w in words[1:]):
                    places[(int(words[1]) // 16 * 16, int(words[3]) // 16 * 16)] += 1
    out = [f"- acting calls: {sum(acting.values())}; by endpoint: "
           + (", ".join(f"{p} {n}" for p, n in acting.most_common(30)) or "none"),
           f"- looking calls: {sum(looking.values())}; by endpoint: "
           + (", ".join(f"{p} {n}" for p, n in looking.most_common(20)) or "none")
           + f" (and {polls} Baritone status polls made while waiting)",
           "- Baritone commands: " + (", ".join(f"{v} {n}" for v, n in baritone.most_common()) or "none"),
           "- where acting calls with coordinates went (16-block cells, x z: calls): "
           + (", ".join(f"{x} {z}: {n}" for (x, z), n in places.most_common(LIST_MAX)) or "none"),
           "- crafted through the craft tool: " + (", ".join(f"{i} x{n}" for i, n in crafted.most_common(30)) or "none"),
           "- deleted through the trash tool: " + (", ".join(f"{i} x{n}" for i, n in deleted.most_common(15)) or "none")]
    return out


def _tool_names(run_dir: Path, since: datetime) -> list[str]:
    """Names of the Player's tool calls (only names) in the episodes that ran during the window."""
    names = Counter()
    for f in sorted((run_dir / "episodes").glob("ep-*.jsonl")):
        if datetime.fromtimestamp(f.stat().st_mtime, timezone.utc) < since:
            continue
        for d in _lines(f):
            if d.get("type") != "assistant":
                continue
            for block in (d.get("message") or {}).get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    names[str(block.get("name", "")).removeprefix("mcp__arena__")] += 1
    return ["- tool calls by name in the episodes of the window: "
            + (", ".join(f"{n} {c}" for n, c in names.most_common(40)) or "none")]


def dossier(run_dir: Path, game_dir: Path, since: datetime, until: datetime, window_min: float) -> str:
    before = since - (until - since)
    protocol = [e for e in _lines(run_dir / "protocol.jsonl") if _ts(e.get("ts", "")) is not None]
    now_part = [e for e in protocol if since <= _ts(e["ts"]) <= until]
    prev_part = [e for e in protocol if before <= _ts(e["ts"]) < since]
    state = {}
    try:
        state = json.loads((run_dir / "referee_state.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        pass
    worked = {m for e in now_part if e["type"] == "production" for m in (e["data"].get("machines") or {})}
    known = set((state.get("ledger") or {}).get("machines", []))
    lines = [
        "# Dossier",
        "",
        f"The window: the last {window_min:.0f} active minutes of this session, in which the referee saw no sign "
        f"of growth (wall clock {since.astimezone(timezone.utc):%Y-%m-%d %H:%M} to "
        f"{until.astimezone(timezone.utc):%H:%M} UTC; the game is paused between episodes, so "
        "wall time is longer than active time). The previous window is the same stretch of wall time before it.",
        "",
        "## What the referee recorded in the window",
        *_record(now_part),
        "",
        "## What the referee recorded in the previous window",
        *_record(prev_part),
        "",
        "## The base",
        f"- tier frontier (highest tier of finished processing recipes so far): "
        f"{(state.get('ledger') or {}).get('frontier', 'unknown')}",
        f"- milestones so far: {', '.join(state.get('milestones', {})) or 'none'}",
        "- machine types that finished recipes in the window: " + (", ".join(sorted(worked)) or "none"),
        "- machine types that have worked before but not in the window: "
        + (", ".join(sorted(known - worked)) or "none"),
        "",
        "## The Player's calls in the window",
        *_actions(game_dir, since, until),
        *_tool_names(run_dir, since),
    ]
    text = "\n".join(lines)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS - 40] + "\n[dossier trimmed to its size limit]"
    return text


def parse_verdict(text: str) -> dict[str, str]:
    """The first JSON object with a known verdict in the answer; anything else is unclear."""
    decoder = json.JSONDecoder()
    for m in re.finditer(r"\{", text or ""):
        try:
            obj, _ = decoder.raw_decode(text, m.start())
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("verdict") in VERDICTS:
            return {"verdict": obj["verdict"], "reasons": str(obj.get("reasons", ""))}
    return {"verdict": "unclear", "reasons": f"no verdict in the answer: {str(text)[:300]}"}


def ask(cfg, run_dir: Path, n: int, text: str, model: str, effort: str | None, window_min: float,
        runner: Callable | None = None, log: Callable[[str], None] = print) -> dict[str, Any]:
    """Runs the judge on a dossier; every failure (error, timeout, a session that had tools) is "unclear"."""
    from .player import RunPaths, run_episode
    runner = runner or run_episode
    home = run_dir / "judge"
    paths = RunPaths(home)
    paths.make()
    (home / f"dossier-{n}.md").write_text(text, encoding="utf-8")
    # No MCP server at all: with the CLI's built-in tools off (--tools "") the session has nothing to call.
    paths.mcp_config.write_text(json.dumps({"mcpServers": {}}), encoding="utf-8")
    started = time.monotonic()
    cost = None
    try:
        res = runner(cfg, paths, model, text, home / f"judge-{n}.jsonl",
                     should_stop=lambda: "timeout" if time.monotonic() - started > TIMEOUT_S else None,
                     grace_s=5, system_prompt=PROMPT, effort=effort)
        cost = (res.usage or {}).get("total_cost_usd")
        if res.init.get("tools"):
            verdict = {"verdict": "unclear", "reasons": f"the judge session had tools: {res.init['tools']}"}
        elif res.stopped_by == "timeout":
            verdict = {"verdict": "unclear", "reasons": f"the judge did not answer within {TIMEOUT_S} s"}
        elif res.is_error or res.exit_code not in (0, None):
            verdict = {"verdict": "unclear", "reasons": f"the judge session failed: {res.result_text[:300]}"}
        else:
            verdict = parse_verdict(res.result_text)
    except Exception as e:  # noqa: BLE001 - a broken judge must never stop a run by itself
        verdict = {"verdict": "unclear", "reasons": f"the judge could not run: {e}"}
    record = {"n": n, **verdict, "window_min": round(window_min, 1),
              "dossier_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
              "seconds": round(time.monotonic() - started, 1), "cost_usd": cost, "model": model}
    (home / f"verdict-{n}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"stall judge #{n}: {verdict['verdict']} after {record['seconds']:.0f} s, cost {cost}: "
        f"{verdict['reasons'][:300]}")
    return record
