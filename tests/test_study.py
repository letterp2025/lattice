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

from vocabulary_machine import cli, contrasts, english, packs, profile, session, study, terminal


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
        first = self.command("--plain", answers=["en", "vocabulary", "answer", "choose", "settings",
                                                 "size", "1", "save", "learn", "/hint", "4", "", "home", "exit"])
        self.assertIn("Answer format   Explain in your own words", first)
        self.assertIn("Answer format   Multiple choice", first)
        first = profile.load_result(directory, profile.manifest(directory), "latest")
        self.assertEqual(first["summary"]["assisted_counts"]["not_sure"], 1)
        self.assertEqual(first["mode"], "choose")
        self.assertEqual(profile.manifest(directory)["settings"]["vocabulary"]["en"]["answer"], "choose")
        public = self.base / "public.json"
        self.command("test", "start", "--interface", "json", "--count", 1, "--output", public)
        prompt = profile.read(public)
        self.assertEqual(set(prompt["questions"][0]), {"id", "word", "pos", "context", "choices"})
        answers = self.base / "answer.json"
        profile.write(answers, dict(id=prompt["id"], answers=[dict(id="q1", choice="a")]))
        result = json.loads(self.command("test", "submit", "--session", public, "--answers", answers))
        self.assertEqual(result["respondent"], "ai")
        self.assertEqual(len(profile.manifest(directory)["runs"]), 2)

    def test_generated_practice_uses_main_profile_and_result_flow(self):
        directory = self.base / "practice-profile"
        self.command("profile", "create", directory)
        generated, selected = contrasts.practice(42, 2)
        first = self.command("--plain", answers=["en", "vocabulary", "settings", "source", "generated",
                                                 "save", "answer", "choose", "settings", "seed", "42",
                                                 "size", "2", "save", "learn",
                                                 "1", "4", "", "home", "exit"])
        manifest = profile.manifest(directory)
        self.assertEqual(len(manifest["runs"]), 1)
        result = profile.load_result(directory, manifest, "latest")
        self.assertEqual(result["kind"], "practice")
        self.assertEqual(result["mode"], "choose")
        self.assertEqual(result["data"]["version"], "en-matched-1-matched-1-42-12-evaluation")
        self.assertEqual(result["practice_seed"], 42)
        self.assertEqual(result["data"]["version"], generated["version"])
        self.assertEqual([q["item_id"] for q in result["questions"]],
                         [i["id"] for i in selected])
        self.assertEqual(result["summary"]["total"], 2)
        self.assertIn("Matched meaning builder  |  Multiple choice", first)
        self.assertIn("Question set seed 42", first)
        self.assertNotIn("Your vocabulary level", first)
        self.assertTrue((directory / "results" / f"{result['id']}.json").exists())
        listing = self.command("results", "list")
        self.assertIn("Matched meaning builder", listing)
        invalid = self.command("--plain", answers=["en", "vocabulary", "settings", "size", "21",
                                                   "back", "home", "exit"])
        self.assertIn("Choose 1 to 20 questions", invalid)

    def test_oewn_predefined_method_runs_through_learn_today(self):
        directory = self.base / "oewn-profile"
        self.command("profile", "create", directory)
        output = self.command(
            "--plain",
            answers=["en", "vocabulary", "settings", "source", "oewn_predefined",
                     "size", "1", "save", "learn", "A short explanation of the word.",
                     "1", "", "home", "exit"],
        )

        manifest = profile.manifest(directory)
        result = profile.load_result(directory, manifest, "latest")
        self.assertEqual(result["question_source"], "oewn_predefined")
        self.assertEqual(result["data"]["version"], "en-oewn-predefined-2026-1")
        self.assertEqual(result["mode"], "explain")
        self.assertEqual(result["summary"]["total"], 1)
        self.assertIn("METHOD-JUST-CREATE-IT-ONE-BY-ONE", output)
        self.assertIn("136,018 static Explain items", output)

        public = self.base / "oewn-public.json"
        self.command("test", "start", "--interface", "json", "--method", "one-by-one",
                     "--mode", "explain", "--band", "unranked", "--count", 1,
                     "--output", public)
        prompt = profile.read(public)
        self.assertEqual(prompt["question_source"], "oewn_predefined")
        self.assertEqual(prompt["data"]["version"], "en-oewn-predefined-2026-1")
        self.assertEqual(prompt["mode"], "explain")
        self.assertTrue(prompt["questions"][0].get("prompt"))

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
            self.simulate_blind(pack, "1")
            self.command("drafts", "reveal", self.folder, "--slot", 1)
        profile.write(path, original)
        self.simulate_reviews(pack)
        path = self.folder / "check-2.json"
        check = profile.read(path)
        item = study.decisions(self.folder, pack)[0][0]
        next(row for row in check["checks"] if row["word"] == item["word"])["verdict"] = "hold"
        profile.write(path, check)
        admitted, statuses, *_ = study.decisions(self.folder, pack)
        self.assertEqual(statuses[item["id"]], "disagreement")
        self.assertNotIn(item, admitted)

    def simulate_blind(self, pack, slot, miss=False):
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

    def simulate_reviews(self, pack, miss=False):
        self.simulate_blind(pack, "1")
        with self.assertRaisesRegex(ValueError, "Complete all"):
            self.command("drafts", "reveal", self.folder, "--slot", 1)
        self.assertFalse(list(self.folder.glob("check-*.json")))
        self.assertFalse(list(self.folder.glob("locked-*.json")))
        self.simulate_blind(pack, "2", miss)
        self.simulate_check("1")
        self.assertFalse(study.decisions(self.folder, pack)[0])
        self.assertTrue((self.folder / "locked-2.json").exists())
        self.simulate_check("2")

    def simulate_check(self, slot):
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
        self.simulate_reviews(pack)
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
        self.simulate_reviews(pack, miss=True)
        admitted, _, missed, complete = study.decisions(self.folder, pack)
        self.assertTrue(complete)
        self.assertEqual(missed, 3)
        self.assertFalse(admitted)
        with self.assertRaisesRegex(ValueError, "blocked"):
            self.command("drafts", "pilot", self.folder, "--participant", 1)

    def test_simulated_short_pilots_and_inspection_threshold(self):
        pack = profile.read(Path(__file__).resolve().parents[1] / "DOCS/OFFLINE/MATCHED/drafts.json")
        items = [i for i in study.questions(pack) if i["origin"] in ("authored", "generated")]
        trials, rng = [], random.Random(42)
        for person in range(1, 138):
            sample = study.pilot_sample(items, person, trials, rng)[:10]
            self.assertEqual(len({i.get("family", i["id"]) for i in sample}), 10)
            for item in sample:
                trials.append(dict(id=item["id"], participant=person, hint=False, choice=0,
                                   reason="", other="", cue=""))
        counts = study.tally(trials)
        self.assertEqual(len(counts), 68)
        self.assertEqual(min(n["first"] for n in counts.values()), 20)
        self.assertLess(min(n["first"] for n in study.tally(trials[:-10]).values()), 20)
        first = items[0]
        pack = dict(pack, items=[first])
        statuses = {first["id"]: "review passed"}
        for wrong, ready in [(0, 0), (1, 0), (2, 1)]:
            answers = [row for row in trials if row["id"] == first["id"]]
            answers[wrong].update(choice=wrong, reason="synthetic")
            output = io.StringIO()
            with redirect_stdout(output):
                study.evidence_summary(pack, items, statuses, study.tally(answers))
            self.assertTrue(output.getvalue().strip().endswith(f"| 1 | {ready} | 0 |"))

    def test_review_resumes_and_locks_both_before_reveal(self):
        self.command("drafts", "generate", self.folder, "--method", "matched")
        batch = profile.read(self.folder / "drafts.json")
        path = self.folder / "blind-1.json"
        snapshot = Path(__file__).resolve().parents[1] / "DOCS/OFFLINE/MATCHED/drafts.json"
        self.assertEqual(batch, profile.read(snapshot))
        self.assertEqual(self.command("drafts", "report", self.folder),
                         snapshot.with_name("REVIEW.md").read_text(encoding="utf-8"))
        before = profile.read(path)
        for choice in ("ca", "-"):
            prompt = self.command("drafts", "review", path, "--plain", "--count", 1,
                                  answers=[choice, "first", "second", "third", ""])
            self.assertNotIn("Intended", prompt)
            self.assertNotIn("Hint", prompt)
        after = profile.read(path)
        self.assertEqual(after["questions"][0]["defensible"], ["a", "c"])
        self.assertEqual(after["questions"][1]["defensible"], [])
        self.assertEqual(after["questions"][2:], before["questions"][2:])
        self.simulate_blind(batch, "1")
        self.simulate_blind(batch, "2")
        self.command("drafts", "reveal", self.folder, "--slot", 1)
        path = self.folder / "blind-2.json"
        changed = profile.read(path)
        changed["questions"][0]["concerns"] = "late edit"
        profile.write(path, changed)
        with self.assertRaisesRegex(ValueError, "locked"):
            self.command("drafts", "reveal", self.folder, "--slot", 2)
        sheet = self.folder / "check-1.json"
        output = self.command("drafts", "review", sheet, "--plain", "--count", 1, answers=["2"])
        self.assertIn("Intended", output)
        self.assertEqual(profile.read(sheet)["checks"][0]["verdict"], "pass")
        self.assertFalse((self.base / "registry.json").exists())

    def test_disputed_member_pauses_all_rotations(self):
        self.command("drafts", "generate", self.folder, "--method", "matched")
        pack = profile.read(self.folder / "drafts.json")
        self.simulate_reviews(pack)
        item = pack["items"][0]
        path = self.folder / "trial-00000001.json"
        trial = dict(batch=study.fingerprint(pack), id=item["id"], participant=1,
                     choices=study.meanings(item), choice=1, hint=False,
                     reason="private", other="another answer", cue="")
        profile.write(path, trial)
        admitted, statuses, *_ = study.decisions(self.folder, pack)
        self.assertEqual(len(admitted), 65)
        self.assertEqual(statuses[item["id"]], "learner concern")
        self.assertEqual(list(statuses.values()).count("group paused"), 2)
        self.assertNotIn("private", self.command("drafts", "report", self.folder))
        profile.write(path, dict(trial, choice=-1))
        with self.assertRaisesRegex(ValueError, "observation"):
            study.decisions(self.folder, pack)

    def test_ungraded_pilot_and_report(self):
        self.command("drafts", "generate", self.folder, "--per-band", 2)
        pack = profile.read(self.folder / "drafts.json")
        self.simulate_reviews(pack)
        admitted = study.decisions(self.folder, pack)[0]
        self.assertTrue(admitted)
        self.assertEqual({i["origin"] for i in admitted}, {"authored", "generated"})
        self.assertFalse({i["id"] for i in admitted} & set(english.HOLDS))
        for participant, inputs in [(1, ["/hint", "1"]), (1, ["2"]), (2, ["4"])]:
            comment = "private concern" if participant == 2 else "No."
            self.command("drafts", "pilot", self.folder, "--participant", participant, "--count", 100,
                         "--plain", answers=[*inputs, "private explanation", comment, comment] * len(admitted))
        self.assertFalse(study.decisions(self.folder, pack)[0])
        with self.assertRaisesRegex(ValueError, "blocked"):
            self.command("drafts", "pilot", self.folder, "--participant", 3)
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


class TerminalInput(unittest.TestCase):
    # Windows asyncio uses a local socket pair for its own event loop.
    def test_screen_accepts_mouse_or_keyboard(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput

        # SGR press and release on the centered second option in the 80x40 dummy terminal.
        for events in ("\x1b[<0;26;21M\x1b[<0;26;21m\r", "2\r"):
            with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
                pipe.send_text(events + "\x03")
                self.assertEqual(terminal.screen("test", "Question?", {"a": "one", "b": "two"}),
                                 ("b", False))
