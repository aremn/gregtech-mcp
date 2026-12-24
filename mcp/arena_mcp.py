"""MCP server for GregTech Arena: the Player's only window into the game.

Thin wrapper over the player endpoints of the `arena` mod plus the Player's memory (huygens/).
One process per episode (the Player session spawns it over stdio).

Environment, set by the orchestrator:
    ARENA_PORT            mod API port (default 25590)
    ARENA_NOTES_DIR       the run's memory folder (huygens.json, read and written through huygens.tools)
    ARENA_KNOWLEDGE_DIR   knowledge base snapshot (read-only; unset in the "from scratch" category)
    ARENA_STATUS_FILE     JSON with run status written by the orchestrator
    ARENA_EPISODE_ACTIONS game actions allowed in this episode (default 150)
    ARENA_MODE            "planning" before the run: the game is paused and game actions are refused
    ARENA_RULES           "pack" (the pack author's allowances: keepInventory, teleport to own marks) or "strict"
"""

import asyncio
import contextvars
import functools
import inspect
import json
import math
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer

sys.path.append(str(Path(__file__).resolve().parents[1]))  # the repo root, for huygens/: the Player's memory
from huygens import tools as huygens_tools  # noqa: E402

BASE = f"http://127.0.0.1:{os.environ.get('ARENA_PORT', '25590')}"
NOTES_DIR = Path(os.environ["ARENA_NOTES_DIR"]) if os.environ.get("ARENA_NOTES_DIR") else None
KNOWLEDGE_DIR = Path(os.environ["ARENA_KNOWLEDGE_DIR"]) if os.environ.get("ARENA_KNOWLEDGE_DIR") else None
STATUS_FILE = Path(os.environ["ARENA_STATUS_FILE"]) if os.environ.get("ARENA_STATUS_FILE") else None
ACTION_CAP = int(os.environ.get("ARENA_EPISODE_ACTIONS", "150"))
PLANNING = os.environ.get("ARENA_MODE") == "planning"
RULES = os.environ.get("ARENA_RULES", "strict")
STUCK_S = 30  # Baritone busy but not moving for this long: report it as stuck

NOTE_NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")

mcp = MCPServer(
    name="arena",
    instructions=(
        "You are playing Minecraft (GregTech CEu Modern Community Pack, Forge 1.20.1) through these tools. "
        "Movement, mining and building go through Baritone commands; observe with `state`. "
        "Baritone runs asynchronously: after issuing a command, call `wait_idle` before acting on the result. "
        "Your memory tools (memory_read, now_set, journal_write, fact_add, skill_add, place_note, project_write) "
        "are your only memory between episodes."
    ),
)

# trust_env=False: the game API is on loopback and must never go through a proxy from the environment.
_client = httpx.AsyncClient(base_url=BASE, timeout=15.0, trust_env=False)
_actions = 0
BUDGET_WARN = 10  # from this many actions left, every reply says so
QUIET_NUDGE_MIN = 1.0  # no line of text for this long: the next game call carries a reminder (at most once a minute)
_nudged_t = 0.0
_nudge: str | None = None


def _status() -> dict[str, Any]:
    if STATUS_FILE and STATUS_FILE.exists():
        try:
            return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {}


# ---- interrupts: a new danger or a failed action stops the rest of the batch the Player sent in that turn, and a
# danger stays in the way until the Player gets safe or accepts it (short-24h-1-6 died in lava running the rest of a
# batch after "ON FIRE, LOW HEALTH 2/20" had already come back).
TURN_FILE = Path(os.environ["ARENA_TURN_FILE"]) if os.environ.get("ARENA_TURN_FILE") else None
DANGER_KINDS = ("YOU ARE DEAD", "IN LAVA", "ON FIRE", "LOW HEALTH", "DROWNING", "SUFFOCATING", "LAVA NEARBY",
                "MACHINE EXPLODED", "EXPLOSION NEARBY", "CABLE BURNED", "CABLE OVERHEATING", "CABLE INSULATION MELTED")
ACK_GRACE_S = 60  # an acknowledged danger that comes back within this long does not interrupt again
MUTE_MAX_MIN = 10
_cut: tuple[int, str] | None = None  # (turn, why) - the rest of this turn's calls are refused
_armed: dict[str, str] = {}          # danger kind -> its alert, not yet acknowledged
_acked: dict[str, float] = {}        # danger kind -> when it was acknowledged
_muted: dict[str, float] = {}        # danger kind -> muted until (monotonic)
_in_action: contextvars.ContextVar[bool] = contextvars.ContextVar("in_action", default=False)
# Set by _gate until the tool's first request is let through: may it go during a danger (`escape`)?
_admitted: contextvars.ContextVar[bool | None] = contextvars.ContextVar("admitted", default=None)


def _turn() -> int:
    try:
        return int(TURN_FILE.read_text(encoding="utf-8")) if TURN_FILE else 0
    except (OSError, ValueError):
        return 0


def _kind(alert: str) -> str | None:
    return next((k for k in DANGER_KINDS if alert.startswith(k)), None)


def _cut_if_failed(result: dict[str, Any], method: str):
    """The rest of a batch was sent in the belief that its earlier actions work."""
    global _cut
    failed = result.get("ok") is False or ("error" in result and "ok" not in result)
    if failed and method == "POST" and _in_action.get() and _cut is None:
        _cut = (_turn(), f"a call failed: {str(result.get('error') or result.get('result'))[:160]}")


def _watch(result: dict[str, Any], method: str):
    """After every call: arm new dangers and cut the batch on a new danger or a failed action."""
    global _cut
    now = time.monotonic()
    present = {k: a for a in result.get("alerts") or [] if (k := _kind(a))}
    for k in list(_armed):
        if k not in present:
            del _armed[k]
    for k, alert in present.items():
        if k in _armed or _muted.get(k, 0) > now or now - _acked.get(k, -1e9) < ACK_GRACE_S:
            continue
        _armed[k] = alert
        _cut = (_turn(), alert)
    _cut_if_failed(result, method)


def _interrupted(escape: bool) -> dict[str, Any] | None:
    global _cut
    if _cut is not None:
        if _cut[0] == _turn():
            return {"ok": False, "error": f"INTERRUPTED by: {_cut[1]}. The rest of what you sent in this turn was "
                                          "not done: look at the situation and decide again."}
        _cut = None
    now = time.monotonic()
    live = {k: a for k, a in _armed.items() if _muted.get(k, 0) <= now}
    if live and not escape:
        return {"ok": False, "error": f"DANGER: {'; '.join(live.values())}. Get safe first (teleport, walk_to, move, "
                                      "look, baritone, respawn, baritone_stop, state), or alerts_ack() if you accept the risk "
                                      f"(alerts_mute(kind, minutes) silences one kind for up to {MUTE_MAX_MIN} min)."}
    return None


