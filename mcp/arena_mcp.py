"""MCP server for GregTech Arena: the agent's only window into the game.

Thin wrapper over the `arena` mod's HTTP API on 127.0.0.1. Run over stdio:

    .venv/Scripts/python arena_mcp.py
"""

import asyncio
import os
import time
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer

BASE = f"http://127.0.0.1:{os.environ.get('ARENA_PORT', '25590')}"

mcp = MCPServer(
    name="gregtech-arena",
    instructions=(
        "You are playing Minecraft (GregTech CEu Modern Community Pack, Forge 1.20.1) through these tools. "
        "Movement, mining and building go through Baritone commands; observe with `state`. "
        "Baritone runs asynchronously: after issuing a command, call `wait_idle` before acting on the result."
    ),
)

_client = httpx.AsyncClient(base_url=BASE, timeout=15.0)


async def _call(method: str, path: str, **kwargs) -> dict[str, Any]:
    try:
        resp = await _client.request(method, path, **kwargs)
    except httpx.ConnectError:
        return {"ok": False, "error": f"game is not running or the arena mod is not loaded ({BASE})"}
    return resp.json()


@mcp.tool()
async def state() -> dict[str, Any]:
    """Player position, health/food, time of day, full inventory, open screen and the block or entity under the crosshair.

    Inventory slots: 0-8 hotbar, 9-35 main, 36-39 armor (feet..head), 40 offhand.
    """
    return await _call("GET", "/state")


@mcp.tool()
async def baritone(command: str) -> dict[str, Any]:
    """Run a Baritone command (without the leading '#'). Returns immediately; use `wait_idle` to wait for completion.

    Useful commands:
      goto <x> <y> <z> | goto <x> <z> | goto <block_id>   walk to coordinates or the nearest known block
      mine <block_id> [count]      mine blocks, e.g. `mine minecraft:oak_log 4`; ores only once seen (no x-ray)
      explore                      walk into unexplored terrain
      farm [radius]                harvest and replant crops
      follow player <name>
      stop                         cancel everything (same as `baritone_stop`)
    Messages Baritone printed while accepting the command are returned in `messages`.
    """
    return await _call("POST", "/baritone", json={"command": command})


@mcp.tool()
async def baritone_status(since: int = 0) -> dict[str, Any]:
    """Current Baritone activity: active processes, whether it is pathing, goal, and chat messages with seq > `since`."""
    return await _call("GET", "/baritone/status", params={"since": since})


@mcp.tool()
async def baritone_stop() -> dict[str, Any]:
    """Cancel whatever Baritone is doing."""
    return await _call("POST", "/baritone/stop")


@mcp.tool()
async def wait_idle(timeout_s: float = 120.0) -> dict[str, Any]:
    """Block until Baritone has nothing left to do, or until `timeout_s` passes.

    Returns the final status plus every Baritone message printed while waiting.
    `idle: false` means the timeout hit and Baritone is still busy.
    """
    started = time.monotonic()
    first = await _call("GET", "/baritone/status")
    if not first.get("ok", True) and "error" in first:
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
        if status.get("idle"):
            break
        await asyncio.sleep(0.5)
    status["messages"] = messages
    status["waited_s"] = round(time.monotonic() - started, 1)
    return status


if __name__ == "__main__":
    mcp.run()
