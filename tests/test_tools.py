"""The orchestrator's tools around a run: recording, publishing, the registry, the restart request and the broadcast."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from arena import __main__ as cli
from arena import recorder, registry, stream
from arena.run import last_episode


class ToolsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.runs = self.root / "local-runs"
        self.runs.mkdir()
        self.cfg = SimpleNamespace(runs_root=self.runs)


class Recording(ToolsTest):
    def test_the_sound_stays_with_the_game_when_the_client_replaces_its_window(self):
        rec = recorder.Recorder({"ffmpeg": "ffmpeg", "dir": str(self.root)}, "run", log=lambda _line: None)
        process = mock.Mock()
        process.poll.return_value = 0
        with mock.patch.object(recorder.subprocess, "Popen", return_value=process) as popen:
            for window in (1, 2):  # the loading window, then the game's own
                if window == 1:
                    rec.launch_env()
                rec.start(window)
            rec.stop()
            rec.launch_env()  # a client restart
            rec.start(3)
            rec.stop()
        for call in popen.call_args_list:
            call.kwargs["stderr"].close()
        sounds = [s["wav"] and Path(s["wav"]).name for s in json.loads(rec.manifest.read_text(encoding="utf-8"))]
        self.assertEqual(sounds, [None, "run.wav", "run-part3.wav"])


class Publishing(ToolsTest):
    def setUp(self):
        super().setUp()
        tools = self.root / "tools"
        tools.mkdir()
        (tools / "check_public.py").write_text(
            "import sys, pathlib\nsys.exit(any('secret' in pathlib.Path(f).read_text() for f in sys.argv[1:]))",
            encoding="utf-8")
        patch = mock.patch.object(cli.config_mod, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.published = self.root / "runs" / "short-1h-1"
        self.published.mkdir(parents=True)
        (self.published / "REPORT.md").write_text("report", encoding="utf-8")
        (self.runs / "short-1h-1").mkdir()

    def test_a_failed_check_leaves_the_published_version(self):
        source = self.runs / "short-1h-1" / "run.json"
        source.write_text("{}", encoding="utf-8")
        cli.publish(self.cfg, "short-1h-1")
        source.write_text('"secret"', encoding="utf-8")
        with self.assertRaises(SystemExit):
            cli.publish(self.cfg, "short-1h-1")
        self.assertEqual({f.name: f.read_text(encoding="utf-8") for f in self.published.iterdir()},
                         {"REPORT.md": "report", "run.json": "{}"})

    def test_an_unknown_run_is_an_error(self):
        with self.assertRaises(SystemExit):
            cli.publish(self.cfg, "short-1h-2")

    def test_without_a_built_mod_no_restart_is_requested(self):
        with mock.patch.object(cli.config_mod, "load", return_value=self.cfg), \
                mock.patch.object(sys, "argv", ["arena", "restart-client", "short-1h-1", "--install"]), \
                self.assertRaisesRegex(SystemExit, "no built mod"):
            cli.main()
        self.assertFalse((self.runs / "short-1h-1" / "restart_client").exists())


class Registry(ToolsTest):
    def test_the_status_follows_publishing_but_a_note_stays(self):
        for name in ("short-1h-1", "short-1h-2"):
            (self.runs / name).mkdir()
            (self.runs / name / "run.json").write_text("{}", encoding="utf-8")
        (self.root / "runs").mkdir()
        doc = self.root / "RUNS.md"
        doc.write_text(registry.BEGIN + registry.END, encoding="utf-8")
        with mock.patch.object(registry, "ROOT", self.root), mock.patch.object(registry, "DOC", doc):
            registry.rewrite(self.cfg)
            table = doc.read_text(encoding="utf-8").splitlines()
            self.assertEqual([line.split("|")[-2].strip() for line in table[3:5]], ["not published"] * 2)
            table[4] = table[4].replace("not published", "dropped")
            doc.write_text("\n".join(table), encoding="utf-8")
            for name in ("short-1h-1", "short-1h-2"):
                (self.root / "runs" / name).mkdir()
            registry.rewrite(self.cfg)
        table = doc.read_text(encoding="utf-8").splitlines()
        self.assertEqual([line.split("|")[-2].strip() for line in table[3:5]], ["published", "dropped"])


class Broadcast(unittest.TestCase):
    def test_without_the_games_device_nothing_captures_the_desktop(self):
        inputs = {}

        def call(name, **args):
            if name == "CreateInput":
                inputs[args["inputName"]] = args["inputKind"]
            elif name == "RemoveInput":
                del inputs[args["inputName"]]
            elif name == "GetInputList":
                return {"inputs": [{"inputName": n, "inputKind": k} for n, k in inputs.items()]}
            return {"propertyItems": [{"itemName": "Speakers", "itemValue": "1"}]}

        stream._sound(SimpleNamespace(call=call))
        self.assertEqual(inputs, {})


class Episodes(ToolsTest):
    def test_only_started_episodes_count(self):
        self.assertEqual(last_episode(self.runs), 0)
        for name in ("ep-000-plan-101010.jsonl", "ep-001-101010.jsonl", "ep-001-111111.jsonl", "ep-002-121212.jsonl"):
            (self.runs / name).touch()
        self.assertEqual(last_episode(self.runs), 2)


if __name__ == "__main__":
    unittest.main()