def _gate(escape: bool = False) -> dict[str, Any] | None:
    """Counts a game action; refuses once the episode must end, or while an interrupt is pending (`escape` actions
    still go: they are how the Player gets out). Notes tools are never gated."""
    global _actions
    if PLANNING:
        return {"ok": False, "error": "planning phase: the game is paused and cannot be played yet. Read (quests, "
                                      "recipes, uses, search_items, multiblock, item_info, ore_map, state, marks, surface_map, knowledge base) "
                                      "and write your plan "
                                      "into your memory (now_set, project_write); the run starts after this session."}
    if _status().get("wrap_up"):
        return {"ok": False, "error": "episode is ending: bring your memory up to date (journal_write, now_set), then stop "
                                      "(reply without calling tools)."}
    if _actions >= ACTION_CAP:
        return {"ok": False, "error": f"episode action limit reached ({ACTION_CAP}). Bring your memory up to date "
                                      "(journal_write, now_set), then stop (reply without calling tools)."}
    if (refused := _interrupted(escape)) is not None:
        return refused  # not counted: nothing was done
    _in_action.set(True)
    _admitted.set(escape)
    _actions += 1
    global _nudge, _nudged_t
    quiet = _status().get("quiet_min", 0)
    if quiet >= QUIET_NUDGE_MIN and time.monotonic() - _nudged_t >= 60:
        _nudged_t = time.monotonic()
        _nudge = (f"You have written no line of text for {quiet:.0f} min, and viewers see only your text lines. "
                  "Now write one short line: what you are doing and why (at least one a minute).")
    return None


# The game's API serves one request at a time. Parallel tool calls wait here, one by one, so the orchestrator's
# health check gets in between them (six queued 10-second `move`s once made it think the game was dead).
_game_lock = asyncio.Lock()


_EVENT_ALERTS_SEEN: set[str] = set()


def _danger(result: dict[str, Any]) -> bool:
    """An alert worth interrupting a wait for. Lava merely nearby is not (Baritone walks past it all the time); a full
    inventory only while Baritone is mining (everything it digs is then lost); an explosion only the first time (its
    alert lasts two minutes)."""
    mining = any("mine" in str(p).lower() for p in result.get("processes") or [])
    danger = False
    for a in result.get("alerts") or []:
        if a.startswith(("MACHINE EXPLODED", "EXPLOSION NEARBY", "CABLE ")):
            if a not in _EVENT_ALERTS_SEEN:
                _EVENT_ALERTS_SEEN.add(a)
                danger = True
        elif not a.startswith("LAVA NEARBY") and (mining or not a.startswith("INVENTORY FULL")):
            danger = True
    return danger


async def _call(method: str, path: str, **kwargs) -> dict[str, Any]:
    global _actions
    try:
        async with _game_lock:
            # A call of the same batch may have failed or met a danger while this one waited for its turn.
            escape = _admitted.get()
            _admitted.set(None)
            if escape is not None and (refused := _interrupted(escape)) is not None:
                _actions -= 1
                return refused
            resp = await _client.request(method, path, **kwargs)
    except httpx.TransportError as e:
        res = {"ok": False, "error": "the game did not answer in time; retry" if isinstance(e, httpx.TimeoutException)
               else "the game is not reachable right now; wait_idle a little and retry"}
        _cut_if_failed(res, method)
        return res
    res = resp.json()
    if isinstance(res, dict):
        _remember_lava(res)
    if isinstance(res, dict) and not PLANNING:
        # What the Player saw at a place goes into its memory; a failure gets an instinct hint (huygens/).
        sent = kwargs.get("json") or kwargs.get("params") or {}
        res = huygens_tools.after_call(_memory, method, path, sent, res, hints=not sent.get("quiet"))
    quiet = (kwargs.get("params") or {}).get("quiet") or (kwargs.get("json") or {}).get("quiet")
    if isinstance(res, dict) and not PLANNING and not quiet:  # a tool's own inner steps do not interrupt it
        _watch(res, method)
    global _nudge
    if _nudge and isinstance(res, dict):
        res["note"], _nudge = _nudge, None
    if isinstance(res, dict) and not PLANNING:
        # The budget in every reply (the Player could not tell how many it had left and was cut off mid-task).
        left = max(0, ACTION_CAP - _actions)
        res["actionsLeft"] = left
        if left <= BUDGET_WARN:
            res["budget"] = (f"{left} game actions left in this episode: finish the current step, close any screen "
                             "and bring your memory up to date (journal_write, now_set) before they run out.")
    return res


# Lava the alerts have named in this episode (one MCP process is one episode). Breaking a block next to such a cell
# opens the way for it: short-24h-1-7 died twice so, the second time 1.5 h after writing down the lesson.
_lava_seen: set[tuple[int, int, int]] = set()
_CELL = re.compile(r"\((-?\d+) (-?\d+) (-?\d+)\)")


def _remember_lava(res: dict[str, Any]):
    for alert in res.get("alerts") or []:
        if isinstance(alert, str) and alert.startswith("LAVA NEARBY"):
            _lava_seen.update(tuple(int(v) for v in m.groups()) for m in _CELL.finditer(alert))


def _lava_next_to(x: int, y: int, z: int) -> list[tuple[int, int, int]]:
    around = {(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)}
    return sorted(around & _lava_seen)


def _hud_line(template: str):
    """Shows the call in the HUD's action list, like the mod does for calls that reach the game: tools that only read
    notes or wait never reach it. `template` is formatted with the call's arguments."""
    def wrap(fn):
        sig = inspect.signature(fn)

        @functools.wraps(fn)
        async def inner(*args, **kwargs):
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            try:
                async with _game_lock:
                    await _client.post("/hud/log", json={"line": template.format(**bound.arguments)}, timeout=2.0)
            except Exception:  # noqa: BLE001 - the HUD is for viewers; never let it fail a tool
                pass
            return await fn(*args, **kwargs)
        return inner
    return wrap


# ---------------------------------------------------------------- game

@mcp.tool()
@_hud_line('check state and inventory')
async def state() -> dict[str, Any]:
    """Player position, health/food, time of day, full inventory, open screen and the block or entity under the crosshair.

    The inventory lists "<slot>: <item> x<count>" for what you carry. Slots: 0-8 hotbar, 9-35 main, 36-39 armor
    (feet..head), 40 offhand.
    """
    # It only reads, so it also works while planning, and during a danger (looking is part of getting safe).
    if not PLANNING and (refused := _gate(escape=True)) is not None:
        return refused
    return await _call("GET", "/state")


