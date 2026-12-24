"""Sessions of a run: what a resumed or continued one keeps, and what follows a rate limit (arena/run.py)."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from arena.player import EpisodeResult, RunPaths
from arena.run import Run, start


def write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def options(**given):
    names = ("category", "episode_actions", "effort", "model", "difficulty", "stall_min", "stall_on", "stall_judge",
             "milestones", "budget_min", "memory_from", "dev")
    return SimpleNamespace(**{**dict.fromkeys(names), "rules": "pack", **given})


class Sessions(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.old = self.root / "old"  # from before the --rules option
        write(self.old / "run.json", {"id": "old", "world": "arena-old", "budget_min": 60, "slot": 2})
        write(self.old / "summary.json", {"active_minutes": 60, "end_reason": "budget"})
        write(self.old / "protocol.jsonl", {"hash": "abc"})
        write(self.old / "referee_state.json",
              {"milestones": {"M1": 5}, "violations": ["x"], "judge_seen": [1], "session_marked": 2})
        (self.old / "memory").mkdir()

    def run_in_slot(self, run_id, slot):
        run = Run.__new__(Run)
        run.id, run.opts, run.log = run_id, options(), MagicMock()
        run.cfg = SimpleNamespace(slot=slot, runs_root=self.root, max_budget_min=None)
        run.paths = RunPaths(self.root / run_id)
        run.run_meta = {}
        run.load_general = MagicMock()
        run.prepare = lambda: run.paths.make()
        return run

    def test_a_resume_in_another_slot_changes_nothing(self):
        before = (self.old / "run.json").read_text(encoding="utf-8")
        with self.assertRaisesRegex(SystemExit, "slot 2"):
            self.run_in_slot("old", 1).prepare_resume()
        self.assertEqual((self.old / "run.json").read_text(encoding="utf-8"), before)
        self.assertTrue((self.old / "summary.json").exists())

    def test_a_run_resumed_with_changed_code_is_not_official(self):
        write(self.old / "run.json", {"id": "old", "world": "arena-old", "budget_min": 60, "slot": 2, "official": True})
        (self.old / "orchestrator.log").write_text("", encoding="utf-8")
        run = self.run_in_slot("old", 2)
        run.recorder = MagicMock()
        with patch("arena.run.git", return_value=" M arena/run.py"), patch("arena.run.session_options", return_value={}), \
                patch("arena.run.write_mcp_config"):
            with self.assertRaisesRegex(SystemExit, "dirty"):
                run.prepare_resume()
            self.assertTrue((self.old / "summary.json").exists())
            run.opts.dev = True
            run.prepare_resume()
        self.assertFalse(json.loads((self.old / "run.json").read_text(encoding="utf-8"))["official"])

    def test_a_continued_run_numbers_its_verdicts_anew_and_keeps_the_rules(self):
        run = self.run_in_slot("new", 2)
        run.prepare_continue("old")
        state = json.loads((run.paths.root / "referee_state.json").read_text(encoding="utf-8"))
        self.assertEqual(state, {"milestones": {"M1": 5}, "violations": []})
        self.assertEqual(run.opts.rules, "strict")


class RefusedRun(unittest.TestCase):
    def test_a_refused_run_leaves_its_id_free(self):
        with tempfile.TemporaryDirectory() as folder:
            cfg = SimpleNamespace(runs_root=Path(folder), max_budget_min=60, recording=None, obs=None, slot=1)
            for _ in range(2):
                with patch("arena.run.Game"), patch("arena.run.Recorder"), patch("arena.run.session_options"), \
                        patch("arena.run.signal"), self.assertRaisesRegex(SystemExit, "exceeds max_budget_min"):
                    start(cfg, options(id="test-refused", budget_min=90))
            self.assertEqual(list(Path(folder).iterdir()), [])


class RateLimit(unittest.TestCase):
    def play(self, *results):
        run = MagicMock()
        run.stop_requested.return_value = False
        run.stall.due.return_value = False
        with tempfile.TemporaryDirectory() as folder, patch("arena.run.run_episode", side_effect=results), \
                patch("arena.run.time") as clock:
            clock.monotonic.side_effect = range(0, 10**6, 100)
            clock.time.return_value = 0
            run.paths = RunPaths(Path(folder))
            reason, _ = Run._play(run, 10**6, 0.0, 1, 0, 0, 0, "budget")
        return run, reason, [c.args[0] for c in run.record_episode.call_args_list]

    def result(self, stopped_by=None, limited=False):
        return EpisodeResult(exit_code=0, seconds=600, stopped_by=stopped_by, rate_limited=limited)

    def test_the_next_episode_has_its_own_number(self):
        _, reason, episodes = self.play(self.result(limited=True), self.result("budget"))
        self.assertEqual((reason, episodes), ("budget", [1, 2]))

    def test_a_finished_run_does_not_wait_for_the_limit(self):
        _, reason, episodes = self.play(self.result("stalled", limited=True))
        self.assertEqual((reason, episodes), ("stalled", [1]))

    def test_a_dead_game_is_restarted(self):
        run, _, _ = self.play(self.result("game_down", limited=True), self.result("budget"))
        run.recover.assert_called_once()


if __name__ == "__main__":
    unittest.main()
