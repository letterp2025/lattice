"""Fixed development cases. Evaluation words come from a separate partition."""
import random
import unittest

from vocabulary_machine import packs
from vocabulary_machine.english import wording, context_issue, pair_issue, choose


class EnglishCases(unittest.TestCase):
    def test_phrases(self):
        cases = [
            ("keen to do something", "strongly wanting to do something", "meaning overlap"),
            ("keen to do something", "ready to do something out of duty", None),
            ("having little width", "having little length", None),
            ("having little width", " HAVING   little width!", "duplicate"),
            ("a high wall", "a high wall made of stone", "meaning overlap"),
            ("a fast trip", "a quick journey", "meaning overlap"),
            ("a blue line", "a broad expanse of water covering most of the earth", "length cue"),
        ]
        for left, right, expected in cases:
            with self.subTest(right=right):
                self.assertEqual(wording(left, right), expected)

    def test_context(self):
        self.assertEqual(context_issue("light", ""), "missing example")
        self.assertEqual(context_issue("light", "The bag was light"), "weak context")
        self.assertIsNone(context_issue("light", "She could lift the light bag with one finger"))
        self.assertEqual(context_issue("light", "They watched the lightning strike twice"), "missing target")
        db = {"1-n": {"definition": ["a route across a gap"],
                      "example": ["We walked over the bridge before dawn"]}}
        ranks = dict.fromkeys("a route across gap".split(), 1)
        item, reason = choose(db, {}, ranks, "1-n", "bridge", random.Random(42), {}, {})
        self.assertIsNone(item)
        self.assertEqual(reason, "too few alternatives")

    def test_dictionary_links(self):
        db = dict(packs.synsets())
        def sense(word, meaning):
            return next(k for k, e in db.items() if word in e["members"]
                        and meaning in e["definition"][0])
        bridge = "02901994-n"
        animal = sense("animal", "organism")
        self.assertEqual(pair_issue(db, bridge, animal), "unrelated")
        self.assertEqual(pair_issue(db, bridge, bridge), "shared sense or lemma")
        other = next(k for k,e in db.items() if k != bridge and "bridge" in e["members"])
        self.assertEqual(pair_issue(db, bridge, other), "shared sense or lemma")
        self.assertEqual(pair_issue(db, bridge, db[bridge]["hypernym"][0]), "broader or narrower")
        self.assertEqual(pair_issue(db, bridge, "00814485-a"), "part of speech")