@mcp.tool()
async def baritone(command: str) -> dict[str, Any]:
    """Run a Baritone command (without the leading '#'). Returns right away; use `wait_idle` to wait for completion.

    Useful commands:
      goto <x> <y> <z> | goto <x> <z>   walk to coordinates (to reach a block, `scan` for it first)
      mine [count] <block_id>...   e.g. `mine 4 oak_log birch_log`: mines targets in sight (about 10 blocks, line
                                   of sight; no x-ray). With none in sight it stops ("mine stopped: no target in
                                   sight") instead of searching; with targets in sight it cannot reach (logs up in
                                   leaves) it stops after a few seconds ("mine stopped: targets in sight but no way
                                   to reach them"). count = how many you want to HOLD in total. A `hint` says when
                                   you have no axe (for wood) or no pickaxe (for stone and ores)
      set <setting> <value>        other Baritone settings (see `help set`); legitMine stays on
      explore                      walk into unexplored terrain
      farm [radius]                harvest and replant crops
      stop                         cancel everything (same as `baritone_stop`)
      help [command]               Baritone's own help
    Baritone's replies to the command are returned in `messages`.
    Baritone picks the best tool from your whole inventory and uses it until it breaks.
    Refused (x-ray): `find`, and `goto <block>` (both search blocks you have not seen).
    Refused near lava: `sel fill/replace/walls/shell/cleararea` when lava is in or next to the selection (the builder
    walks into it); place those blocks with place_block.
    """
    if (refused := _gate(escape=True)) is not None:
        return refused
    result = await _call("POST", "/baritone", json={"command": command})
    if "seqBefore" in result:
        # Baritone prints on the next game tick; collect its replies.
        await asyncio.sleep(0.3)
        later = await _call("GET", "/baritone/status", params={"since": result["seqBefore"]})
        result["messages"] = later.get("messages", result.get("messages", []))
        result.pop("seqBefore", None)
    if result.get("accepted") and (hint := await _mine_hint(command)):
        result["hint"] = f"{result['hint']}; {hint}" if result.get("hint") else hint
    return result


@mcp.tool()
@_hud_line('check Baritone')
async def baritone_status(since: int = 0) -> dict[str, Any]:
    """Current Baritone activity: active processes, whether it is pathing, goal, and messages with seq > `since`."""
    return await _call("GET", "/baritone/status", params={"since": since})


@mcp.tool()
async def baritone_stop() -> dict[str, Any]:
    """Cancel whatever Baritone is doing."""
    return await _call("POST", "/baritone/stop")


@mcp.tool()
@_hud_line('wait for Baritone (up to {timeout_s:.0f} s)')
async def wait_idle(timeout_s: float = 120.0) -> dict[str, Any]:
    """Block until Baritone has nothing left to do, or until `timeout_s` passes (max 600).

    Returns the final status plus every Baritone message printed while waiting, and where you went.
    `idle: false` means Baritone is still busy: either the timeout hit, or it has been standing still for
    30 s (`stuck: true`) — then it is probably not going to finish; stop it and try something else.
    It also returns at once when `alerts` appear (drowning, lava, fire, low health, death): react to them first.
    """
    timeout_s = max(1.0, min(timeout_s, 600.0))
    started = time.monotonic()
    start_state = await _call("GET", "/state")
    first = await _call("GET", "/baritone/status")
    if "error" in first:
        return first
    since = first.get("lastSeq", 0)
    messages: list[dict[str, Any]] = []
    # A fresh command may not have claimed control yet; give it a moment before trusting "idle".
    await asyncio.sleep(1.0)
    status = first
    while time.monotonic() - started < timeout_s:
        status = await _call("GET", "/baritone/status", params={"since": since})
        if "error" in status:
            return status
        messages.extend(status.get("messages", []))
        since = status.get("lastSeq", since)
        if status.get("idle") or _status().get("wrap_up"):
            break
        if _danger(status):
            # Drowning, lava, fire, low health or death: what a player would notice at once. Stop waiting.
            status["interrupted"] = "alerts"
            break
        if status.get("secondsWithoutMoving", 0) >= STUCK_S:
            status["stuck"] = True
            if hint := await _no_pickaxe():
                status["hint"] = hint
            break
        await asyncio.sleep(0.5)
    status["messages"] = messages
    status["waited_s"] = round(time.monotonic() - started, 1)
    end_state = await _call("GET", "/state")
    a, b = start_state.get("pos"), end_state.get("pos")
    if a and b:
        status["moved"] = {"from": [round(a["x"]), round(a["y"]), round(a["z"])],
                           "to": [round(b["x"]), round(b["y"]), round(b["z"])],
                           "distance": round(((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 + (a["z"] - b["z"]) ** 2) ** 0.5)}
    return status


@mcp.tool()
async def open_inventory() -> dict[str, Any]:
    """Open your inventory screen (with the 2x2 crafting grid). Returns the same as `screen`."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/screen/open_inventory")


@mcp.tool()
async def screen() -> dict[str, Any]:
    """Describe the open screen: `slots` lists the screen's own slots (crafting grid, furnace, machine, chest ...) as
    "<menu slot>: <item or empty>", `yours` your own non-empty inventory slots as "<menu slot> (inv <n>): <item>",
    plus the carried stack, and for machine screens their tanks and controls. The menu slot numbers are what
    click_slot takes; they differ between screens.
    """
    if (refused := _gate()) is not None:
        return refused
    return await _call("GET", "/screen")


@mcp.tool()
async def click_slot(slot: int, button: int = 0, mode: str = "pickup") -> dict[str, Any]:
    """Click a slot of the open screen, exactly like a mouse click.

    mode "pickup": button 0 = left click (pick up / put down the whole stack), 1 = right click (half / one item).
    Left-clicking a slot while carrying a different item swaps the two stacks, as in any Minecraft screen.
    mode "quick_move": shift-click, moves the stack between the container and your inventory.
    mode "swap": swap the slot with hotbar slot `button` (0-8).
    mode "throw": drop from the slot (button 1 = whole stack).  Use slot -999 with "pickup" to drop the carried stack.
    mode "pickup_all": double-click, gathers all items of the carried kind onto the cursor.
    To drag a carried stack across several slots, use `spread`.
    """
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/screen/click", json={"slot": slot, "button": button, "mode": mode})


@mcp.tool()
async def spread(slots: list[int], one_each: bool = False) -> dict[str, Any]:
    """Drag the carried stack across `slots` of the open screen, as a player drags with a mouse button held: split
    evenly between them (left button), or one item into each (one_each, right button). The rest stays carried."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/screen/spread", json={"slots": slots, "oneEach": one_each})


@mcp.tool()
async def click_tank(tank: int, button: int = 0) -> dict[str, Any]:
    """Click a fluid tank in the open machine screen (tanks are listed by `screen`), with whatever is on the cursor.

    Pick up a water bucket with click_slot first, then click the machine's water tank to pour it in;
    an empty bucket or cell on the cursor takes fluid out.
    """
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/screen/click_tank", json={"tank": tank, "button": button})


