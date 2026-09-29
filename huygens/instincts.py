"""Instincts: what a player checks first when something does not work, added to a failed call as `hint`.

Like turning a USB stick over: no pointer into memory, no solution, just where to look. Only for failures the
Player hit again and again in earlier runs (short-24h-1..-6: the same errors at the same rate in every session).
The same failure twice in one episode also gets a nudge to change the approach instead of retrying.
"""

from __future__ import annotations

import re
import time
from typing import Any

_OPPOSITE = {"up": "above it", "down": "below it", "north": "on its north side (smaller z)",
             "south": "on its south side (larger z)", "east": "on its east side (larger x)",
             "west": "on its west side (smaller x)"}

# (pattern on the error text, hint). The hint may use {face} and {side}.
RULES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"out of reach or not in sight|out of reach or not visible"),
     "Two things decide whether your hand gets there: distance (about 4.5 blocks from your eyes, not your feet) "
     "and a clear line from your eyes to a face of the block (a pipe, cable, frame or another machine in between "
     "blocks it). `state` shows where you stand; pick a spot right next to it with nothing in between."),
    (re.compile(r"on the far side of the block"),
     "A face can only be clicked from the side it faces: for the {face} face you have to be {side}. Walk around, "
     "or click a face that points at you."),
    (re.compile(r"not visible from here: .* is in the way"),
     "Something stands between your eyes and that face. Step so the line is clear, or use another face of the "
     "same block that you can see."),
    (re.compile(r"out of reach: [\d.,]+ blocks"),
     "Too far for your hand: get within about 4 blocks first."),
    (re.compile(r"spot is filled with blocks"),
     "The world changed around that mark since you set it (you or Baritone built or dug there). A mark is only "
     "as good as the spot: when you stand on a good one, set the mark again."),
    (re.compile(r"no floor under"),
     "The ground under that mark is gone (a hole or a shaft). Landing there would be a fall."),
    (re.compile(r"inventory full"),
     "Your inventory has no free slot. Crafting needs room for the result while the tools you craft with stay. "
     "Store or trash something first."),
    (re.compile(r"no recipe you can afford"),
     "What you carry does not cover a recipe for it. Compare the recipe's inputs with your inventory item by "
     "item: a missing one may sit in a chest or a machine, or be a different form (plate, ingot, dust)."),
    (re.compile(r"no crafting recipe for this item fits here"),
     "This screen cannot make it: some recipes need a crafting table (3x3) or a machine; `recipes` shows which."),
    (re.compile(r"no container screen is open"),
     "No screen is open any more: screens close when you move, get hit, or call a tool that closes them. Open it "
     "again first (use_block on the block, or open_inventory)."),
    (re.compile(r"no solid neighbour"),
     "A block goes against a face of a neighbouring block you can see and reach; that cell has no such neighbour "
     "in sight. Place a support first, or stand where a neighbour's face is visible."),
    (re.compile(r"you are standing in"),
     "You stand in that cell yourself: step aside first."),
    (re.compile(r"there is no block at"),
     "Nothing is there (any more). Check the coordinates: `scan` or `state` shows what is actually around."),
    (re.compile(r"no GregTech machine at"),
     "The block there is not a GregTech machine (maybe a pipe, a casing or a vanilla block). `state` shows what "
     "your crosshair is on."),
    (re.compile(r"unknown item"),
     "No item has that id. Fluids are not items: their item forms (a bucket, a cell) have their own ids. "
     "search_items finds ids by name."),
    (re.compile(r"close the open screen first"),
     "A screen is open and your hands are in it: close_screen first."),
    (re.compile(r"no free spot within reach"),
     "No free cell next to you for it. Move somewhere more open."),
    (re.compile(r"blocked by .*more than a step up"),
     "A straight walk does not climb: go around, jump with `move`, or let Baritone find a way."),
]

_BUCKET = re.compile(r"result=(fail|pass).*held=minecraft:bucket|held=.*_bucket.*result=(fail|pass)")
_BUCKET_HINT = ("An empty bucket picks up only a still source block of a liquid (not flowing liquid) that you can see "
                "and reach. A machine's tank is filled or drained in its screen with click_tank.")

_seen: dict[str, tuple[int, float]] = {}  # normalised failure -> (times, first time)


def _norm(text: str) -> str:
    return re.sub(r"-?\d+(?:[.,]\d+)?", "#", text)[:160]


def hint(path: str, body: dict[str, Any], res: dict[str, Any]) -> str | None:
    if not isinstance(res, dict):
        return None
    error = res.get("error")
    if not error and res.get("ok") is False:
        error = f"result={res.get('result')} held={res.get('held', '')}"
    if not error and str(res.get("result", "")) in ("fail", "pass") and path in ("/use_item", "/use"):
        error = f"result={res.get('result')} held={res.get('held', '')}"
    if not error:
        return None
    error = str(error)
    if error.startswith(("INTERRUPTED", "DANGER", "episode", "planning")):
        return None
    out = None
    if _BUCKET.search(error):
        out = _BUCKET_HINT
    else:
        for pattern, text in RULES:
            if pattern.search(error):
                face = str(body.get("face") or "")
                out = text.format(face=face or "that", side=_OPPOSITE.get(face, "on that side"))
                break
    key = f"{path} {_norm(error)}"
    times, first = _seen.get(key, (0, time.monotonic()))
    _seen[key] = (times + 1, first)
    if times >= 1:
        again = (f"The same failure {times + 1} times in this episode (first {(time.monotonic() - first) / 60:.0f} min "
                 "ago): repeating the call will not change it; change what you do.")
        out = f"{out} {again}" if out else again
    return out
