"""Offline integration tests. All judgments and responses here are synthetic."""

import io
import itertools
import json
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from vocabulary_machine import cli, english, packs, profile, session, study


class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name in ("socket.socket.connect", "socket.socket.connect_ex", "socket.socket.sendto",
                     "socket.create_connection", "socket.getaddrinfo"):
            guard = patch(name, side_effect=AssertionError("Network disabled"))
            guard.start()
            cls.addClassCleanup(guard.stop)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.folder = self.base / "study"
        self.start_patch = patch.object(profile, "registry", return_value=self.base / "registry.json")
        self.start_patch.start()
        self.addCleanup(self.start_patch.stop)

    def command(self, *args, answers=()):
        output = io.StringIO()
        parsed = cli.parser().parse_args(list(map(str, args)))
        with redirect_stdout(output), patch("sys.stdin.isatty", return_value=True), \
                patch("sys.stdout.isatty", return_value=True), patch("builtins.input", side_effect=answers):
            cli.run(parsed, parsed.command == "test" and parsed.action is not None)
        return output.getvalue()

    def test_terminal_and_json_work_without_network(self):
        directory = self.base / "disposable"
        self.command("profile", "create", directory)
        self.command("test", "--mode", "choose", "--plain", "--count", 1, answers=["/hint", "4", ""])
        first = profile.load_result(directory, profile.manifest(directory), "latest")
        self.assertEqual(first["summary"]["assisted_counts"]["not_sure"], 1)
        public = self.base / "public.json"
        self.command("test", "start", "--interface", "json", "--count", 1, "--output", public)
        prompt = profile.read(public)
        self.assertEqual(set(prompt["questions"][0]), {"id", "word", "pos", "context", "choices"})
        answers = self.base / "answer.json"
        profile.write(answers, dict(id=prompt["id"], answers=[dict(id="q1", choice="a")]))
        result = json.loads(self.command("test", "submit", "--session", public, "--answers", answers))
        self.assertEqual(result["respondent"], "ai")
        self.assertEqual(len(profile.manifest(directory)["runs"]), 2)

    def test_reproducible_scoring_all_orders(self):
        self.command("drafts", "generate", self.folder)
        second = self.base / "other"
        self.command("drafts", "generate", second)
        for name in ("drafts.json", "skips.json", "blind-1.json", "blind-2.json"):
            self.assertEqual((self.folder / name).read_bytes(), (second / name).read_bytes())
        pack = profile.read(self.folder / "drafts.json")
        self.assertEqual(len(pack["items"]), 50)
        snapshot = Path(__file__).resolve().parents[1] / "DOCS/OFFLINE/drafts.json"
        self.assertEqual(pack, profile.read(snapshot))
        self.assertEqual(study.length_check(pack["items"]), (19, 38))
        self.assertEqual(self.command("drafts", "report", self.folder),
                         snapshot.with_name("REVIEW.md").read_text(encoding="utf-8"))
        controls = [i for i in pack["controls"] if i["origin"] == "flaw"]
        self.assertEqual(len(controls), 3)
        for item in controls:
            self.assertTrue(english.context_issue(item["word"], item["context"]) or
                            english.wording(item["meaning"], item["distractors"][0]))
        self.assertEqual({i["id"] for i in pack["items"]} & set(english.HOLDS), set(english.HOLDS))
        self.assertEqual(len({i["word"] for i in pack["items"]}), 50)
        with self.assertRaisesRegex(ValueError, "ungraded"):
            packs.load(self.folder / "drafts.json")
        other = english.generate(73, 2, False)
        self.assertTrue(all(not english.held_out(i["word"]) for i in other["items"]))
        self.assertFalse((self.base / "registry.json").exists())
        db = dict(packs.synsets())
        for item in pack["items"]:
            self.assertTrue(english.held_out(item["word"]))
            self.assertIn(item["context"], db[item["sense"]]["example"])
            ids = [item["sense"], *(e["sense"] for e in item["evidence"])]
            self.assertEqual([db[k]["definition"][0] for k in ids], study.meanings(item))
            for a, b in itertools.combinations(ids, 2):
                self.assertIsNone(english.pair_issue(db, a, b))
            for order in itertools.permutations(study.meanings(item)):
                with patch("random.shuffle", lambda seq: seq.__setitem__(slice(None), order)):
                    run = session.create(pack, [item], "choose", "human", None)
                public = session.public(run)["questions"][0]
                self.assertEqual(set(public), {"id", "word", "pos", "context", "choices"})
                self.assertEqual(list(public["choices"].values()), [*order, "Not sure"])
                for code, text in public["choices"].items():
                    expected = ("not_sure" if code == "not_sure" else
                                "correct" if text == item["meaning"] else "incorrect")
                    result = session.finish(run, {"q1": code}, {}, set())
                    self.assertEqual(result["responses"][0]["outcome"], expected)

    def test_blind_changes_and_disagreements(self):
        self.command("drafts", "generate", self.folder, "--per-band", 1)
        pack = profile.read(self.folder / "drafts.json")
        path = self.folder / "blind-1.json"
        original = profile.read(path)
        edited = profile.read(path)
        edited["questions"][0]["context"] = "Changed"
        profile.write(path, edited)
        with self.assertRaisesRegex(ValueError, "original blind"):
            self.simulate_review(pack, "1")
        profile.write(path, original)
        self.simulate_review(pack, "1")
        self.simulate_review(pack, "2")
        path = self.folder / "check-2.json"
        check = profile.read(path)
        item = study.decisions(self.folder, pack)[0][0]
        next(row for row in check["checks"] if row["word"] == item["word"])["verdict"] = "hold"
        profile.write(path, check)
        admitted, statuses, *_ = study.decisions(self.folder, pack)
        self.assertEqual(statuses[item["id"]], "disagreement")
        self.assertNotIn(item, admitted)

    def simulate_review(self, pack, slot, miss=False):
        path = self.folder / f"blind-{slot}.json"
        data = profile.read(path)
        for row, item in zip(data["questions"], study.packet(pack, slot)[1], strict=True):
            self.assertEqual(set(row), {"id", "word", "pos", "context", "options", "defensible",
                                       "reasons", "concerns"})
            options = study.meanings(item)
            correct = options[:2] if item["origin"] == "flaw" and not miss else options[:1]
            row.update(defensible=[k for k, v in row["options"].items() if v in correct],
                       concerns="", reasons=dict.fromkeys("abc", "synthetic"))
        profile.write(path, data)
        self.command("drafts", "reveal", self.folder, "--slot", slot)
        with self.assertRaisesRegex(ValueError, "already"):
            self.command("drafts", "reveal", self.folder, "--slot", slot)
        path = self.folder / f"check-{slot}.json"
        check = profile.read(path)
        for row in check["checks"]:
            row["verdict"] = "pass"
        profile.write(path, check)

    def test_contrast_packets_and_followup_visits(self):
        self.command("drafts", "generate", self.folder, "--method", "contrasts")
        pack = profile.read(self.folder / "drafts.json")
        snapshot = Path(__file__).resolve().parents[1] / "DOCS/OFFLINE/CONTRASTS/drafts.json"
        self.assertEqual(pack, profile.read(snapshot))
        self.assertEqual(self.command("drafts", "report", self.folder),
                         snapshot.with_name("REVIEW.md").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "ungraded"):
            packs.load(self.folder / "drafts.json")
        for slot in ("1", "2"):
            self.simulate_review(pack, slot)
        admitted = study.decisions(self.folder, pack)[0]
        self.assertEqual(len(admitted), 68)
        previous, rng, used = [], random.Random(72), set()
        for participant in range(3):
            sample = study.pilot_sample(admitted, participant, previous, rng)
            topics = [i["family"] for i in sample if "family" in i]
            self.assertEqual((len(topics), len(set(topics))), (20, 20))
            used.update(i["word"] for i in sample)
            previous.extend(dict(id=i["id"], participant=participant, other="", cue="", reason="",
                                 hint=False, choice=0) for i in sample)
            again = study.pilot_sample(admitted, participant, previous, rng)
            self.assertCountEqual(sample, again)
        self.assertEqual(len(used), len(admitted))
        path = self.folder / "check-1.json"
        checks = profile.read(path)
        next(c for c in checks["checks"] if c["word"] == "permit")["verdict"] = "hold"
        profile.write(path, checks)
        admitted = study.decisions(self.folder, pack)[0]
        self.assertEqual(len(admitted), 65)
        self.assertFalse(any(i.get("family") == "rules" for i in admitted))
        self.assertFalse((self.base / "registry.json").exists())

    def test_missed_control_blocks_every_pilot(self):
        self.command("drafts", "generate", self.folder, "--per-band", 1)
        pack = profile.read(self.folder / "drafts.json")
        with self.assertRaisesRegex(ValueError, "Complete all"):
            self.command("drafts", "reveal", self.folder, "--slot", 1)
        self.simulate_review(pack, "1")
        self.simulate_review(pack, "2", miss=True)
        admitted, _, missed, complete = study.decisions(self.folder, pack)
        self.assertTrue(complete)
        self.assertEqual(missed, 3)
        self.assertFalse(admitted)
        with self.assertRaisesRegex(ValueError, "blocked"):
            self.command("drafts", "pilot", self.folder, "--participant", 1)

    def test_ungraded_pilot_and_report(self):
        self.command("drafts", "generate", self.folder, "--per-band", 2)
        pack = profile.read(self.folder / "drafts.json")
        self.simulate_review(pack, "1")
        self.assertFalse(study.decisions(self.folder, pack)[0])
        self.simulate_review(pack, "2")
        admitted = study.decisions(self.folder, pack)[0]
        self.assertTrue(admitted)
        self.assertEqual({i["origin"] for i in admitted}, {"authored", "generated"})
        self.assertFalse({i["id"] for i in admitted} & set(english.HOLDS))
        for participant, inputs in [(1, ["/hint", "1"]), (1, ["2"]), (2, ["4"])]:
            self.command("drafts", "pilot", self.folder, "--participant", participant, "--count", 100,
                         answers=[*inputs, "private explanation", "private concern", "private cue"] * len(admitted))
        counts = study.tally(study.attempts(self.folder, pack))
        for i in admitted:
            n = counts[i["id"]]
            self.assertEqual((n["first"], n["hinted_first"], n["repeats"], n[3]), (1, 1, 1, 1))
        report = self.command("drafts", "report", self.folder)
        self.assertNotIn("private", report)
        self.assertIn("insufficient data", report)
        self.assertIn("alternative defended", report)
        self.assertIn("grammar or length cue", report)
        self.assertFalse((self.base / "registry.json").exists())
        pack["items"][0]["meaning"] = "altered"
        with self.assertRaisesRegex(ValueError, "changed"):
            study.decisions(self.folder, pack)