@mcp.tool()
async def click_button(button: int, value: str = "") -> dict[str, Any]:
    """Press a control in the open machine or cover screen, as a player clicks it (`screen` lists them under
    `buttons`, with where they are): text buttons such as a maintenance hatch's fix, buttons, switches, selectors.
    A selector steps to its next choice per click; give `value` (one of its choices) to click it round to that one."""
    if (refused := _gate()) is not None:
        return refused
    body: dict[str, Any] = {"button": button}
    if value:
        body["value"] = value
    return await _call("POST", "/screen/click_button", json=body)


@mcp.tool()
async def type_text(button: int, text: str) -> dict[str, Any]:
    """Type into a number or text field of the open screen (a `screen` button of kind "number field" or
    "text field"): it is clicked, cleared, filled with `text` and confirmed with Enter, as a player types."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/screen/type", json={"button": button, "text": text})


@mcp.tool()
async def craft(item: str, times: int = 1, recipe: str = "") -> dict[str, Any]:
    """Craft an item in the open inventory (2x2) or crafting table (3x3), like the recipe viewer's "+" button.

    Moves the ingredients from your inventory into the grid and takes the result, `times` times (max 64).
    `item` is a registry id such as "minecraft:crafting_table". Reports what is missing if it cannot.
    Without `recipe` it uses the first crafting recipe for the item you can make; give a recipe id (as `recipes`
    lists them) to use that one.
    """
    if (refused := _gate()) is not None:
        return refused
    body: dict[str, Any] = {"item": item, "times": times}
    if recipe:
        body["recipe"] = recipe
    return await _call("POST", "/craft", json=body)


@mcp.tool()
async def close_screen(force: bool = False) -> dict[str, Any]:
    """Close the open screen (inventory, crafting table, machine ...).
    Items left in a crafting grid or carried go back to your inventory; if there is no room they would drop
    on the ground, so this refuses and names them unless force=true.
    """
    return await _call("POST", "/screen/close", json={"force": force})


@mcp.tool()
async def select_hotbar(slot: int) -> dict[str, Any]:
    """Hold the item in hotbar slot 0-8 (inventory slots 0-8)."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/hotbar", json={"slot": slot})


@mcp.tool()
async def use_block(x: int, y: int, z: int, face: str, sneak: bool = False) -> dict[str, Any]:
    """Right-click a face of the block at x y z with the held item.

    Opens crafting tables, furnaces and machines; with a block in hand, places it against that face.
    face: up, down, north, south, east, west. The face must be within reach (~4.5 blocks) and visible.
    sneak=True right-clicks while sneaking: places the held block onto a machine or table instead of opening it.
    When a screen opens, the reply includes its contents (as `screen` shows them).
    """
    if (refused := _gate()) is not None:
        return refused
    return await _with_screen(await _call("POST", "/use", json={"x": x, "y": y, "z": z, "face": face,
                                                                "sneak": sneak}))


async def _with_screen(res: dict[str, Any]) -> dict[str, Any]:
    """A click that opened a screen: its contents come with the reply, as a player sees them the moment it opens."""
    if res.get("screen") and "error" not in res:
        # The server fills the screen's slots a moment after opening it.
        await asyncio.sleep(0.4)
        contents = await _call("GET", "/screen", params={"quiet": 1})
        if contents.get("ok", True) and "error" not in contents:
            res["screenContents"] = contents
    return res


@mcp.tool()
async def use_item(x: float | None = None, y: float | None = None, z: float | None = None) -> dict[str, Any]:
    """Right-click with the held item, like pressing the use button in the air.

    Optionally aim at the point x y z first (within reach). This is how you fill an empty bucket from a
    water or lava source (aim at the fluid), pour a bucket out, or use items that do not target a block face.
    """
    if (refused := _gate()) is not None:
        return refused
    body = {k: v for k, v in (("x", x), ("y", y), ("z", z)) if v is not None}
    return await _call("POST", "/use_item", json=body)


@mcp.tool()
async def move(keys: str, seconds: float = 1.0, risky: bool = False) -> dict[str, Any]:
    """Hold movement keys for a while (max 4 s), like a player: e.g. "jump" to swim up or jump out of a hole,
    "forward jump" to climb a step, "back". Keys: forward, back, left, right, jump, sneak, sprint (space or comma separated).
    For when Baritone cannot move you — above all to get your head out of water. Reports your new height and air.
    Without sneak it stops before lava or fire next to the way and before a drop of 4+ blocks (water below is fine);
    risky=True when you mean to go there. With sneak you keep sneaking until you stand still, so you do not slide off
    an edge; `atEdge` says when part of you is over a drop. To let time pass, use `wait` instead.
    """
    if (refused := _gate(escape=True)) is not None:
        return refused
    # Long holds block the game's API for everyone (the orchestrator restarted a busy game as unreachable).
    seconds = max(0.05, min(float(seconds), 4.0))
    body: dict[str, Any] = {"keys": keys, "seconds": seconds}
    if risky:
        body["risky"] = True
    return await _call("POST", "/move", json=body, timeout=20.0)


@mcp.tool()
async def look(x: float | None = None, y: float | None = None, z: float | None = None,
               direction: str = "") -> dict[str, Any]:
    """Turn your head: at the point x y z, or to a direction (north, south, east, west, up, down, ahead).
    `move` then walks the way you face."""
    if (refused := _gate(escape=True)) is not None:
        return refused
    body: dict[str, Any] = {"direction": direction} if direction else {"x": x, "y": y, "z": z}
    return await _call("POST", "/look", json=body)


@mcp.tool()
async def walk_to(x: float, z: float, y: float | None = None, within: float = 0.5,
                  risky: bool = False) -> dict[str, Any]:
    """Walk straight to x z (up to 16 blocks), like holding forward: turns there, jumps up single steps, no
    pathfinding. It stops and says why before a drop deeper than 3 blocks (water below is fine), before lava or fire
    next to the way, or when blocked; risky=True when you mean to go there anyway.
    For longer or winding ways use Baritone goto."""
    if (refused := _gate(escape=True)) is not None:
        return refused
    body: dict[str, Any] = {"x": x, "z": z, "within": within}
    if y is not None:
        body["y"] = y
    if risky:
        body["risky"] = True
    return await _call("POST", "/walk", json=body, timeout=30.0)


