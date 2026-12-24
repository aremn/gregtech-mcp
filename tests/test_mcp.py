"""The MCP server's own logic, without a game (mcp/arena_mcp.py): the danger gate, the axe and pickaxe hints, the
refusal next to reported lava, wait_idle after a stopped mine, use_tool's screen contents and the `risky` flag.
The game's HTTP API is a fake that answers by path."""

import asyncio
import copy
import importlib
import importlib.util
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

from huygens import instincts

ROOT = Path(__file__).resolve().parents[1]
ENV = ("ARENA_PORT", "ARENA_NOTES_DIR", "ARENA_KNOWLEDGE_DIR", "ARENA_STATUS_FILE", "ARENA_EPISODE_ACTIONS",
       "ARENA_MODE", "ARENA_RULES", "ARENA_TURN_FILE")
LAVA = ("LAVA NEARBY: 1 east (10 64 5), level with your feet; 2 north (9 64 3), level with your feet; "
        "1 south, 1 west (8 63 6), 1 below your feet - do not step there")


def load():
    """A private copy of the server module (other tests import `arena_mcp` with their own environment)."""
    try:
        importlib.import_module("mcp.server.mcpserver")
    except ImportError:
        return None
    old = {k: os.environ.pop(k, None) for k in ENV}
    os.environ["ARENA_PORT"] = "1"  # nothing listens there: no call may reach a real game
    try:
        spec = importlib.util.spec_from_file_location("arena_mcp_under_test", ROOT / "mcp" / "arena_mcp.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


M = load()


class Reply:
    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


class FakeGame:
    """Stands in for the mod's API: routes map (method, path) or path to a reply, or to a function of the body."""

    def __init__(self, routes):
        self.routes = routes
        self.calls: list[tuple[str, str, dict]] = []

    async def request(self, method, path, **kwargs):
        body = kwargs.get("json") or kwargs.get("params") or {}
        self.calls.append((method, path, body))
        await asyncio.sleep(0)  # other calls of the batch get their turn, as with a real request
        route = self.routes.get((method, path), self.routes.get(path, {"ok": True}))
        return Reply(copy.deepcopy(route(body) if callable(route) else route))

    async def post(self, *args, **kwargs):  # the HUD line
        return Reply({"ok": True})

    def paths(self):
        return [p for _m, p, _b in self.calls]


def run(coro):
    return asyncio.run(coro)


@unittest.skipIf(M is None, "the mcp package is not installed in this Python (use mcp/.venv)")
class McpTest(unittest.TestCase):
    def setUp(self):
        M._actions = 0
        M._cut = None
        M._nudge = None
        M._game_lock = asyncio.Lock()  # every run() has a loop of its own
        for d in (M._armed, M._acked, M._muted):
            d.clear()
        M._lava_seen.clear()

    def game(self, routes):
        M._client = FakeGame(routes)
        return M._client


class DangerGate(McpTest):
    def test_state_works_during_a_danger_other_counted_calls_do_not(self):
        game = self.game({"/state": {"ok": True, "alerts": ["LOW HEALTH: 4/20"]}})
        M._armed["LOW HEALTH"] = "LOW HEALTH: 4/20"
        refused = run(M.scan())
        self.assertTrue(refused["error"].startswith("DANGER"))
        self.assertIn("state", refused["error"])
        self.assertIn("baritone", refused["error"])
        res = run(M.state())
        self.assertNotIn("error", res)
        self.assertEqual(game.paths(), ["/state"])
        self.assertEqual(M._actions, 1)  # it still counts

    def test_moving_away_works_during_a_danger(self):
        game = self.game({"/move": {"ok": True, "alerts": ["LOW HEALTH: 4/20"]}})
        M._armed["LOW HEALTH"] = "LOW HEALTH: 4/20"
        self.assertTrue(run(M.move("back", 1)).get("ok"))
        self.assertEqual(game.paths(), ["/move"])


class Batch(McpTest):
    """Calls sent in one turn run at the same time and wait for each other at the game."""

    def send(self, first_answer):
        game = self.game({"/move": first_answer})

        async def batch():
            return await asyncio.gather(M.move("forward", 1), M.scan(), M.move("back", 1))
        _first, second, third = run(batch())
        return game, second, third

    def test_a_lost_connection_stops_the_calls_that_were_waiting(self):
        def fail(_body):
            raise error

        for error in (M.httpx.ReadTimeout("slow"), M.httpx.ReadError("closed")):
            with self.subTest(error=error):
                self.setUp()
                game, second, third = self.send(fail)
                self.assertEqual(game.paths(), ["/move"])
                for refused in (second, third):
                    self.assertTrue(refused["error"].startswith("INTERRUPTED"))

    def test_a_danger_stops_the_calls_that_were_waiting(self):
        game, second, third = self.send({"ok": True, "alerts": ["IN LAVA"]})
        self.assertEqual(game.paths(), ["/move"])
        for refused in (second, third):
            self.assertTrue(refused["error"].startswith("INTERRUPTED"))
        self.assertEqual(M._actions, 1)

    def test_without_one_all_of_them_run(self):
        game, second, third = self.send({"ok": True})
        self.assertEqual(len(game.paths()), 3)
        self.assertEqual((second["ok"], third["ok"], M._actions), (True, True, 3))


class MineHints(McpTest):
    def routes(self, inventory, reply=None):
        return {("POST", "/baritone"): reply or {"ok": True, "accepted": True, "seqBefore": 0},
                ("GET", "/baritone/status"): {"ok": True, "messages": []},
                ("GET", "/state"): {"ok": True, "inventory": inventory}}

    def test_wood_without_an_axe(self):
        self.game(self.routes(["0: minecraft:stone_pickaxe x1", "1: minecraft:dirt x12"]))
        self.assertIn("no axe", run(M.baritone("mine 4 oak_log")).get("hint", ""))

    def test_wood_with_an_axe(self):
        self.game(self.routes(["0: minecraft:stone_axe x1"]))
        self.assertNotIn("hint", run(M.baritone("mine 4 oak_log birch_log")))

    def test_a_gregtech_axe_counts(self):
        self.game(self.routes(["3: gtceu:bronze_axe x1"]))
        self.assertNotIn("hint", run(M.baritone("mine gtceu:rubber_log")))

    def test_ore_without_a_pickaxe(self):
        self.game(self.routes(["0: minecraft:stone_axe x1"]))
        hint = run(M.baritone("mine gtceu:iron_ore")).get("hint", "")
        self.assertIn("no pickaxe", hint)
        self.assertNotIn("no axe", hint)

    def test_not_a_mine_command(self):
        game = self.game(self.routes([]))
        self.assertNotIn("hint", run(M.baritone("goto 1 64 2")))
        self.assertNotIn(("GET", "/state"), [(m, p) for m, p, _b in game.calls])

    def test_a_full_bucket_gets_the_hint_about_tanks(self):
        for held in ("minecraft:bucket", "minecraft:water_bucket"):
            self.assertIn("click_tank", instincts.hint("/use", {}, {"result": "pass", "held": held}))

    def test_a_refused_command_gets_no_hint(self):
        self.game(self.routes([], reply={"ok": True, "accepted": False, "seqBefore": 0}))
        self.assertNotIn("hint", run(M.baritone("mine oak_log")))

    def test_an_earlier_hint_is_kept(self):
        self.game(self.routes([], reply={"ok": True, "accepted": True, "seqBefore": 0, "hint": "earlier"}))
        hint = run(M.baritone("mine oak_log"))["hint"]
        self.assertTrue(hint.startswith("earlier; "), hint)


class ReportedLava(McpTest):
    def see_lava(self):
        self.game({"/state": {"ok": True, "alerts": [LAVA]}, "/break": {"ok": True, "result": "broken"}})
        run(M.state())
        run(M.alerts_ack())

    def test_the_alert_names_three_cells(self):
        self.see_lava()
        self.assertEqual(M._lava_seen, {(10, 64, 5), (9, 64, 3), (8, 63, 6)})

    def test_a_block_next_to_reported_lava_is_refused_and_cuts_the_batch(self):
        self.see_lava()
        res = run(M.break_block(11, 64, 5))
        self.assertIs(res["ok"], False)
        self.assertIn("lava was reported at 10 64 5 next to this block", res["error"])
        self.assertIn("risky=True", res["error"])
        self.assertNotIn("memory", res["error"])
        self.assertNotIn("/break", M._client.paths())
        self.assertTrue(run(M.scan())["error"].startswith("INTERRUPTED"))

    def test_risky_breaks_it_with_a_warning(self):
        self.see_lava()
        res = run(M.break_block(8, 64, 6, risky=True))  # right above 8 63 6
        self.assertTrue(res["ok"])
        self.assertIn("8 63 6", res["warning"])
        self.assertIn("/break", M._client.paths())

    def test_a_block_away_from_it_breaks_without_a_word(self):
        self.see_lava()
        res = run(M.break_block(12, 64, 5))  # two cells from 10 64 5
        self.assertTrue(res["ok"])
        self.assertNotIn("warning", res)


class WaitAfterMine(McpTest):
    def test_a_stopped_mine_ends_the_wait_at_once(self):
        statuses = iter([
            {"ok": True, "idle": False, "lastSeq": 5, "processes": ["Mine minecraft:oak_log"], "pathing": False},
            {"ok": True, "idle": True, "lastSeq": 6, "processes": [], "messages": [
                {"seq": 6, "text": "[Arena] mine stopped: targets in sight but no way to reach them (e.g. logs up in "
                                   "the leaves); get closer another way, or pick other targets."}]},
        ])
        last = {}

        def status(_body):
            last.update(next(statuses, last))
            return last

        self.game({"/state": {"ok": True, "pos": {"x": 0, "y": 64, "z": 0}}, "/baritone/status": status})
        res = run(M.wait_idle(60))
        self.assertTrue(res["idle"])
        self.assertLess(res["waited_s"], 3)
        self.assertTrue(any("no way to reach them" in m["text"] for m in res["messages"]))


class UseTool(McpTest):
    def test_an_opened_screen_comes_with_its_contents(self):
        game = self.game({"/tool": {"ok": True, "screen": "ModularUIGuiContainer", "now": {}},
                          ("GET", "/screen"): {"ok": True, "slots": ["0: (filter) empty"], "buttons": []}})
        res = run(M.use_tool(1, 64, 1, "north", "screwdriver"))
        self.assertEqual(res["screenContents"]["slots"], ["0: (filter) empty"])
        self.assertEqual(game.calls[-1][2], {"quiet": 1})

    def test_no_screen_no_extra_look(self):
        game = self.game({"/tool": {"ok": True, "now": {}, "neighbourNow": {"sides": {}}}})
        res = run(M.use_tool(1, 64, 1, "north", "wire_cutter"))
        self.assertNotIn("screenContents", res)
        self.assertEqual(game.paths(), ["/tool"])


class Pickup(McpTest):
    """One stick 10 blocks away. `takes`: the player picks it up when standing there."""

    def left(self, walk_ok, baritone_goes, takes):
        at, item = {"x": 0.5, "y": 64.0, "z": 0.5}, {"item": "minecraft:stick", "count": 2, "x": 10.5, "y": 64.0, "z": 0.5}

        def go(moves):
            if moves:
                at["x"] = item["x"]
            return {"ok": moves, "error": "blocked"}

        def items(_body):
            return {"ok": True, "items": [] if takes and at["x"] == item["x"] else [item]}

        self.game({"/items_nearby": items, "/walk": lambda _b: go(walk_ok), "/baritone": lambda _b: go(baritone_goes),
                   "/baritone/status": {"ok": True, "idle": True}, "/state": lambda _b: {"ok": True, "pos": at}})
        with mock.patch.object(M.asyncio, "sleep", mock.AsyncMock()):
            return run(M.pickup(16)).get("left")

    def test_picked_up_on_the_way(self):
        self.assertIsNone(self.left(walk_ok=True, baritone_goes=False, takes=True))
        self.assertIsNone(self.left(walk_ok=False, baritone_goes=True, takes=True))

    def test_baritone_that_found_no_way_is_idle_too(self):
        (line,) = self.left(walk_ok=False, baritone_goes=False, takes=True)
        self.assertIn("no way there", line)

    def test_a_new_danger_ends_it(self):
        items = [{"item": "minecraft:stick", "count": 1, "x": x, "y": 64.0, "z": 0.5} for x in (5.5, 9.5, 12.5)]
        near = {"ok": True, "items": items}
        for old, walked in (["LOW HEALTH: 4/20"], 3), ([], 1):
            alerts = {"ok": False, "error": "blocked", "alerts": ["LOW HEALTH: 4/20"]}
            game = self.game({"/items_nearby": near, "/walk": alerts, "/state": {"ok": True, "alerts": old},
                              "/baritone/status": {"ok": True, "idle": True}})
            with mock.patch.object(M.asyncio, "sleep", mock.AsyncMock()):
                left = run(M.pickup(16))["left"]
            self.assertEqual((game.paths().count("/walk"), len(left)), (walked, 3))
            self.setUp()

    def test_a_full_inventory_leaves_the_item(self):
        (line,) = self.left(walk_ok=True, baritone_goes=False, takes=False)
        self.assertIn("no free slot", line)


class Risky(McpTest):
    def body(self, game, path):
        return next(b for _m, p, b in game.calls if p == path)

    def test_move_and_walk_to_pass_risky_only_when_asked(self):
        game = self.game({})
        run(M.move("forward", 1))
        self.assertNotIn("risky", self.body(game, "/move"))
        game = self.game({})
        run(M.move("forward", 1, risky=True))
        self.assertIs(self.body(game, "/move")["risky"], True)
        game = self.game({})
        run(M.walk_to(3, 4, risky=True))
        self.assertIs(self.body(game, "/walk")["risky"], True)


if __name__ == "__main__":
    unittest.main()
