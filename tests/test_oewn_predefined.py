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
        self.assertEqual(sum("choose" in item["answer_formats"] for item in items), 40)
        self.assertEqual(sum(item["band"] == "unranked" for item in items), 89496)
        archive = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
        expected_hash = hashlib.sha256(Path(archive).read_bytes()).hexdigest()
        self.assertEqual(self.full_pack["source_archive_sha256"], expected_hash)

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
        self.assertIn("Multiple-choice-ready words: 40", preview)
        self.assertIn("choices", run["questions"][0])


if __name__ == "__main__":
    unittest.main()
