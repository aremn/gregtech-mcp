"""MCP server for GregTech Arena: the Player's only window into the game.

Thin wrapper over the player endpoints of the `arena` mod plus the Player's own notes.
One process per episode (the Player session spawns it over stdio).

Environment, set by the orchestrator:
    ARENA_PORT            mod API port (default 25590)
    ARENA_NOTES_DIR       run notes directory (read/write)
    ARENA_KNOWLEDGE_DIR   knowledge base snapshot (read-only; unset in the "from scratch" category)
    ARENA_STATUS_FILE     JSON with run status written by the orchestrator
    ARENA_EPISODE_ACTIONS game actions allowed in this episode (default 150)
"""

import asyncio
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer

BASE = f"http://127.0.0.1:{os.environ.get('ARENA_PORT', '25590')}"
NOTES_DIR = Path(os.environ["ARENA_NOTES_DIR"]) if os.environ.get("ARENA_NOTES_DIR") else None
KNOWLEDGE_DIR = Path(os.environ["ARENA_KNOWLEDGE_DIR"]) if os.environ.get("ARENA_KNOWLEDGE_DIR") else None
STATUS_FILE = Path(os.environ["ARENA_STATUS_FILE"]) if os.environ.get("ARENA_STATUS_FILE") else None
ACTION_CAP = int(os.environ.get("ARENA_EPISODE_ACTIONS", "150"))

NOTE_NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
NOTE_MAX_BYTES = 20_000
NOTES_TOTAL_MAX_BYTES = 200_000

mcp = MCPServer(
    name="arena",
    instructions=(
        "You are playing Minecraft (GregTech CEu Modern Community Pack, Forge 1.20.1) through these tools. "
        "Movement, mining and building go through Baritone commands; observe with `state`. "
        "Baritone runs asynchronously: after issuing a command, call `wait_idle` before acting on the result. "
        "Your notes are your only memory between episodes."
    ),
)

# trust_env=False: the game API is on loopback and must never go through a proxy from the environment.
_client = httpx.AsyncClient(base_url=BASE, timeout=15.0, trust_env=False)
_actions = 0


def _status() -> dict[str, Any]:
    if STATUS_FILE and STATUS_FILE.exists():
        try:
            return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {}


def _gate() -> dict[str, Any] | None:
    """Counts a game action; refuses once the episode must end. Notes tools are never gated."""
    global _actions
    if _status().get("wrap_up"):
        return {"ok": False, "error": "episode is ending: update your notes with notes_write, then stop "
                                      "(reply without calling tools)."}
    if _actions >= ACTION_CAP:
        return {"ok": False, "error": f"episode action limit reached ({ACTION_CAP}). Update your notes with "
                                      "notes_write, then stop (reply without calling tools)."}
    _actions += 1
    return None


async def _call(method: str, path: str, **kwargs) -> dict[str, Any]:
    try:
        resp = await _client.request(method, path, **kwargs)
    except httpx.ConnectError:
        return {"ok": False, "error": "the game is not reachable right now; wait_idle a little and retry"}
    except httpx.TimeoutException:
        return {"ok": False, "error": "the game did not answer in time; retry"}
    return resp.json()


# ---------------------------------------------------------------- game

@mcp.tool()
async def state() -> dict[str, Any]:
    """Player position, health/food, time of day, full inventory, open screen and the block or entity under the crosshair.

    Inventory slots: 0-8 hotbar, 9-35 main, 36-39 armor (feet..head), 40 offhand.
    """
    if (refused := _gate()) is not None:
        return refused
    return await _call("GET", "/state")


@mcp.tool()
async def baritone(command: str) -> dict[str, Any]:
    """Run a Baritone command (without the leading '#'). Returns right away; use `wait_idle` to wait for completion.

    Useful commands:
      goto <x> <y> <z> | goto <x> <z> | goto <block_id>   walk to coordinates or the nearest known block
      mine [count] <block_id>...   e.g. `mine 4 oak_log birch_log`; ores are targeted only once seen (no x-ray)
      explore                      walk into unexplored terrain
      farm [radius]                harvest and replant crops
      stop                         cancel everything (same as `baritone_stop`)
      help [command]               Baritone's own help
    Baritone's replies to the command are returned in `messages`.
    """
    if (refused := _gate()) is not None:
        return refused
    result = await _call("POST", "/baritone", json={"command": command})
    if "seqBefore" in result:
        # Baritone prints on the next game tick; collect its replies.
        await asyncio.sleep(0.3)
        later = await _call("GET", "/baritone/status", params={"since": result["seqBefore"]})
        result["messages"] = later.get("messages", result.get("messages", []))
        result.pop("seqBefore", None)
    return result


