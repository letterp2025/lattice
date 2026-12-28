"""Reproduce the contrast experiments without using profiles or learner data."""

import itertools
import random
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

from vocabulary_machine import contrasts, packs, profile, session, study


class ContrastChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = dict(packs.synsets())
        cls.pack, cls.ranks = packs.load()
        cls.catalog = contrasts.catalog(cls.db, cls.ranks, True)
        cls.matched = contrasts.catalog(cls.db, cls.ranks, True, matched=True)
        cls.baseline = profile.read(Path(__file__).resolve().parents[1] / "DOCS/OFFLINE/drafts.json")

    def test_distinct_targets_and_challenge_groups(self):
        _, options, rejected, rows = self.catalog
        dev = contrasts.catalog(self.db, self.ranks, False)[3]
        old = {i["word"] for i in self.baseline["items"] + self.pack["items"] + dev}
        self.assertFalse(old.intersection(i["word"] for i in rows))
        self.assertEqual(len(rows), 94)
        self.assertEqual(sum(map(len, options.values())), 44)
        self.assertEqual(Counter(reason for reason, _ in rejected),
                         {"editorial hold": 1, "overlapping values": 3, "headword cue": 9,
                          "uneven wording cue": 1})
        transfer = contrasts.catalog(self.db, self.ranks, True, transfer_only=True)
        self.assertEqual({t for t, v in transfer[1].items() if v},
                         {"rules", "time order", "surface curvature", "word parts", "map readings"})

    def test_cues_and_bad_inputs(self):
        for word, definition in [("kneel", "rest on both knees"), ("afternoon", "after noon"),
                                 ("weekly", "once every week")]:
            self.assertTrue(contrasts.gives_away(word, definition))
        self.assertFalse(contrasts.gives_away("car", "carries people"))
        group = next(g for g in profile.read(contrasts.LIBRARY)["groups"] if g["topic"] == "rules")
        rows = self.catalog[1]["rules"][0]
        for change, reason in [({"sense": "invalid"}, "unverified sense"),
                               ({"context": ""}, "missing example"),
                               ({"value": rows[0]["value"]}, "overlapping values"),
                               ({"meaning": "the rules give a choice"}, "uneven wording cue")]:
            with self.subTest(change=change):
                trio = [rows[0], {**rows[1], **change}, rows[2]]
                self.assertEqual(contrasts.issue(self.db, group, trio), reason)
        self.assertEqual(contrasts.issue(self.db, dict(group, hint=""), rows),
                         "missing distinction or hint")

    def test_every_eligible_rotation_and_order(self):
        self.check_orders(self.catalog)
        self.check_orders(self.matched)

    def check_orders(self, catalog):
        checks = 0
        for groups in catalog[1].values():
            for triple in groups:
                for item in triple:
                    self.assertIn(item["word"], self.db[item["sense"]]["members"])
                    for alt, evidence in zip(item["distractors"], item["evidence"], strict=True):
                        other = next(i for i in triple if i["meaning"] == alt)
                        self.assertEqual(other["sense"], evidence["sense"])
                        self.assertNotEqual(item["value"], evidence["contrast"])
                    for order in itertools.permutations(study.meanings(item)):
                        with patch("random.shuffle", lambda seq: seq.__setitem__(slice(None), order)):
                            run = session.create(self.pack, [item], "choose", "human", None)
                        public = session.public(run)["questions"][0]
                        self.assertEqual(set(public), {"id", "word", "pos", "context", "choices"})
                        self.assertEqual(list(public["choices"].values()), [*order, "Not sure"])
                        for code, text in public["choices"].items():
                            expected = ("not_sure" if code == "not_sure" else
                                        "correct" if text == item["meaning"] else "incorrect")
                            record = session.finish(run, {"q1": code}, {}, set())
                            self.assertEqual(record["responses"][0]["outcome"], expected)
                            checks += 1
        self.assertEqual(checks, 3168)

    def test_matched_contexts_and_sampling(self):
        _, groups, rejected, rows = self.matched
        self.assertEqual(len(rows), 109)
        self.assertEqual(Counter(reason for reason, _ in rejected),
                         {"headword cue": 9, "editorial hold": 8, "overlapping values": 2})
        old = contrasts.select(self.catalog[1], random.Random(42), 12)
        self.assertEqual(len(contrasts.masked_prompts(old)), 60)
        for candidates in groups.values():
            for triple in candidates:
                contrasts.check_balance(triple)
        travel = groups["travel"][0]
        for changed in [dict(travel[0], context="The ducks can swim across the pond."),
                        dict(travel[0], hint="Picture a pond.")]:
            with self.assertRaisesRegex(ValueError, "masked"):
                contrasts.check_balance([changed, *travel[1:]])
        samples = set()
        for seed in range(100):
            items = contrasts.select(groups, random.Random(seed), 12)
            self.assertEqual(Counter(i["band"] for i in items), dict.fromkeys("12345", 12))
            self.assertEqual(len(contrasts.masked_prompts(items)), 20)
            contrasts.check_balance(items)
            samples.add(frozenset(i["word"] for i in items))
        self.assertEqual((len(samples), len(set().union(*samples))), (100, 96))
        self.assertFalse(set().union(*samples) & {
            i["word"] for i in self.baseline["items"] + self.pack["items"]})

    def test_100_seeds(self):
        lists, words, hits = set(), set(), Counter()
        for seed in range(100):
            items = contrasts.select(self.catalog[1], random.Random(seed), 12)
            self.assertEqual(Counter(i["band"] for i in items), dict.fromkeys("12345", 12))
            names = frozenset(i["word"] for i in items)
            self.assertEqual(len(names), 60)
            lists.add(names)
            words.update(names)
            by_choices = defaultdict(list)
            for item in items:
                by_choices[frozenset(study.meanings(item))].append(item["meaning"])
            self.assertEqual(len(by_choices), 20)
            for options, keys in by_choices.items():
                self.assertCountEqual(options, keys)
            middle, distinct = study.length_check(items)
            self.assertEqual(middle * 3, distinct)
            hits[middle] += 1
        self.assertEqual((len(lists), len(words)), (98, 79))
        self.assertEqual(hits, {12: 1, 13: 10, 14: 41, 15: 41, 16: 7})

    def test_length_neighbours(self):
        # Same eligible inventory. Let every target choose its own closest pair.
        best = {}
        for groups in self.catalog[1].values():
            for triple in groups:
                for item in triple:
                    distance = sum(abs(len(item["meaning"]) - len(d)) for d in item["distractors"])
                    word = item["word"]
                    if word not in best or distance < best[word][0]:
                        best[word] = distance, item
        self.assertEqual(len(best), 80)
        self.assertEqual(study.length_check([item for _, item in best.values()]), (18, 52))

    def test_small_caps_preserve_complete_groups(self):
        for cap in (1, 2, 4, 10):
            items = contrasts.select(self.catalog[1], random.Random(7), cap)
            self.assertTrue(all(n <= cap for n in Counter(i["band"] for i in items).values()))
            self.assertTrue(all(n == 3 for n in Counter(i["family"] for i in items).values()))