async def _picked_up(item: dict[str, Any]) -> bool:
    """The player is where a dropped item lay, and it is not on the ground any more."""
    await asyncio.sleep(0.3)  # an item is picked up a moment after the player touches it
    pos = (await _call("GET", "/state", params={"quiet": 1})).get("pos") or {}
    if not pos or math.dist([pos[c] for c in "xyz"], [item[c] for c in "xyz"]) > 2.5:
        return False
    near = await _call("GET", "/items_nearby", params={"radius": 4, "quiet": 1})
    return not any(i["item"] == item["item"] and all(abs(i[c] - item[c]) <= 0.5 for c in "xyz")
                   for i in near.get("items", []))


@mcp.tool()
@_hud_line("pick up the drops within {radius} blocks")
async def pickup(radius: int = 8) -> dict[str, Any]:
    """Walk over the dropped items lying within `radius` blocks (up to 16), nearest first, to pick them up: in a straight
    line where it can (like walk_to), otherwise with Baritone (up to 5 such items, 20 s each). Items it cannot reach
    are listed as left."""
    if (refused := _gate()) is not None:
        return refused
    listing = await _call("GET", "/items_nearby", params={"radius": radius})
    if not listing.get("ok"):
        return listing
    before = await _call("GET", "/state")
    known = {_kind(a) for a in before.get("alerts") or []}

    def in_danger(res: dict[str, Any]) -> bool:
        """A danger that was not there when the Player asked for the pickup."""
        return _danger(res | {"alerts": [a for a in res.get("alerts") or [] if _kind(a) not in known]})

    danger = False
    unreached: list[dict[str, Any]] = []
    left: list[str] = []
    for item in listing.get("items", [])[:24]:
        if danger:
            left.append(f"{item['count']}x {item['item']}: stopped because of a danger")
            continue
        # quiet: the whole pickup is one line on screen, not a walk line per item.
        walk = await _call("POST", "/walk", json={"x": item["x"], "y": item["y"], "z": item["z"], "within": 0.6,
                                                   "quiet": True}, timeout=30.0)
        danger = in_danger(walk)
        if not walk.get("ok"):
            unreached.append(item | {"why": walk.get("result") or walk.get("error")})
        elif not await _picked_up(item):
            left.append(f"{item['count']}x {item['item']}: you stand at it, but it was not picked up (no free slot?)")
    # What a straight walk could not reach (around a corner, up a step): let Baritone find a way, as a player would.
    for n, item in enumerate(unreached):
        where = f"{item['x']} {item['y']} {item['z']}"
        if danger:
            left.append(f"{item['count']}x {item['item']} at {where}: stopped because of a danger")
            continue
        if n >= 5:
            left.append(f"{item['count']}x {item['item']} at {where}: {item['why']}")
            continue
        await _call("POST", "/baritone", json={"command": f"goto {int(item['x'] // 1)} {int(item['y'] // 1)} "
                                                          f"{int(item['z'] // 1)}", "quiet": True})
        started = time.monotonic()
        await asyncio.sleep(1.0)
        reached = False
        while time.monotonic() - started < 20:
            bar = await _call("GET", "/baritone/status", params={"quiet": 1})
            danger = in_danger(bar)
            if bar.get("idle"):
                reached = True
                break
            if danger or bar.get("secondsWithoutMoving", 0) >= 10:
                break
            await asyncio.sleep(0.5)
        if not reached:
            await _call("POST", "/baritone/stop", json={"quiet": True})
        # Baritone is idle as well when it found no way.
        if not reached or not await _picked_up(item):
            left.append(f"{item['count']}x {item['item']} at {where}: no way there, or no free slot")
    after = await _call("GET", "/state")

    def counts(state: dict[str, Any]) -> dict[str, int]:
        c: dict[str, int] = {}
        for _slot, item, count in _inventory(state):
            c[item] = c.get(item, 0) + count
        return c
    b, a = counts(before), counts(after)
    got = {k: a[k] - b.get(k, 0) for k in a if a[k] > b.get(k, 0)}
    result: dict[str, Any] = {"ok": True, "picked": got, "itemsSeen": len(listing.get("items", []))}
    if left:
        result["left"] = left
    if after.get("alerts"):
        result["alerts"] = after["alerts"]
    return result


@mcp.tool()
async def place_block(x: int, y: int, z: int, sneak: bool = False) -> dict[str, Any]:
    """Put the held block into the cell x y z: it picks a visible face of a solid neighbour in reach (as use_block
    on that face). A neighbour that reacts to a right-click (chest, furnace, machine, door...) is only used with
    sneak=True; without it the call stops and says so. If a window opens anyway, it is closed and nothing is placed."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/place_block", json={"x": x, "y": y, "z": z, "sneak": sneak})


@mcp.tool()
@_hud_line("alerts acknowledged")
async def alerts_ack() -> dict[str, Any]:
    """Accept the current dangers (after a DANGER or INTERRUPTED reply) and go on: they stop interrupting you until they
    go away and come back. Free."""
    global _cut
    now = time.monotonic()
    done = dict(_armed)
    for k in done:
        _acked[k] = now
    _armed.clear()
    _cut = None  # the Player has looked and decided: the rest of this turn goes on
    return {"ok": True, "acknowledged": list(done.values()) or "nothing was pending"}


@mcp.tool()
@_hud_line("mute {kind} for {minutes} min")
async def alerts_mute(kind: str, minutes: float = 5) -> dict[str, Any]:
    """Knowingly take a risk: one kind of danger alert (e.g. "LAVA NEARBY" while scooping lava) no longer interrupts you
    for up to 10 minutes. It still shows in replies. The risk is yours. Free."""
    k = next((d for d in DANGER_KINDS if d == kind.strip().upper()), None)
    if k is None:
        return {"ok": False, "error": f"kind must be one of {', '.join(DANGER_KINDS)}"}
    minutes = max(0.5, min(float(minutes), MUTE_MAX_MIN))
    _muted[k] = time.monotonic() + minutes * 60
    _armed.pop(k, None)
    return {"ok": True, "muted": k, "minutes": minutes, "note": "it still shows in replies; the risk is yours"}


def _inventory(state: dict[str, Any]) -> list[tuple[int, str, int]]:
    """(slot, item id, count) from a state reply's inventory lines ("7: minecraft:stick x6")."""
    out = []
    for line in state.get("inventory", []) or []:
        m = re.match(r"(\d+): (\S+)(?: x(\d+))?", line)
        if m:
            out.append((int(m.group(1)), m.group(2), int(m.group(3) or 1)))
    return out


def _has_pickaxe(ids: list[str]) -> bool:
    return any("pickaxe" in i or "mining_hammer" in i or "drill" in i for i in ids)


def _has_axe(ids: list[str]) -> bool:
    return any("_axe" in i or i.endswith(":axe") or "chainsaw" in i for i in ids)


_WOOD = re.compile(r"log|wood|stem|hyphae")
_STONE = re.compile(r"ore|stone|cobble|deepslate|netherrack|granite|diorite|andesite|basalt|tuff|calcite|obsidian")


