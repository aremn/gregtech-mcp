"""The curator's bookkeeping (huygens/curator_mcp.py, review.py, evidence.py): merges can be undone, counts are added
once, and every tool call has a reference of its own."""

import asyncio
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from huygens import curator, general, review
from huygens.evidence import Call, Evidence, supports
from huygens.store import ARCHIVE, Memory, Refused

ROOT = Path(__file__).resolve().parents[1]


def fact(id, text="text", status="observed", confirm=1, **more):
    evidence = [{"where": "old-run#1", "seen": f"seen {id}", "by": "player", "says": "for"}]
    return {"id": id, "topic": "steam", "text": text, "status": status, "evidence": evidence, "confirm": confirm,
            "contradict": 0, "created": "old-run#1", "updated": "old-run#1", **more}


def skill(id, uses, ok, **more):
    return {"id": id, "name": "boil", "when": "w", "steps": ["quests"], "expect": "e", "pitfalls": "", "status": "proven",
            "uses": uses, "ok": ok, "failures": [], "created": "c", "updated": "u", **more}


class Import(unittest.TestCase):
    def test_a_campaign_gets_the_corrected_version_of_a_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            kb, run = Memory(Path(tmp) / "kb"), Memory(Path(tmp) / "run")
            kb.data["skills"] = [skill("S1", 5, 5), skill("S2", 5, 5, name="smelt")]
            general.import_into(run, kb, "run#0")
            first, second = run.data["skills"]
            first.update({"uses": 4, "ok": 1})
            self.assertEqual(general.import_into(run, kb, "run#1"), {"added": 0, "refreshed": 0})
            kb.data["skills"][0].update({"steps": ["quests twice"], "updated": "later"})
            kb.data["skills"][1].update({"status": "retired", "updated": "later"})
            self.assertEqual(general.import_into(run, kb, "run#2"), {"added": 0, "refreshed": 2})
            self.assertEqual((first["steps"], first["uses"], first["ok"], first["status"]),
                             (["quests twice"], 4, 1, "proven"))
            self.assertEqual(second["status"], "retired")


    def test_facts_merged_on_the_general_level_are_one_in_the_campaign_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            kb, run = Memory(Path(tmp) / "kb"), Memory(Path(tmp) / "run")
            kb.data["facts"] = [fact("F1"), fact("F2")]
            general.import_into(run, kb, "run#0")
            run.data["facts"][1]["evidence"].append({"where": "run#1", "seen": "own", "by": "player", "says": "for"})
            kb.data["facts"] = [fact("F3", "both", merged=["F1", "F2"])]
            general.import_into(run, kb, "run#2")
            (only,) = run.data["facts"]
            self.assertEqual((only["kb"], only["text"]), ("F3", "both"))
            self.assertIn("own", [e["seen"] for e in only["evidence"]])
            self.assertEqual((only["confirm"], only["contradict"]), (2 * fact("F1")["confirm"], 2 * fact("F1")["contradict"]))
            self.assertEqual(general.import_into(run, kb, "run#3"), {"added": 0, "refreshed": 0})


class Lock(unittest.TestCase):
    def test_a_killed_retro_leaves_no_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = "from huygens import general\nwith general.lock():\n    print('locked', flush=True)\n    input()"
            holder = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, env=os.environ | {"HUYGENS_KB_DIR": tmp},
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            with holder, mock.patch.object(general, "KB_DIR", Path(tmp)):
                self.assertEqual(holder.stdout.readline().strip(), "locked")
                with self.assertRaises(TimeoutError), general.lock(wait_s=0.1):
                    pass
                holder.kill()
                holder.wait()
                with general.lock(wait_s=5):
                    pass


