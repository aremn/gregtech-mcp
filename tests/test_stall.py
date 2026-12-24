"""The stall window and the stall judge: candidate, verdicts, failures; the judge's dossier carries nothing the Player
wrote (arena/stall.py, arena/judge.py)."""

import json
import os
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from arena import judge
from arena.run import Run
from arena.stall import BACKSTOP_S, Stall

MIN = 60
MARKER = "PURPLE-OTTER-7731"  # a phrase only the Player wrote; it must never reach the judge


class Window(unittest.TestCase):
    def test_300_minutes_without_growth_is_a_candidate(self):
        s = Stall(300 * MIN, judge=True, count=5, now_active=0)
        self.assertFalse(s.due(299 * MIN))
        self.assertTrue(s.due(300 * MIN))
        # With the judge on, a running episode is not stopped at once ...
        self.assertIsNone(s.during_episode(300 * MIN))
        # ... only wrapped up when it runs on far past the window.
        self.assertEqual(s.during_episode(300 * MIN + BACKSTOP_S), "stall_check")

    def test_growth_starts_a_new_window(self):
        s = Stall(300 * MIN, judge=True, count=5, now_active=0)
        self.assertFalse(s.observe(5, 200 * MIN))
        self.assertTrue(s.observe(6, 250 * MIN))
        self.assertFalse(s.due(500 * MIN))
        self.assertTrue(s.due(550 * MIN))

    def test_a_half_written_state_is_not_growth(self):
        run = Run.__new__(Run)
        run.opts = SimpleNamespace(stall_on="production")
        with tempfile.TemporaryDirectory() as folder:
            run.paths = SimpleNamespace(root=Path(folder))
            state = Path(folder) / "referee_state.json"
            self.assertEqual(run.progress_count(), 0)
            state.write_text('{"growth_events": 42}', encoding="utf-8")
            self.assertEqual(run.progress_count(), 42)
            state.write_text('{"growth_ev', encoding="utf-8")
            self.assertEqual(run.progress_count(), 42)

    def test_verdicts(self):
        s = Stall(300 * MIN, judge=True, count=0, now_active=0)
        self.assertFalse(s.after("growth", 300 * MIN))
        self.assertFalse(s.due(500 * MIN))  # the window starts again
        self.assertFalse(s.after("unclear", 600 * MIN))
        self.assertFalse(s.due(800 * MIN))
        self.assertTrue(s.after("no_growth", 900 * MIN))

    def test_without_the_judge_the_run_stops_at_once(self):
        s = Stall(90 * MIN, judge=False, count=0, now_active=0)
        self.assertEqual(s.during_episode(90 * MIN), "stalled")