async def _no_pickaxe() -> str | None:
    """A stuck Baritone often just has nothing to dig with; it does not say so itself."""
    state = await _call("GET", "/state", params={"quiet": 1})
    ids = [item for _slot, item, _count in _inventory(state)]
    if ids and not _has_pickaxe(ids):
        return "you have no pickaxe: Baritone cannot dig through stone"
    return None


async def _mine_hint(command: str) -> str | None:
    """`mine` with nothing to cut or dig its targets with: Baritone goes on by hand and says nothing, as a player
    would notice at once (it chopped trees by hand for minutes in short-24h-1-7)."""
    words = command.strip().lstrip("#").lower().split()
    targets = [w for w in words[1:] if not w.isdigit()]
    if not words or words[0] != "mine" or not targets:
        return None
    state = await _call("GET", "/state", params={"quiet": 1})
    if "inventory" not in state:
        return None
    ids = [item for _slot, item, _count in _inventory(state)]
    hints = []
    if any(_WOOD.search(t) for t in targets) and not _has_axe(ids):
        hints.append("no axe in your inventory: Baritone chops by hand, which is slow")
    if any(_STONE.search(t) for t in targets) and not _has_pickaxe(ids):
        hints.append("you have no pickaxe: stone and ores dug by hand drop nothing and take long")
    return "; ".join(hints) or None


@mcp.tool()
@_hud_line('wait {seconds:.0f} s')
async def wait(seconds: float = 30.0) -> dict[str, Any]:
    """Let time pass without doing anything (max 300 s): furnaces smelt, machines run, the boiler heats up.
    Returns early if an alert appears (drowning, lava, fire, low health, death), or if Baritone is busy but has not
    moved for 30 s (stuck, e.g. jumping in place under leaves it cannot reach). Counts as one action.
    """
    if (refused := _gate()) is not None:
        return refused
    seconds = max(1.0, min(float(seconds), 300.0))
    started = time.monotonic()
    state: dict[str, Any] = {}
    stuck = None
    while time.monotonic() - started < seconds:
        await asyncio.sleep(min(5.0, seconds - (time.monotonic() - started)))
        state = await _call("GET", "/state")
        if _danger(state) or _status().get("wrap_up"):
            break
        # A plain wait used to hide a Baritone bouncing in place for minutes (short-24h-1-4).
        bar = await _call("GET", "/baritone/status")
        if bar.get("ok") and not bar.get("idle") and bar.get("secondsWithoutMoving", 0) >= STUCK_S:
            stuck = (f"BARITONE STUCK: busy ({', '.join(bar.get('processes') or []) or 'pathing'}) but it has not "
                     f"moved for {bar['secondsWithoutMoving']} s; baritone_stop and try another way")
            if hint := await _no_pickaxe():
                stuck += "; " + hint
            break
    if "error" in state:
        return state
    alerts = state.get("alerts")
    if stuck:
        alerts = (alerts or []) + [stuck]
    return {"ok": True, "waited_s": round(time.monotonic() - started, 1), "time": state.get("time"), "alerts": alerts}


@mcp.tool()
async def respawn() -> dict[str, Any]:
    """Press "Respawn" on the death screen. The reply says whether you kept your items (keepInventory) or they stay
    where you died for 5 minutes."""
    return await _call("POST", "/respawn")


@mcp.tool()
async def trash_item(slot: int, count: int | None = None) -> dict[str, Any]:
    """Delete items from an inventory slot for good, like the recipe viewer's trash slot. `slot` as numbered by
    `state`; `count` items, or the whole stack when omitted."""
    if (refused := _gate()) is not None:
        return refused
    body: dict[str, Any] = {"slot": slot}
    if count is not None:
        body["count"] = count
    return await _call("POST", "/trash", json=body)


async def set_mark(name: str, remove: bool = False) -> dict[str, Any]:
    """Name the place where you stand, like a map waypoint (e.g. "home", "clay pit"); `teleport` to that name brings you
    back. Setting a name that exists moves that mark to where you stand. `remove=True` deletes the mark. Up to 50
    marks."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/mark", json={"name": name, "remove": remove})


async def set_home() -> dict[str, Any]:
    """Same as set_mark("home")."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/home")


async def marks() -> dict[str, Any]:
    """Your named marks and your last death point."""
    return await _call("GET", "/marks")


async def teleport(to: str, x: int | None = None, y: int | None = None, z: int | None = None) -> dict[str, Any]:
    """Teleport, as this pack allows (/home, /back, map waypoints), but only to your own marks:
      <mark name>            a place you named with set_mark (e.g. "home")
      "death"                where you last died
      "spawn"                the world spawn (on the surface)
      "visited", x y z       a place you have stood on before (within a few blocks)
      "vein", x z            a vein centre from `ore_map`; you land on the surface above it
    Anywhere else is refused: new places are reached on foot. A spot with no floor or no room left is refused too.
    Baritone is stopped by the jump. A landing with lava, fire or a damaging block at or right under it, or a drop of
    10+ blocks, is refused: then pick another mark or move the mark (set_mark the same name somewhere safe)."""
    if (refused := _gate(escape=True)) is not None:
        return refused
    body: dict[str, Any] = {"to": to}
    for k, v in (("x", x), ("y", y), ("z", z)):
        if v is not None:
            body[k] = v
    return await _call("POST", "/teleport", json=body)


if RULES == "pack":
    mcp.tool()(set_mark)
    mcp.tool()(set_home)
    mcp.tool()(marks)
    mcp.tool()(teleport)