@mcp.tool()
async def baritone_status(since: int = 0) -> dict[str, Any]:
    """Current Baritone activity: active processes, whether it is pathing, goal, and messages with seq > `since`."""
    return await _call("GET", "/baritone/status", params={"since": since})


@mcp.tool()
async def baritone_stop() -> dict[str, Any]:
    """Cancel whatever Baritone is doing."""
    return await _call("POST", "/baritone/stop")


@mcp.tool()
async def wait_idle(timeout_s: float = 120.0) -> dict[str, Any]:
    """Block until Baritone has nothing left to do, or until `timeout_s` passes (max 600).

    Returns the final status plus every Baritone message printed while waiting.
    `idle: false` means the timeout hit and Baritone is still busy.
    """
    timeout_s = max(1.0, min(timeout_s, 600.0))
    started = time.monotonic()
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
        await asyncio.sleep(0.5)
    status["messages"] = messages
    status["waited_s"] = round(time.monotonic() - started, 1)
    return status


# ---------------------------------------------------------------- run

@mcp.tool()
async def run_info() -> dict[str, Any]:
    """Run status: episode number, active time used and left, milestones reached, actions left in this episode."""
    status = _status()
    status.pop("wrap_up", None)
    status["episode_actions_left"] = max(0, ACTION_CAP - _actions)
    return status


# ---------------------------------------------------------------- memory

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
async def notes_list() -> dict[str, Any]:
    """List your notes. They are the only thing that survives between episodes."""
    return {"ok": True, "notes": _listing(NOTES_DIR),
            "limits": {"note_bytes": NOTE_MAX_BYTES, "total_bytes": NOTES_TOTAL_MAX_BYTES}}


@mcp.tool()
async def notes_read(name: str) -> dict[str, Any]:
    """Read one note by name (without .md)."""
    if NOTES_DIR is None:
        return {"ok": False, "error": "notes are not configured"}
    try:
        path = _note_path(NOTES_DIR, name)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not path.exists():
        return {"ok": False, "error": f"no note '{name}'", "notes": [n["name"] for n in _listing(NOTES_DIR)]}
    return {"ok": True, "name": path.stem, "content": path.read_text(encoding="utf-8")}


@mcp.tool()
async def notes_write(name: str, content: str, mode: str = "replace") -> dict[str, Any]:
    """Write a note. mode: "replace" (default) or "append". An empty content with mode "replace" deletes the note.

    Limits: 20 KB per note, 200 KB in total. Keep notes dense: decisions, coordinates, plans, lessons.
    """
    if NOTES_DIR is None:
        return {"ok": False, "error": "notes are not configured"}
    try:
        path = _note_path(NOTES_DIR, name)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if mode not in ("replace", "append"):
        return {"ok": False, "error": "mode must be 'replace' or 'append'"}
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    new = old + content if mode == "append" else content
    if mode == "replace" and not content:
        path.unlink(missing_ok=True)
        return {"ok": True, "deleted": path.stem}
    size = len(new.encode("utf-8"))
    if size > NOTE_MAX_BYTES:
        return {"ok": False, "error": f"note would be {size} bytes, limit {NOTE_MAX_BYTES}; condense it"}
    others = sum(n["bytes"] for n in _listing(NOTES_DIR) if n["name"] != path.stem)
    if others + size > NOTES_TOTAL_MAX_BYTES:
        return {"ok": False, "error": f"notes would total {others + size} bytes, limit {NOTES_TOTAL_MAX_BYTES}; condense"}
    path.write_text(new, encoding="utf-8")
    return {"ok": True, "name": path.stem, "bytes": size}


@mcp.tool()
async def knowledge_list() -> dict[str, Any]:
    """List the knowledge base: lessons from earlier runs (read-only; empty in the from-scratch category)."""
    return {"ok": True, "entries": _listing(KNOWLEDGE_DIR)}


@mcp.tool()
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


if __name__ == "__main__":
    mcp.run()
