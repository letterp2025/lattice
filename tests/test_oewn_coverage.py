import unittest

from vocabulary_machine.oewn_coverage import summarize


def source(word, pos, sense):
    return {
        "word": word,
        "source_pos": "a" if pos == "adjective" else "n",
        "pos": pos,
        "senses": {sense},
    }


def question(item_id, word, pos, sense):
    return {
        "id": item_id,
        "word": word,
        "pos": pos,
        "sense": sense,
        "context": f"A sentence using {word}.",
        "hint": "Think about the word's meaning.",
        "meaning": "the reference meaning",
        "distractors": ["another meaning", "a different meaning"],
    }


class OewnCoverageTests(unittest.TestCase):
    def setUp(self):
        self.inventory = {
            ("eager", "a"): source("eager", "adjective", "s1"),
            ("zebra", "n"): source("zebra", "noun", "s2"),
        }

    def test_reports_covered_and_remaining_items(self):
        data = [("batch.json", False, question("eager-1", "eager", "adjective", "s1"))]
        report = summarize(self.inventory, data, {"eager": 1})

        self.assertEqual(report["total"], 2)
        self.assertEqual(report["covered"], 1)
        self.assertEqual(report["remaining"], 1)
        self.assertAlmostEqual(report["covered_pct"], 50.0)
        self.assertEqual(report["groups"]["1"]["covered"], 1)
        self.assertEqual(report["groups"]["unranked"]["remaining"], 1)

    def test_wrong_source_sense_is_invalid_and_does_not_cover(self):
        item = question("eager-wrong", "eager", "adjective", "not-oewn-sense")
        report = summarize(self.inventory, [("batch.json", False, item)], {})

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["remaining"], 2)
        self.assertEqual(report["invalid_reasons"]["no exact OEWN word/POS/sense match"], 1)

    def test_draft_items_do_not_count_as_covered(self):
        item = question("eager-draft", "eager", "adjective", "s1")
        item["draft"] = True
        report = summarize(self.inventory, [("batch.json", False, item)], {})

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["draft_items"], 1)

    def test_incomplete_choices_do_not_count_as_covered(self):
        item = question("eager-incomplete", "eager", "adjective", "s1")
        item["distractors"] = ["same meaning", "same meaning"]
        report = summarize(self.inventory, [("batch.json", False, item)], {})

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["invalid_reasons"]["incomplete question data"], 1)

    def test_choices_that_only_differ_by_case_or_spacing_are_not_distinct(self):
        item = question("eager-incomplete", "eager", "adjective", "s1")
        item["distractors"] = ["Another meaning", "  another   meaning "]
        report = summarize(self.inventory, [("batch.json", False, item)], {})

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["invalid_reasons"]["incomplete question data"], 1)

    def test_explain_only_item_does_not_count_as_multiple_choice_coverage(self):
        item = question("eager-explain", "eager", "adjective", "s1")
        item.pop("distractors")
        item["answer_formats"] = ["explain"]
        report = summarize(self.inventory, [("batch.json", False, item)], {})

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["data_covered"], 1)
        self.assertEqual(report["choice_ready"], 0)

    def test_duplicate_source_items_do_not_count_as_ready(self):
        first = question("eager-1", "eager", "adjective", "s1")
        second = question("eager-2", "eager", "adjective", "s1")
        report = summarize(
            self.inventory,
            [("batch.json", False, first), ("batch.json", False, second)],
            {},
        )

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["duplicate_source_items"], 1)
        self.assertEqual(report["remaining"], 2)

    def test_duplicate_item_ids_do_not_count_as_ready(self):
        first = question("same-id", "eager", "adjective", "s1")
        second = question("same-id", "zebra", "noun", "s2")
        report = summarize(
            self.inventory,
            [("batch.json", False, first), ("batch.json", False, second)],
            {},
        )

        self.assertEqual(report["covered"], 0)
        self.assertEqual(report["duplicate_item_ids"], 1)

    def test_review_count_requires_explicit_metadata(self):
        item = question("eager-1", "eager", "adjective", "s1")
        report = summarize(self.inventory, [("batch.json", False, item)], {})
        self.assertEqual(report["covered"], 1)
        self.assertEqual(report["reviewed_choice_ready"], 0)

        item["reviewed"] = True
        report = summarize(self.inventory, [("batch.json", False, item)], {})
        self.assertEqual(report["reviewed_choice_ready"], 1)


if __name__ == "__main__":
    unittest.main()