@mcp.tool()
async def chunk_load(action: str = "list", radius: int = 0) -> dict[str, Any]:
    """Keep chunks loaded while you are away, as this pack's chunk map lets a player (FTB Chunks): machines, furnaces
    and boilers in them keep running. action: "load" or "unload" the chunk you stand in plus `radius` (0-2) chunks
    around it, or "list" them. The world allows a limited number (see `limit`)."""
    if action != "list" and (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/chunks", json={"action": action, "radius": radius})


@mcp.tool()
async def transfer(item: str, direction: str = "in", include_hotbar: bool = False) -> dict[str, Any]:
    """With a chest or machine open: move every stack of `item` from your inventory into it ("in") or out of it
    ("out"), like this pack's bulk shift-click; item="all" moves everything. Your hotbar stays unless include_hotbar."""
    if not item:
        return {"ok": False, "error": 'name the item, or item="all" to move everything'}
    if (refused := _gate()) is not None:
        return refused
    if item == "all":
        item = ""
    return await _call("POST", "/screen/transfer",
                       json={"item": item, "direction": direction, "includeHotbar": include_hotbar})


_MAP_CALLS = 0
MAP_CALLS_PER_EPISODE = 10


@mcp.tool()
async def surface_map(radius: int = 128) -> dict[str, Any]:
    """Your world map, surface view, north up: the land you have been close enough to see within `radius` blocks
    (32-256), one character per cell, with your marks and ore veins. At most 10 looks per episode."""
    global _MAP_CALLS
    if _MAP_CALLS >= MAP_CALLS_PER_EPISODE:
        return {"ok": False, "error": f"the map was already opened {MAP_CALLS_PER_EPISODE} times this episode"}
    _MAP_CALLS += 1
    result = await _call("GET", "/map", params={"radius": radius})
    result["mapLooksLeft"] = MAP_CALLS_PER_EPISODE - _MAP_CALLS
    return result


@mcp.tool()
async def place_nearby() -> dict[str, Any]:
    """Put the held block down on the nearest free spot within reach (never inside you). Returns where it went.

    Select the block first with `select_hotbar`. Handy for crafting tables, furnaces and machines.
    """
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/place_nearby")


@mcp.tool()
async def break_block(x: int, y: int, z: int, force: bool = False, risky: bool = False) -> dict[str, Any]:
    """Break the block at x y z with the held item, like holding the attack button (up to 30 s).

    The block must be within reach and visible. Drops land on the ground; walk over them (e.g. Baritone goto) to pick them up.
    Refuses if the held item cannot harvest the block (it would be destroyed without a drop, e.g. a machine
    that needs a wrench); `state.lookingAt.harvest` and `machine` tell you which tool it needs. force=True breaks anyway.
    Refuses a block right next to lava that a LAVA NEARBY alert named in this episode (the lava flows into the
    opening); risky=True breaks it anyway.
    """
    global _cut
    lava = [] if PLANNING else _lava_next_to(x, y, z)
    where = "; ".join(f"{a} {b} {c}" for a, b, c in lava)
    if lava and not risky:
        if (pending := _interrupted(False)) is not None:
            return pending
        error = f"lava was reported at {where} next to this block; pass risky=True to break it anyway"
        if _cut is None:
            _cut = (_turn(), f"break_block refused: {error}")  # the rest of this turn assumed the block was gone
        return {"ok": False, "error": error}
    if (refused := _gate()) is not None:
        return refused
    res = await _call("POST", "/break", json={"x": x, "y": y, "z": z, "force": force}, timeout=40.0)
    if lava and res.get("ok"):
        res["warning"] = f"lava was reported at {where}, right next to this block"
    return res


@mcp.tool()
async def observe(x: int, y: int, z: int, seconds: float = 10) -> dict[str, Any]:
    """Watch a GregTech machine, cable or pipe for `seconds` (1-30), as a player keeps looking at it and sees the
    numbers move: stored EU and the EU received and used each second, tank levels, recipe progress and how often it
    works, boiler temperature; a cable's current and heat; a pipe's contents. Each reading comes as first, last, min,
    max, average and change per second (e.g. whether a battery or a tank fills or drains). One action; the game time
    passes while you watch."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/observe", json={"x": x, "y": y, "z": z, "seconds": seconds}, timeout=45.0)


@mcp.tool()
async def use_tool(x: int, y: int, z: int, side: str, tool: str = "", sneak: bool = False) -> dict[str, Any]:
    """Right-click a GregTech machine, pipe or cable with a tool, acting on one of its SIDES (north, south, east, west,
    up, down), as a player does by clicking the matching part of a face: it takes the tool from your inventory,
    turns to a visible face and clicks the spot for that side. The reply shows the block's sides afterwards (`now`),
    and those of the GregTech block on the other side of that face (`neighbourNow`).
    - wire_cutter on a cable: connect / disconnect that side.
    - wrench on a pipe: connect / disconnect that side (a pipe of the same kind next to it follows); with sneak:
      make that side one-way (nothing enters there, output still leaves), or undo it - the connection is unchanged.
    - wrench on a machine: set the output side for items and/or fluids (see `wrench_mode`); with sneak: set the front.
    - screwdriver on a machine's output side: auto-output on/off; with sneak: allow/deny input from the output side.
    - screwdriver on a side with a cover: opens the cover's screen; the reply includes its contents (as `screen`
      shows them), then use click_button, type_text, click_slot and close_screen.
    - crowbar: remove the cover on that side. soft_mallet: pause / resume the machine.
    - tool="" uses what you hold: e.g. a cover item places that cover on that side.
    A placed cable or pipe connects only to the block it was placed against; a machine placed next to a cable is not
    connected until you open that cable side."""
    if (refused := _gate()) is not None:
        return refused
    body: dict[str, Any] = {"x": x, "y": y, "z": z, "side": side, "sneak": sneak}
    if tool:
        body["tool"] = tool
    return await _with_screen(await _call("POST", "/tool", json=body))


@mcp.tool()
async def wrench_mode() -> dict[str, Any]:
    """Switch your wrench's mode (sneak + right-click in the air with it): what `use_tool` with the wrench sets on a
    machine side - item output, fluid output, or both. Each call steps to the next mode; the reply names it."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/tool/wrench_mode", json={})


@mcp.tool()
async def set_circuit(x: int, y: int, z: int, circuit: int) -> dict[str, Any]:
    """Set a GregTech machine's programmed circuit: the ghost circuit slot in its GUI, which a player clicks to pick the
    number (no item is used). Recipes that list "programmed circuit N" run only with it set to N; 0 clears it.
    The machine must be within reach and in sight; `machine` shows the current setting."""
    if (refused := _gate()) is not None:
        return refused
    return await _call("POST", "/machine/circuit", json={"x": x, "y": y, "z": z, "circuit": circuit})


@mcp.tool()
async def machine(x: int, y: int, z: int) -> dict[str, Any]:
    """Look at a GregTech machine (within reach and in sight, no screen open), like hovering over it and opening its
    screen; you turn to face it.

    Status and recipe progress, the machine's item slots (in the order they appear in its screen) and
    fluid tanks with fill levels, energy, boiler temperature and water, steam output and vent sides.
    `energy.stored` is the machine's own buffer: it stays full when the power is cut, so it does not tell whether
    power arrives; `power` and `energy.receivedLastSecond` do. `sides`: the front, output sides, which faces take or
    give energy (`energyInSides`, `energyOutSides`) and covers.
    """
    if (refused := _gate()) is not None:
        return refused
    return await _call("GET", "/machine", params={"x": x, "y": y, "z": z})


# ---------------------------------------------------------------- sight, recipe viewer, quest book

