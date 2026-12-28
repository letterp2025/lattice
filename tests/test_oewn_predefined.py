import unittest
import hashlib
from dataclasses import replace
from pathlib import Path

from vocabulary_machine import packs, vocabulary


class OewnPredefinedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full_pack, cls.ranks = packs.load_oewn_predefined()

    def test_static_bank_covers_all_oewn_word_pos_records(self):
        items = self.full_pack["items"]
        self.assertEqual(len(items), 136018)
        self.assertEqual(sum("choose" in item["answer_formats"] for item in items), 1041)
        self.assertEqual(sum(item["band"] == "unranked" for item in items), 89496)
        archive = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
        expected_hash = hashlib.sha256(Path(archive).read_bytes()).hexdigest()
        self.assertEqual(self.full_pack["source_archive_sha256"], expected_hash)

    def test_authored_hood_item_targets_the_neighborhood_sense(self):
        item = next(item for item in self.full_pack["items"] if item["id"] == "oewn-hood-neighborhood")
        self.assertEqual(item["word"], "'hood")
        self.assertEqual(item["sense"], "08242255-n")
        self.assertEqual(item["review_status"], "reviewed")
        self.assertEqual(len(item["distractors"]), 2)
        self.assertEqual(item["answer_formats"], ["choose", "explain"])

    def test_explain_session_samples_from_complete_bank(self):
        settings = replace(vocabulary.Settings(), source="oewn_predefined", schedule=False, count=1)
        run, preview = vocabulary.prepare(
            {"language": "en", "items": []}, settings, {}, None, None, None,
            (self.full_pack, self.ranks),
        )

        self.assertEqual(run["question_source"], "oewn_predefined")
        self.assertEqual(len(run["questions"]), 1)
        self.assertIn("Predefined Explain data covers all OEWN word/POS records", preview)
        self.assertIn("prompt", run["questions"][0])

    def test_multiple_choice_samples_only_prepared_items(self):
        settings = replace(vocabulary.Settings(), source="oewn_predefined", answer="choose",
                           schedule=False, count=1, band="1")
        run, preview = vocabulary.prepare(
            {"language": "en", "items": []}, settings, {}, None, None, None,
            (self.full_pack, self.ranks),
        )

        self.assertEqual(run["mode"], "choose")
        self.assertEqual(len(run["questions"]), 1)
        self.assertIn("Multiple-choice-ready words: 1,041", preview)
        self.assertIn("choices", run["questions"][0])


if __name__ == "__main__":
    unittest.main()
