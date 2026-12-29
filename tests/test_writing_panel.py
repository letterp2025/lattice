import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from vocabulary_machine import profile, writing
from vocabulary_machine.course_catalog import installed
from vocabulary_machine.explore_progress import Store
from vocabulary_machine.user_record_panel import UserRecordPanel
from vocabulary_machine.word_tree import Position
from vocabulary_machine.writing_panel import WritingPanel


class WritingPanelTests(unittest.TestCase):
    def test_search_includes_hidden_words_and_restores_the_previous_filter(self):
        forms = [{"form": word} for word in ("sand", "and", "the", "don't", "theory")]
        view = writing.WritingWords({"forms": forms})
        self.assertEqual(view.forms, [forms[0], forms[-1]])
        view.find("AND")
        self.assertEqual(view.forms, [forms[1], forms[0]])
        view.toggle()
        self.assertEqual(view.forms, [forms[0], forms[-1]])
        view.toggle()
        view.find("Don’t")
        self.assertEqual(view.forms, [forms[3]])
        view.toggle()
        self.assertEqual(view.forms, forms)
        self.assertEqual(writing.WritingWords({"forms": forms[1:3]}).forms, forms[1:3])

    def test_only_latest_snapshot_in_requested_profile_and_no_visits_from_browsing(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            with patch.object(profile, "registry", return_value=base / "registry.json"):
                root = profile.activate(base / "one", create=True)
                other = profile.activate(base / "two", create=True)
            activity = installed()["english"].modules["vocabulary"].activities["writing"]
            journal = base / "journal"
            journal.mkdir()
            path = journal / "sample.md"
            with patch.object(writing, "_progress"):
                path.write_text("mountain", encoding="utf-8")
                first = writing._analyze(root, activity, journal)
                path.write_text("# The soil and soil zzzzz", encoding="utf-8")
                last = writing._analyze(root, activity, journal)
            path.unlink()
            self.assertIsNone(writing.latest_writing(other))
            tree = SimpleNamespace(pos=Position("forest", "a"), senses={"soil": ["b"]})
            with closing(Store(root)) as store:
                store.show(tree.pos)
                panel = WritingPanel(store, UserRecordPanel(store))
                self.assertIsNone(store.started)
                self.assertEqual(panel.total, 2)
                rows = panel.rows(tree, 56, 4)
                self.assertEqual(rows[1][-1][-1], ("record", "soil"))
                self.assertIn("No entry", rows[2][-1][1])
                panel.move("end")
                self.assertFalse(panel.act("enter", tree, None))
                panel.act("f", tree, None)
                self.assertEqual(panel.view.forms, last["forms"])
                self.assertEqual(panel.cursor, 0)
                panel.close(tree)
                self.assertIsNotNone(store.started)
                self.assertEqual(store.word_count(), 1)
            with profile.lock(root):
                profile.commit(root, last, delete=True)
            self.assertEqual(writing.latest_writing(root), first)
