"""The Referee against a stand-in game API: ledger events become protocol records, rulesets and shadow, restarts,
judge verdicts, and a hash chain that still verifies."""

import json
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlparse

import referee.__main__ as ref


class Game:
    """The mod's /referee endpoints, with a ledger that can be restarted (a new boot) from the test."""

    def __init__(self, world):
        self.world = world
        self.boot = "boot-A"
        self.events: list[dict] = []
        self.dropped = 0
        self.commands: list[str] = []
        self.lock = threading.Lock()

    def add(self, *events):
        with self.lock:
            for e in events:
                self.events.append(dict(e, seq=len(self.events) + 1))

    def restart(self, boot):
        with self.lock:
            self.boot, self.events = boot, []

    def snapshot(self):
        return {"ok": True, "inWorld": True, "world": self.world, "difficulty": "peaceful", "allowCommands": False,
                "keepInventory": True, "gameTime": 1000, "paused": False, "commands": list(self.commands), "teleports": [],
                "players": [{"name": "Claude", "gameMode": "survival", "dimension": "minecraft:overworld",
                             "x": 0, "y": 64, "z": 0, "deaths": 0,
                             "inventory": [{"id": "minecraft:stone_pickaxe", "count": 1}],
                             "questsCompleted": [], "machinesWorking": [], "machineOutputs": []}]}

    def ledger(self, since):
        with self.lock:
            events = [e for e in self.events if e["seq"] > since]
            return {"ok": True, "boot": self.boot, "seq": len(self.events), "dropped": self.dropped,
                    "events": events}


def serve(game):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/referee/snapshot":
                body = game.snapshot()
            elif url.path == "/referee/ledger":
                body = game.ledger(int(parse_qs(url.query).get("since", ["0"])[0]))
            else:
                self.send_response(404)
                self.end_headers()
                return
            data = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def entries(run_dir):
    return [json.loads(line) for line in (run_dir / "protocol.jsonl").read_text(encoding="utf-8").splitlines()]


def wait_for(pred, timeout=10):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(0.05)
    return False