class Curation(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.kb, self.run = Memory(root / "kb"), Memory(root / "new-run" / "memory")
        promote = root / "promote.json"
        promote.write_text("[]", encoding="utf-8")
        env = {"HUYGENS_MODE": "promote", "HUYGENS_MEMORY_DIR": str(root / "kb"), "HUYGENS_WHERE": "curator",
               "HUYGENS_SOURCE_DIR": str(root / "new-run" / "memory"), "HUYGENS_PROMOTE_FILE": str(promote)}
        old = {k: os.environ.get(k) for k in env}
        os.environ.update(env)
        try:
            spec = importlib.util.spec_from_file_location("curator_under_test", ROOT / "huygens" / "curator_mcp.py")
            self.curator = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.curator)
        finally:
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)

    def fill(self, memory, facts=(), skills=()):
        memory.data["facts"], memory.data["skills"] = list(facts), list(skills)
        memory.save()

    def test_undoing_a_merge_restores_a_fact_that_was_itself_merged(self):
        before = {"facts": [fact("F10", merged=["F1", "F2"]), fact("F11")]}
        self.fill(self.kb, json.loads(json.dumps(before["facts"])))
        self.curator._merge(self.kb, ["F10", "F11"], "both")
        (change,) = review.changes(before, self.kb.data)
        review.revert(self.kb, before, change)
        self.assertEqual({f["id"] for f in self.kb.data["facts"]}, {"F10", "F11"})

    def test_an_undone_merge_can_be_decided_again(self):
        before = {"facts": [fact("F10"), fact("F11")]}
        self.fill(self.kb, json.loads(json.dumps(before["facts"])))
        self.assertTrue(asyncio.run(self.curator.pair_verdict("F10", "F11", "merge", text="both"))["ok"])
        after = Memory(self.kb.folder)
        (change,) = review.changes(before, after.data)
        review.revert(after, before, change)
        self.assertEqual(review.decided(after), set())

    def test_a_merge_keeps_all_evidence(self):
        evidence = [{"where": f"r#{i}", "seen": "s", "by": "player", "says": "for"} for i in range(6)]
        self.fill(self.kb, [fact("F1", evidence=evidence), fact("F2", evidence=evidence)])
        self.assertEqual(len(self.curator._merge(self.kb, ["F1", "F2"], "both")["evidence"]), 12)

    def test_what_the_player_said_is_not_evidence(self):
        call = Call("r#1.1", "inspect", "{}", '{"error": "out of reach"}', "copper conducts electricity",
                    frozenset({"inspect", "error", "out", "reach"}))
        found = Evidence([])
        found.calls, found.by_ref = [call], {call.ref: 0}
        self.assertFalse(supports(found, "r#1.1 copper conducts electricity")[0])
        self.assertTrue(supports(found, "r#1.1 error out of reach")[0])

    def test_only_the_curator_calls_a_skill_proven(self):
        self.fill(self.run, skills=[skill("S1", 0, 0, status="candidate")])
        with self.assertRaises(Refused):
            self.run.update_skill("new-run#1", {"quests"}, "S1", "prove")
        self.assertEqual(self.run.update_skill("c", {"quests"}, "S1", "prove", by="curator")["status"], "proven")

    def test_a_fact_merged_from_new_ones_is_audited(self):
        after = {"facts": [fact("F3", merged=["F1", "F2"], status="verified")]}
        self.assertEqual([c["kind"] for c in review.changes({"facts": []}, after)], ["new verified"])

    def test_a_withdrawn_fact_is_not_promoted_as_refuted(self):
        self.fill(self.run, [fact("F1")])
        self.run.update_fact("new-run#1", "F1", "retract")
        self.run.save()
        self.assertFalse(asyncio.run(self.curator.promote_fact("F1"))["ok"])
        self.assertEqual(Memory(self.kb.folder).data["facts"], [])

    def test_a_refutation_needs_a_call_that_speaks_against(self):
        call = {"where": "new-run#1", "seen": "new-run#1.10: it worked", "by": "curator", "says": "for"}
        self.fill(self.run, [fact("F1", evidence=[call])])
        self.run.update_fact("new-run#2", "F1", "retract")
        self.run.save()
        with mock.patch.object(self.curator, "supports", side_effect=lambda _, seen: (bool(seen), "no call")):
            self.assertFalse(asyncio.run(self.curator.promote_fact("F1"))["ok"])
        self.assertFalse(asyncio.run(self.curator.fact_set("F1", "retract"))["ok"])

    def test_a_merge_keeps_a_dispute_and_the_version_of_the_general_fact(self):
        self.fill(self.kb, [fact("F7")])
        general.import_into(self.run, self.kb, "new-run#0")
        self.run.data["facts"].append(fact("F2", status="disputed"))
        merged = self.curator._merge(self.run, ["F1", "F2"], "both")
        self.assertEqual(merged["status"], "disputed")
        self.assertEqual(general.import_into(self.run, self.kb, "new-run#1"), {"added": 0, "refreshed": 0})
        self.assertEqual(merged["text"], "both")

    def test_the_queue_knows_an_id_in_any_spelling(self):
        self.fill(self.run, [fact("F1")])
        self.curator.PROMOTE_FILE.write_text('[{"id": "F1"}]', encoding="utf-8")
        self.assertTrue(asyncio.run(self.curator.promote_fact("f1 "))["ok"])
        self.assertEqual(self.curator._promote_queue(), [])
        self.fill(self.kb, [fact("F1"), fact("F2")])
        self.assertTrue(asyncio.run(self.curator.pair_verdict("f1", "f2", "distinct"))["ok"])
        self.assertEqual(Memory(self.kb.folder).data["decided"], [["F1", "F2", "distinct"]])

    def test_an_archived_note_keeps_its_capital_letters(self):
        with mock.patch.object(self.run, "archive_text") as read:
            self.run.render("archive:LV_Plan")
        read.assert_called_once_with("LV_Plan")

    def test_a_promotion_the_audit_undid_is_forgotten(self):
        self.fill(self.kb, [fact("F1")])
        self.fill(self.run, [fact("F5", kb="F1"), fact("F6", kb="F2"), fact("F7", kb="F3")])
        curator.unlink_removed(self.run, self.kb, [{"id": "F5", "done": "into F1"}, {"id": "F6", "done": "into F2"}])
        self.assertEqual([f.get("kb") for f in Memory(self.run.folder).data["facts"]], ["F1", None, "F3"])

    def test_an_archived_note_is_read_only_from_the_archive(self):
        (self.run.folder / ARCHIVE).mkdir(parents=True)
        (self.run.folder / ARCHIVE / "plan.md").write_text("plan", encoding="utf-8")
        secret = self.run.folder.parent / "judge.md"
        secret.write_text("secret", encoding="utf-8")
        self.assertEqual(self.run.archive_text("plan.md"), "plan")
        for name in ("../../judge", str(secret)):
            with self.assertRaises(Refused):
                self.run.archive_text(name)

    def test_a_merged_fact_is_audited_when_its_status_changes(self):
        before = {"facts": [fact("F10", merged=["F1", "F2"])]}
        after = {"facts": [fact("F10", merged=["F1", "F2"], status="refuted")]}
        self.assertEqual([c["kind"] for c in review.changes(before, after)], ["refuted"])

    def test_a_checked_claim_that_says_something_else_is_audited(self):
        checked, open_one = fact("F1", "needs 32 EU", "verified"), fact("F2", "maybe", "observed")
        before = {"facts": [checked, open_one]}
        self.fill(self.kb, json.loads(json.dumps(before["facts"])))
        for id in ("F1", "F2"):
            self.assertTrue(asyncio.run(self.curator.fact_set(id, "edit", text="needs 512 EU"))["ok"])
        after = Memory(self.kb.folder)
        (change,) = review.changes(before, after.data)
        self.assertEqual((change["kind"], change["id"], change["was"]), ("reworded", "F1", "needs 32 EU"))
        review.revert(after, before, change)
        self.assertEqual(after.fact("F1")["text"], "needs 32 EU")

    def test_a_run_adds_only_its_own_confirmations(self):
        # The run has a copy of a fact that was merged into F7 since.
        self.fill(self.kb, [fact("F7", confirm=10, merged=["F2"])])
        copy = fact("F1", confirm=11, kb="F2")
        copy["evidence"].append({"where": "new-run#3", "seen": "again", "by": "player", "says": "for"})
        self.fill(self.run, [copy])
        for _ in range(2):  # the retro may be run again
            self.assertTrue(asyncio.run(self.curator.promote_fact("F1", into="F7"))["ok"])
        (general,) = Memory(self.kb.folder).data["facts"]
        self.assertEqual(general["confirm"], 11)
        self.assertEqual([e["where"] for e in general["evidence"]], ["old-run#1", "new-run#3"])

    def test_uses_of_a_skill_are_added_once(self):
        self.fill(self.kb, skills=[skill("S1", 5, 5)])
        self.fill(self.run, skills=[skill("S2", 3, 2)])
        for _ in range(2):
            self.assertTrue(asyncio.run(self.curator.promote_skill("S2", into="S1"))["ok"])
        (general,) = Memory(self.kb.folder).data["skills"]
        self.assertEqual((general["uses"], general["ok"]), (8, 7))

    def test_an_unknown_topic_is_refused(self):
        self.fill(self.run, [fact("F1")])
        self.assertFalse(asyncio.run(self.curator.promote_fact("F1", topic="metallurgy"))["ok"])
        self.assertEqual(Memory(self.kb.folder).data["facts"], [])

    def test_a_retried_episode_keeps_references_unique(self):
        episodes = self.run.folder.parent / "episodes"
        episodes.mkdir(parents=True)
        for name in ("ep-005-140000", "ep-005-150000"):
            use = {"type": "tool_use", "id": "t1", "name": "mcp__arena__inspect", "input": {"at": name}}
            result = {"type": "tool_result", "tool_use_id": "t1", "content": name}
            lines = [{"type": "assistant", "message": {"content": [use]}}, {"type": "user", "message": {"content": [result]}}]
            (episodes / f"{name}.jsonl").write_text("\n".join(map(json.dumps, lines)), encoding="utf-8")
        found = Evidence([episodes.parent])
        self.assertEqual([c.ref for c in found.calls], ["new-run#5.1", "new-run#5.2"])


if __name__ == "__main__":
    unittest.main()
