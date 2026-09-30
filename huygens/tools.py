"""The Player's memory tools, registered on the arena MCP server. None of them costs a game action.

The Player writes through fixed fields only; what it reads comes back as short text. The arena's own records (what
the Player last saw at a place) come in through `after_call`, which also adds the "instinct" hints to failures.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from . import instincts
from .card import overview
from .store import Memory, Refused

StatusFn = Callable[[], dict[str, Any]]


class Context:
    def __init__(self, folder: Path | None, status: StatusFn):
        self.folder = folder
        self.status = status
        self.tool_names: set[str] = set()
        self._opened_at: list[int] | None = None  # the block whose screen is open (from use_block)

    def memory(self) -> Memory:
        if self.folder is None:
            raise Refused("memory is not configured in this run")
        return Memory(self.folder)

    def where(self) -> str:
        s = self.status()
        return f"{s.get('run', '?')}#{s.get('episode', '?')}"

    def minute(self) -> float | None:
        return self.status().get("active_minutes_used")


def _ok(**kw: Any) -> dict[str, Any]:
    return {"ok": True, **kw}


def _refused(e: Exception) -> dict[str, Any]:
    return {"ok": False, "error": str(e)}


def register(mcp: Any, ctx: Context, hud_line: Callable[[str], Callable]):
    def names() -> set[str]:
        if not ctx.tool_names:
            try:
                ctx.tool_names = set(mcp._tool_manager._tools)
            except AttributeError:
                ctx.tool_names = set()
        return ctx.tool_names

    @mcp.tool()
    @hud_line("recall: {what}")
    async def memory_read(what: str = "") -> dict[str, Any]:
        """Read your memory. what: "" (overview: goal, next steps, what is in memory) | now | facts | facts:<topic> |
        refuted | skills | places | places:<x> <z> [radius] | places:<word> | projects | project:<name> |
        journal[:n] | archive | archive:<name> | ids like "F3 S2 P10" (full entries with evidence). Free."""
        try:
            mem = ctx.memory()
            return _ok(text=overview(mem) if not what.strip() else mem.render(what))
        except (Refused, ValueError) as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("recall: {query}")
    async def memory_search(query: str, limit: int = 12) -> dict[str, Any]:
        """Search all your memory (facts, skills, places, projects, journal, archived old notes) for words. Free."""
        try:
            return _ok(hits=ctx.memory().search(query, max(1, min(limit, 30))))
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("update plan")
    async def now_set(goal: str | None = None, next_steps: list[str] | None = None,
                      blockers: list[str] | None = None) -> dict[str, Any]:
        """Your current goal, the next steps (at most 8, nearest first) and what blocks you (at most 5). Every
        episode starts by showing them to you: keep them true. Omitted fields stay as they are. Free."""
        try:
            return _ok(now=ctx.memory().set_now(ctx.where(), goal, next_steps, blockers))
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("write journal")
    async def journal_write(text: str) -> dict[str, Any]:
        """This episode's summary for your future self (up to 700 characters): what you did, what changed in the
        world, what is half done (an open screen, items left in a machine). One per episode: writing again replaces
        it. The next episode starts by showing it. Free."""
        try:
            return _ok(entry=ctx.memory().write_journal(ctx.where(), ctx.minute(), text))
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("remember a fact")
    async def fact_add(topic: str, text: str, seen: str = "") -> dict[str, Any]:
        """Remember one claim about the game or the tools (up to 280 characters), e.g. how a machine behaves.
        topic: one of tools, baritone, screens, machines, power, steam, fluids, ores, mining, crafting, items, world, danger, quests, time.
        seen: what the game actually showed you that backs it (a tool reply, a number, an error). Without it the fact
        is only a hypothesis. You cannot mark a fact verified: that is checked later against what really happened.
        Do not store recipes (the recipe viewer has them) or coordinates (place_note). The reply lists facts that
        look related: if one of them says otherwise, settle it with fact_update. Free."""
        try:
            res = ctx.memory().add_fact(ctx.where(), topic, text, seen)
            out = _ok(fact=res["fact"]["id"], status=res["fact"]["status"])
            if res["related"]:
                out["related"] = res["related"]
                out["check"] = "do these agree with the new fact? If one is wrong, fact_update it (contradict/retract)."
            return out
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("update fact {id}")
    async def fact_update(id: str, op: str, text: str = "", seen: str = "", topic: str = "") -> dict[str, Any]:
        """Change a fact. op:
        - confirm: the game showed it again (seen = what it showed)
        - contradict: the game showed something against it (seen = what); the fact becomes DISPUTED
        - edit: a better wording (text; topic optional)
        - retract: it was wrong; it stays as REFUTED so you do not learn it again (seen = why). Free."""
        try:
            f = ctx.memory().update_fact(ctx.where(), id, op.strip().lower(), text, seen, topic)
            return _ok(fact=f["id"], status=f["status"], confirm=f["confirm"], contradict=f["contradict"])
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("remember a skill: {name}")
    async def skill_add(name: str, when: str, steps: list[str], expect: str = "",
                        pitfalls: list[str] | None = None) -> dict[str, Any]:
        """Package a routine you repeat into a skill: how to do something with your tools that stays true at every
        tier and everywhere (e.g. "fill a machine tank from buckets", "bring a chest's items to a machine").
        when: when to use it. steps: up to 14, each naming the tool that does it, with placeholders for what varies
        ({machine}, {side}, {tank}, {item}); a step may run another skill ("skill S2"). expect: how you know it
        worked. pitfalls: what went wrong before. No coordinates and no item ids: those change; what is where goes to
        place_note, recipes stay in the recipe viewer. Report each use with skill_update (used / failed). Free."""
        try:
            s = ctx.memory().add_skill(ctx.where(), names(), name, when, steps, expect, pitfalls)
            return _ok(skill=s["id"], status=s["status"])
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("skill {id}: {op}")
    async def skill_update(id: str, op: str, note: str = "", name: str = "", when: str = "",
                           steps: list[str] | None = None, expect: str = "",
                           pitfalls: list[str] | None = None) -> dict[str, Any]:
        """op: used (it worked) | failed (note = which step and what the game said) | edit (new name / when / steps /
        expect / pitfalls) | retire (it is no longer worth keeping; note = why). A skill that keeps working becomes
        proven. Free."""
        try:
            s = ctx.memory().update_skill(ctx.where(), names(), id, op.strip().lower(), note, name=name, when=when,
                                          steps=steps, expect=expect, pitfalls=pitfalls)
            return _ok(skill=s["id"], status=s["status"], uses=s["uses"], ok=s["ok"])
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("note place {x} {y} {z}")
    async def place_note(x: int, y: int, z: int, label: str | None = None, access: str | None = None,
                         forget: bool = False) -> dict[str, Any]:
        """Your words about a place: label (what it is to you, e.g. "boiler 3", "clay pit") and access (how to get
        at it: where to stand, which face opens it). What you last saw there (a machine's state, a chest's contents)
        is kept by itself whenever you look. forget=True removes the place. Free."""
        try:
            p = ctx.memory().note_place(ctx.where(), [x, y, z], label, access, forget)
            return _ok(place=p["id"] if p else None)
        except Refused as e:
            return _refused(e)

    @mcp.tool()
    @hud_line("write project {name}")
    async def project_write(name: str, text: str) -> dict[str, Any]:
        """A named longer text for a plan that does not fit the goal and next steps: a bill of materials, a build
        order, a route (up to 6000 characters; at most 8 projects). It replaces the project's text; empty text
        deletes it. Free."""
        try:
            p = ctx.memory().write_project(ctx.where(), name, text)
            return _ok(project=name, chars=len(p["text"]) if p else 0)
        except Refused as e:
            return _refused(e)


def after_call(ctx: Context, method: str, path: str, body: dict[str, Any] | None, res: dict[str, Any],
               hints: bool = True) -> dict[str, Any]:
    """Runs after every call that reached the game: records what the Player saw at a place, and adds an instinct
    hint to a failure (not to a tool's own inner steps). Never fails the call."""
    try:
        _record(ctx, method, path, body or {}, res)
    except Exception:  # noqa: BLE001 - memory bookkeeping must never break a game action
        pass
    if not hints:
        return res
    try:
        hint = instincts.hint(path, body or {}, res)
        if hint:
            res["hint"] = hint
    except Exception:  # noqa: BLE001
        pass
    return res


def _pos(body: dict[str, Any]) -> list[int] | None:
    try:
        return [int(body["x"]), int(body["y"]), int(body["z"])]
    except (KeyError, TypeError, ValueError):
        return None


def _record(ctx: Context, method: str, path: str, body: dict[str, Any], res: dict[str, Any]):
    if ctx.folder is None or not isinstance(res, dict):
        return
    ok = res.get("ok") is not False and "error" not in res
    if path == "/use":
        ctx._opened_at = _pos(body) if ok and res.get("screen") else None
        return
    if path in ("/screen/close", "/screen/open_inventory"):
        ctx._opened_at = None
        return
    if not ok:
        return
    if path in ("/machine", "/observe"):
        pos = _pos(body)
        if pos:
            ctx.memory().seen_place(ctx.where(), ctx.minute(), pos, str(res.get("machine") or res.get("block") or ""),
                                    summarize_machine(res))
    elif path == "/screen" and method == "GET" and ctx._opened_at:
        text = summarize_screen(res)
        # A crafting table holds nothing between uses: "Crafting: empty" at every table is noise, not a memory.
        if text and not str(res.get("title") or res.get("screen") or "").lower().startswith("crafting"):
            ctx.memory().seen_place(ctx.where(), ctx.minute(), ctx._opened_at, "", text)
    elif path == "/break":
        pos = _pos(body)
        if pos:
            ctx.memory().gone_place(ctx.where(), pos, "you broke it")


def _items(content: Any) -> list[str]:
    out = []
    for c in content or []:
        if isinstance(c, dict):
            c = f"{c.get('count', 1)}x {c.get('id') or c.get('item')}"
        c = str(c)
        if c and "empty" not in c:
            out.append(c.replace("gtceu:", "").replace("minecraft:", ""))
    return out


def summarize_machine(res: dict[str, Any]) -> str:
    parts = [str(res.get("status") or "")]
    if res.get("progress"):
        parts.append(f"progress {res['progress']}")
    energy = res.get("energy")
    if isinstance(energy, dict) and energy.get("stored"):
        parts.append(f"energy {energy['stored']}")
    for key in ("temperature", "heat", "water", "steam"):
        if res.get(key) not in (None, ""):
            parts.append(f"{key} {res[key]}")
    for group in res.get("items") or []:
        if isinstance(group, dict):
            got = _items(group.get("content"))
            if got:
                parts.append(f"{group.get('io', '')}: {', '.join(got)}")
    for group in res.get("fluids") or []:
        if isinstance(group, dict):
            tanks = [str(t).replace("gtceu:", "") for t in group.get("tanks") or [] if not str(t).startswith("empty")]
            if tanks:
                parts.append(f"{group.get('io', '')} tanks: {', '.join(tanks)}")
    return "; ".join(p for p in parts if p)


def summarize_screen(res: dict[str, Any]) -> str:
    """The container's own slots (not the Player's inventory)."""
    slots = res.get("slots") or []
    got = []
    for s in slots:
        if isinstance(s, dict):
            if s.get("owner") == "player":
                continue
            item = s.get("item")
            if item:
                got.append(f"{item.get('count', 1)}x {item.get('id')}")
        else:
            text = str(s).split("   <- ", 1)[0]  # "<slot>: <item> x<n>   <- <Owner>" starts a slot group
            if ":" in text and "empty" not in text and "[ghost slot]" not in text:
                got.append(text.split(":", 1)[1].strip())
    title = res.get("title") or res.get("screen") or ""
    items = [g.replace("gtceu:", "").replace("minecraft:", "") for g in got]
    return f"{title}: {', '.join(items) if items else 'empty'}"[:300]