@mcp.tool()
async def scan(radius: int = 12, filter: str = "") -> dict[str, Any]:
    """Look around: block types you can currently see within `radius` (max 24), with counts and nearest coordinates.

    Only blocks with an open, lit face in your line of sight count (in darkness you see ~3 blocks).
    Water and lava are listed as (source) or (flowing), and only where you can see their surface: lava behind a wall
    does not show here.
    `filter` keeps only block ids containing that text, e.g. "ore", "log", "gtceu:".
    """
    if (refused := _gate()) is not None:
        return refused
    params: dict[str, Any] = {"radius": radius}
    if filter:
        params["filter"] = filter
    return await _call("GET", "/scan", params=params)


@mcp.tool()
async def search_items(query: str, limit: int = 25) -> dict[str, Any]:
    """The recipe viewer's search bar: find item ids by (part of) their id or English name."""
    return await _call("GET", "/search", params={"q": query, "limit": limit})


@mcp.tool()
async def recipes(item: str, type: str = "", offset: int = 0, limit: int = 6) -> dict[str, Any]:
    """The recipe viewer: every way to make `item` (crafting, furnace, GregTech machines with EU/t and time).

    Handcrafting is listed first. `types` counts the recipes per category (the viewer's tabs); pass `type`
    (part of a category name, e.g. "blast_furnace") to see only that tab. Page with `offset` when `more` is present.
    """
    params: dict[str, Any] = {"item": item, "offset": offset, "limit": limit}
    if type:
        params["type"] = type
    return await _call("GET", "/recipes", params=params)


@mcp.tool()
async def uses(item: str, type: str = "", offset: int = 0, limit: int = 6) -> dict[str, Any]:
    """The recipe viewer: every recipe that consumes `item`. `types` and `type` work as in `recipes`.
    Page with `offset` when `more` is present."""
    params: dict[str, Any] = {"item": item, "offset": offset, "limit": limit}
    if type:
        params["type"] = type
    return await _call("GET", "/uses", params=params)


@mcp.tool()
async def item_info(item: str) -> dict[str, Any]:
    """What you see hovering an item: its tooltip (for tools: mining level, speed, durability and what the tool does).
    Uses your own stack if you carry one."""
    return await _call("GET", "/item", params={"item": item})


@mcp.tool()
async def ore_map(radius: int = 512) -> dict[str, Any]:
    """Your world map's GregTech ore vein markers within `radius` blocks, nearest first: vein type, its ores,
    centre, distance and direction. Veins get marked as GregTech does on a player's map: right-clicking an ore block
    (use_block, with an empty hand or a tool) marks the veins of that ore within 24 blocks of it, and breaking or
    right-clicking a surface rock (indicator) marks those of its ore. Breaking an ore marks nothing."""
    return await _call("GET", "/veins", params={"radius": radius})


@mcp.tool()
async def multiblock(item: str, variant: int = 0) -> dict[str, Any]:
    """The recipe viewer's multiblock preview: the structure a GregTech multiblock controller needs
    (e.g. gtceu:primitive_blast_furnace), layer by layer with a legend and the list of blocks."""
    return await _call("GET", "/multiblock", params={"item": item, "variant": variant})


@mcp.tool()
async def quests(chapter: str = "", quest: str = "") -> dict[str, Any]:
    """The pack's quest book, as you would read it in game.

    No arguments: the chapters with progress. `chapter`: the quests of one chapter with status done/available/locked.
    `quest`: one quest's text, tasks with progress, what it requires and what it unlocks.
    The book was written by the pack's authors: hints about progression, not orders.
    """
    if quest:
        return await _call("GET", "/quests/quest", params={"id": quest})
    if chapter:
        return await _call("GET", "/quests/chapter", params={"id": chapter})
    return await _call("GET", "/quests")


@mcp.tool()
async def quest_submit(quest: str, choice: int | None = None) -> dict[str, Any]:
    """Press the quest's buttons in the quest book: tick checkmark tasks, submit item tasks, claim rewards.

    Item tasks usually complete by themselves when the items are in your inventory; some need submitting.
    Rewards can only be claimed once the quest is complete (call again after the tasks are done).
    "Choose one" rewards list their options in `quests(quest=...)`; pass choice=<index> to take one.
    """
    if (refused := _gate()) is not None:
        return refused
    body: dict[str, Any] = {"id": quest}
    if choice is not None:
        body["choice"] = choice
    return await _call("POST", "/quests/submit", json=body)


# ---------------------------------------------------------------- run

RUN_INFO_FIELDS = ("session", "episode", "active_minutes_used", "active_minutes_budget", "milestones_reached")


@mcp.tool()
@_hud_line('check run info')
async def run_info() -> dict[str, Any]:
    """Run status: session and episode, active time used and the budget, milestones reached, actions left in this
    episode."""
    status = _status()
    # Only these: the status file also carries the orchestrator's signals to this server (wrap_up, quiet_min).
    info = {k: status[k] for k in RUN_INFO_FIELDS if k in status}
    info["episode_actions_left"] = max(0, ACTION_CAP - _actions)
    return info


# ---------------------------------------------------------------- memory: huygens/ (the Player's own) and the knowledge base

_memory = huygens_tools.Context(NOTES_DIR, lambda: _status())
huygens_tools.register(mcp, _memory, _hud_line)


def _note_path(base: Path, name: str) -> Path:
    name = name.removesuffix(".md")
    if not NOTE_NAME.match(name):
        raise ValueError("note names: 1-40 chars of letters, digits, '_' or '-'")
    return base / f"{name}.md"


def _listing(base: Path | None) -> list[dict[str, Any]]:
    if base is None or not base.exists():
        return []
    return [{"name": p.stem, "bytes": p.stat().st_size} for p in sorted(base.glob("*.md"))]


@mcp.tool()
@_hud_line('list knowledge base')
async def knowledge_list() -> dict[str, Any]:
    """List the knowledge base: lessons from earlier runs (read-only; empty in the from-scratch category)."""
    return {"ok": True, "entries": _listing(KNOWLEDGE_DIR)}


@mcp.tool()
@_hud_line('read knowledge base: {name}')
async def knowledge_read(name: str) -> dict[str, Any]:
    """Read one knowledge-base entry by name."""
    if KNOWLEDGE_DIR is None:
        return {"ok": False, "error": "no knowledge base in this run"}
    try:
        path = _note_path(KNOWLEDGE_DIR, name)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not path.exists():
        return {"ok": False, "error": f"no entry '{name}'"}
    return {"ok": True, "name": path.stem, "content": path.read_text(encoding="utf-8")}


if os.environ.get("ARENA_MODE") == "seance":
    # A conversation with a Player after its episode (arena/seance.py): the tools stay listed, since the episode's
    # transcript refers to them, but none of them reaches the game, the memory or the knowledge base.
    from mcp.server.mcpserver.exceptions import ToolError

    async def _seance_call(name, arguments, context=None):
        raise ToolError("the episode is over: this is a conversation, no tool works now; answer in words")

    mcp.call_tool = _seance_call

if __name__ == "__main__":
    mcp.run()