class Verdict(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(judge.parse_verdict('{"verdict": "no_growth", "reasons": "only upkeep"}')["verdict"],
                         "no_growth")
        self.assertEqual(judge.parse_verdict('Here: {"verdict": "growth", "reasons": "x"} done')["verdict"], "growth")
        self.assertEqual(judge.parse_verdict('{"verdict": "maybe"}')["verdict"], "unclear")
        self.assertEqual(judge.parse_verdict("I think the base grew.")["verdict"], "unclear")
        self.assertEqual(judge.parse_verdict("")["verdict"], "unclear")

    def result(self, text="", **kw):
        return SimpleNamespace(result_text=text, init=kw.get("init", {"tools": []}), usage={"total_cost_usd": 0.12},
                               stopped_by=kw.get("stopped_by"), is_error=kw.get("is_error", False),
                               exit_code=kw.get("exit_code", 0))

    def ask(self, runner):
        with tempfile.TemporaryDirectory() as tmp:
            record = judge.ask(None, Path(tmp), 1, "dossier", "m", None, 300, runner=runner, log=lambda m: None)
            saved = json.loads((Path(tmp) / "judge" / "verdict-1.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["verdict"], record["verdict"])
            mcp = json.loads((Path(tmp) / "judge" / "mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(mcp, {"mcpServers": {}})  # the judge has no tools
            return record

    def test_answers(self):
        self.assertEqual(self.ask(lambda *a, **k: self.result('{"verdict": "no_growth", "reasons": "r"}'))["verdict"],
                         "no_growth")
        self.assertEqual(self.ask(lambda *a, **k: self.result('{"verdict": "growth", "reasons": "r"}'))["cost_usd"],
                         0.12)

    def test_every_failure_is_unclear(self):
        def boom(*a, **k):
            raise RuntimeError("no token")
        self.assertEqual(self.ask(boom)["verdict"], "unclear")
        self.assertEqual(self.ask(lambda *a, **k: self.result('{"verdict": "no_growth"}', stopped_by="timeout"))
                         ["verdict"], "unclear")
        self.assertEqual(self.ask(lambda *a, **k: self.result("", is_error=True, exit_code=1))["verdict"], "unclear")
        self.assertEqual(self.ask(lambda *a, **k: self.result('{"verdict": "no_growth"}',
                                                              init={"tools": ["Bash"]}))["verdict"], "unclear")

    def test_the_session_is_bounded(self):
        seen = {}

        def runner(cfg, paths, model, prompt, transcript, should_stop, grace_s, system_prompt, effort):
            seen.update(grace_s=grace_s, system=system_prompt.name, stop=should_stop())
            return self.result('{"verdict": "growth", "reasons": ""}')
        self.ask(runner)
        self.assertEqual(seen, {"grace_s": 5, "system": "JUDGE.md", "stop": None})


class Dossier(unittest.TestCase):
    def build(self, tmp: Path, now: datetime):
        run, game = tmp / "run", tmp / "game"
        (run / "episodes").mkdir(parents=True)
        (game / "arena" / "logs").mkdir(parents=True)
        ts = lambda minutes: (now - timedelta(minutes=minutes)).isoformat(timespec="seconds")  # noqa: E731
        protocol = [
            {"ts": ts(200), "type": "recipe_first", "data": {"recipe": "gtceu:bender/plate", "machine": "gtceu:lv_bender",
                                                               "tier": "LV", "eut": 24}},
            {"ts": ts(100), "type": "production", "data": {"consumers": {"LV": {"recipes": 30, "ticks": 6000}},
                                                             "machines": {"gtceu:lv_bender": [30, 6000]}}},
            {"ts": ts(50), "type": "teleport", "data": {"detail": "mark 'home'"}},
            {"ts": ts(40), "type": "trash", "data": {"detail": "12x minecraft:cobblestone"}},
            {"ts": ts(30), "type": "quest", "data": {"id": "ABC"}},
            {"ts": ts(400), "type": "recipe_first", "data": {"recipe": "gtceu:macerator/x", "tier": "ULV"}},
        ]
        (run / "protocol.jsonl").write_text("\n".join(json.dumps(e) for e in protocol), encoding="utf-8")
        (run / "referee_state.json").write_text(json.dumps(
            {"ledger": {"frontier": "LV", "machines": ["gtceu:lv_bender", "gtceu:lv_wiremill"]},
             "milestones": {"P4": {}}}), encoding="utf-8")
        actions = [
            {"ts": ts(60), "method": "POST", "path": "/place_block", "code": 200, "request": {"x": 100, "y": 64, "z": -40}},
            {"ts": ts(59), "method": "POST", "path": "/baritone", "code": 200, "request": {"command": "mine iron_ore"}},
            {"ts": ts(59), "method": "POST", "path": "/baritone", "code": 200, "request": {"command": "goto 300 70 -200"}},
            {"ts": ts(59), "method": "GET", "path": "/baritone/status", "code": 200, "request": {}},
            {"ts": ts(58), "method": "POST", "path": "/baritone", "code": 200, "request": {"command": f"{MARKER} go"}},
            {"ts": ts(57), "method": "POST", "path": "/mark", "code": 200, "request": {"name": MARKER}},
            {"ts": ts(56), "method": "POST", "path": "/screen/type", "code": 200, "request": {"text": MARKER}},
            {"ts": ts(55), "method": "POST", "path": "/craft", "code": 200, "request": {"item": "gtceu:iron_plate"},
             "response": {"ok": True}},
            {"ts": ts(55), "method": "POST", "path": "/craft", "code": 200, "request": {"item": "gtceu:iron_plate"},
             "response": {"ok": False, "error": "missing ingredients"}},
            {"ts": ts(54), "method": "POST", "path": "/craft", "code": 400, "request": {"item": MARKER}},
            {"ts": ts(53), "method": "GET", "path": "/recipes", "code": 200, "request": {"q": MARKER},
             "response": MARKER},
            {"ts": ts(52), "method": "POST", "path": "/hud", "code": 200, "request": {"intent": MARKER}},
        ]
        day = now.astimezone().strftime("%Y-%m-%d")
        (game / "arena" / "logs" / f"actions-{day}.jsonl").write_text(
            "\n".join(json.dumps(a) for a in actions), encoding="utf-8")
        transcript = [
            {"type": "assistant", "message": {"content": [
                {"type": "thinking", "thinking": f"I should {MARKER}"},
                {"type": "text", "text": f"Building the bender line. {MARKER}"},
                {"type": "tool_use", "name": "mcp__arena__journal_write", "input": {"text": MARKER}},
                {"type": "tool_use", "name": "mcp__arena__place_block", "input": {"x": 1, "y": 2, "z": 3}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": MARKER}]}},
            {"type": "result", "result": MARKER},
        ]
        (run / "episodes" / "ep-007-120000.jsonl").write_text("\n".join(json.dumps(t) for t in transcript),
                                                              encoding="utf-8")
        return run, game

    def test_nothing_the_player_wrote(self):
        now = datetime.now(timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            run, game = self.build(Path(tmp), now)
            text = judge.dossier(run, game, now - timedelta(minutes=300), now, 300)
        self.assertNotIn(MARKER, text)
        self.assertLessEqual(len(text), judge.MAX_CHARS)
        # ... while the evidence is there.
        self.assertIn("gtceu:bender/plate", text)
        self.assertIn("LV 30 recipes 5.0 min", text)
        self.assertIn("/place_block 1", text)
        self.assertIn("mine 1", text)
        self.assertIn("goto 1", text)
        self.assertIn("288 -208: 1", text)  # the goto target's cell
        self.assertIn("and 1 Baritone status polls", text)
        self.assertIn("gtceu:iron_plate x1", text)
        self.assertIn("minecraft:cobblestone x12", text)
        self.assertIn("journal_write 1", text)
        self.assertIn("gtceu:lv_wiremill", text)  # worked before, stood in the window
        # The previous window holds the older first recipe.
        prev = text.split("previous window")[2]
        self.assertIn("gtceu:macerator/x", prev)

    def test_size_is_capped(self):
        now = datetime.now(timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            run, game = self.build(Path(tmp), now)
            many = [{"ts": now.isoformat(), "type": "production",
                     "data": {"machines": {f"gtceu:machine_{i}_{'x' * 80}": [1, 20] for i in range(3000)}}}]
            with open(run / "protocol.jsonl", "a", encoding="utf-8") as f:
                f.write("\n" + "\n".join(json.dumps(e) for e in many))
            text = judge.dossier(run, game, now - timedelta(minutes=300), now + timedelta(seconds=1), 300)
        self.assertLessEqual(len(text), judge.MAX_CHARS)


if __name__ == "__main__":
    unittest.main()