class RefereeWithLedger(unittest.TestCase):
    def start(self, run_dir, port):
        argv = ["referee", "--run-dir", str(run_dir), "--port", str(port)]
        patches = [mock.patch.object(ref, "POLL_S", 0.05), mock.patch.object(ref, "HEARTBEAT_S", 0.2),
                   mock.patch.object(sys, "argv", argv)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        t = threading.Thread(target=ref.main, daemon=True)
        t.start()
        return t

    def test_ledger_rulesets_restart_and_judge(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            run = {"id": "test-v2", "commit": "x", "dirty": False, "category": "scratch", "world": "arena-test",
                   "seed": "", "difficulty": "peaceful", "budget_min": 60, "model": "m", "rules": "pack",
                   "milestones": "v2"}
            (run_dir / "run.json").write_text(json.dumps(run), encoding="utf-8")
            game = Game("arena-test")
            server = serve(game)
            self.addCleanup(server.server_close)
            self.addCleanup(server.shutdown)
            game.add({"type": "craft", "gt": 10, "item": "minecraft:stone_pickaxe", "count": 1, "inputs": []},
                     {"type": "recipe", "gt": 20, "machine": "gtceu:lv_bender", "recipe": "gtceu:bender/plate",
                      "kind": "electric", "gen": False, "eut": 24, "duration": 100,
                      "outputs": {"gtceu:iron_plate": 1}})
            t = self.start(run_dir, server.server_address[1])
            state_file = run_dir / "referee_state.json"

            def kinds():
                return [e["type"] for e in entries(run_dir)] if (run_dir / "protocol.jsonl").exists() else []

            self.assertTrue(wait_for(lambda: "production" in kinds() and "milestone_shadow" in kinds()), kinds())
            # A restarted client: a new record, read from its start, and a gap noted.
            game.restart("boot-B")
            game.add({"type": "recipe", "gt": 30, "machine": "gtceu:mv_chemical_reactor",
                      "recipe": "gtceu:chemical_reactor/x", "kind": "electric", "gen": False, "eut": 120,
                      "duration": 100, "outputs": {}})
            self.assertTrue(wait_for(lambda: kinds().count("recipe_first") == 2), kinds())
            (run_dir / "judge").mkdir()
            (run_dir / "judge" / "verdict-1.json").write_text(json.dumps(
                {"n": 1, "verdict": "growth", "reasons": "new MV chemistry", "window_min": 300,
                 "dossier_sha256": "ab"}), encoding="utf-8")
            self.assertTrue(wait_for(lambda: "judge" in kinds()), kinds())
            (run_dir / "referee.stop").touch()
            t.join(10)
            self.assertFalse(t.is_alive())

            log = entries(run_dir)
            types = [e["type"] for e in log]
            self.assertEqual(types[0], "run_start")
            self.assertEqual(log[0]["data"]["milestones"], "v2")
            self.assertEqual(types[-1], "run_end")
            self.assertEqual(types.count("ledger_gap"), 1)
            self.assertEqual(types.count("judge"), 1)
            p0 = next(e for e in log if e["type"] == "milestone")
            self.assertEqual((p0["data"]["id"], p0["data"]["ruleset"]), ("P0", "v2"))
            m0 = next(e for e in log if e["type"] == "milestone_shadow" and e["data"]["id"] == "M0")
            self.assertEqual(m0["data"]["ruleset"], "v1")
            first = [e["data"]["tier"] for e in log if e["type"] == "recipe_first"]
            self.assertEqual(first, ["LV", "MV"])
            state = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(state["ledger"]["frontier"], "MV")
            self.assertIn("P0", state["milestones"])
            self.assertIn("M0", state["milestones_shadow"])
            self.assertGreaterEqual(state["growth_events"], 4)
            self.assertEqual(ref.verify(run_dir / "protocol.jsonl"), (True, "ok"))


    def test_a_command_after_a_client_restart_is_a_violation(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            run = {"id": "test", "commit": "x", "dirty": False, "category": "scratch", "world": "arena-test",
                   "seed": "", "difficulty": "peaceful", "budget_min": 60, "model": "m", "rules": "pack"}
            (run_dir / "run.json").write_text(json.dumps(run), encoding="utf-8")
            game = Game("arena-test")
            server = serve(game)
            self.addCleanup(server.server_close)
            self.addCleanup(server.shutdown)
            t = self.start(run_dir, server.server_address[1])

            def violations():
                if not (run_dir / "protocol.jsonl").exists():
                    return []
                return [e["data"]["detail"] for e in entries(run_dir) if e["type"] == "violation"]

            game.commands = ["Claude: /time set day"]
            self.assertTrue(wait_for(lambda: len(violations()) == 1))
            game.commands = ["Claude: /give"]  # a new client with a list of its own
            self.assertTrue(wait_for(lambda: len(violations()) == 2))
            (run_dir / "referee.stop").touch()
            t.join(10)
            self.assertEqual(violations(), ["command executed: Claude: /time set day",
                                            "command executed: Claude: /give"])


class Verify(unittest.TestCase):
    def test_edited_and_cut_protocols(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "protocol.jsonl"
            protocol = ref.Protocol(path)
            for kind in ("run_start", "quest", "run_end"):
                protocol.write(kind, id="a")
            whole = path.read_text(encoding="utf-8")
            self.assertEqual(ref.verify(path), (True, "ok"))
            path.write_text(whole.replace('"quest"', '"death"'), encoding="utf-8")
            self.assertFalse(ref.verify(path)[0])
            path.write_text("\n".join(whole.splitlines()[:-1]), encoding="utf-8")
            self.assertIn("no run_end", ref.verify(path)[1])


class RulesetSwap(unittest.TestCase):
    def test_a_v1_campaign_moving_to_v2(self):
        state = {"milestones": {"M2": {"name": "An LV machine runs a recipe"}}}
        ref.milestone_ruleset(state, "v2")
        self.assertEqual(state["milestones"], {})
        self.assertIn("M2", state["milestones_shadow"])
        self.assertEqual(state["milestones_ruleset"], "v2")
        ref.milestone_ruleset(state, "v2")  # the next session of the same ruleset: nothing moves
        self.assertIn("M2", state["milestones_shadow"])

    def test_v1_stays_v1(self):
        state = {"milestones": {"M0": {}}}
        ref.milestone_ruleset(state, "v1")
        self.assertIn("M0", state["milestones"])
        self.assertEqual(state["milestones_shadow"], {})


if __name__ == "__main__":
    unittest.main()
