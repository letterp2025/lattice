import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from vocabulary_machine import explore, profile
from vocabulary_machine.explore_progress import Store
from vocabulary_machine.word_tree import Position


class ExploreProgressStatusTests(unittest.TestCase):
    def test_inline_test_keeps_graph_and_records_only_explicit_rating(self):
        tree = SimpleNamespace(pos=Position("forest", "a"), testing=False, trail=[], branches=[],
                               senses={"forest": ["a"]}, info="noun", definition="A wooded area",
                               visible_count=0, has_more=False)
        with tempfile.TemporaryDirectory() as folder, closing(Store(Path(folder))) as store, \
                create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            store.show(tree.pos)
            # Type graph shortcuts as text, reveal, cancel, then try again and rate.
            pipe.send_text("teTmq/D+ \r\x1b")
            pipe.send_text("eA grove of trees\r3q")
            self.assertEqual(explore.screen(tree, store), "q")
            self.assertTrue(tree.testing)
            status, row = store.status("forest", "a")
            self.assertEqual((status, row["test_count"], row["open_count"]), ("partly", 1, 1))
            self.assertIsNotNone(store.started)

    def test_test_mode_hides_both_definitions_and_keeps_topic_examples(self):
        link = SimpleNamespace(word="wood", sense="a", example="")
        tree = SimpleNamespace(pos=Position("forest", "a"), testing=True, trail=[],
                               senses={"forest": ["a"]}, info="noun", definition="A wooded area",
                               visible_count=1, branch=SimpleNamespace(links=[link]), has_more=False,
                               records={"a": {"definition": ["A wooded area"]}})
        with tempfile.TemporaryDirectory() as folder, closing(Store(Path(folder))) as store:
            store.show(tree.pos)
            for width in (58, 76):
                def render():
                    rows = explore.header_rows(tree, width, store) + explore.footer_rows(tree, width)
                    return "\n".join("".join(cell[1] for cell in row) for row in rows)

                tree.testing = False
                link.example = ""
                self.assertEqual(render().count(tree.definition), 2)
                self.assertNotIn("Missed", render())
                tree.testing = True
                self.assertNotIn(tree.definition, render())
                self.assertNotIn("Missed", render())
                link.example = "They walked through the wood."
                self.assertIn(link.example, render())

    def test_long_comparisons_fit_and_can_be_read_in_full(self):
        answer = "木" * 170
        rows, page = explore.comparison_rows(answer, "A wooded area", 58, 999)
        self.assertGreater(page, 0)
        self.assertEqual(len(rows), explore.FOOTER_ROWS)
        self.assertIn("A wooded area", str(rows))
        for row in rows:
            self.assertLessEqual(sum(explore.get_cwidth(cell[1]) for cell in row), 58)

    def test_direct_graph_reopens_profile_and_accumulates_only_active_word_time(self):
        forest = SimpleNamespace(word="forest", sense="a")
        tree = SimpleNamespace(pos=forest)
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(profile, "registry", return_value=Path(folder) / "registry.json"), \
                patch.object(explore, "WordTree", return_value=tree), \
                patch.object(explore, "text_menu") as menu, \
                patch("vocabulary_machine.explore_progress.monotonic") as clock:
            root = profile.activate(Path(folder) / "learner", create=True)

            def visit(_, store):
                clock.return_value = 15
                store.checkpoint()
                with closing(Store(root)) as reader:
                    self.assertEqual(reader.exposure_status("forest")[1]["seconds_viewed"], 5)
                store.show(SimpleNamespace(word="forest", sense="b"))
                clock.return_value = 18
                store.show(SimpleNamespace(word="tree", sense="c"))
                clock.return_value = 30
                store.show(forest)
                clock.return_value = 32
                return "q"

            clock.return_value = 10
            menu.side_effect = visit
            explore.explore(plain=True)

            def revisit(_, store):
                clock.return_value = 105
                self.assertIn("Total 15s", explore.status_line(store, "forest", "b"))
                self.assertIn("Total 12s", explore.status_line(store, "tree", "c"))
                return "q"

            clock.return_value = 100
            menu.side_effect = revisit
            explore.explore(plain=True)
            with closing(Store(root)) as reader:
                self.assertEqual(reader.exposure_status("forest")[1]["seconds_viewed"], 15)
            with closing(Store(Path(folder) / "other")) as other:
                self.assertEqual(other.exposure_status("forest"), ("new", None))

    def test_status_is_derived_from_open_and_sense_rating_records(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = Store(root)
            try:
                self.assertEqual(store.exposure_status("forest"), ("new", None))
                self.assertEqual(store.status("forest", "sense-a"), ("new", None))

                with patch("vocabulary_machine.explore_progress.monotonic", side_effect=[10.0, 17.5]):
                    store.show(SimpleNamespace(word="forest", sense="sense-a"))
                    store.pause()
                self.assertEqual(store.exposure_status("forest")[0], "seen")
                opened_status, opened_row = store.status("forest", "sense-a")
                self.assertEqual(opened_status, "explored")
                self.assertEqual(opened_row["open_count"], 1)
                self.assertEqual(opened_row["seconds_viewed"], 7.5)
                self.assertIsNone(opened_row["last_rating"])

                # Opening a spelling does not rate every meaning it contains.
                self.assertEqual(store.status("forest", "sense-b")[0], "explored")

                # A completed self-rating applies only to the selected sense.
                store.rate("forest", "sense-a", "partly")
                self.assertEqual(store.exposure_status("forest")[0], "seen")
                self.assertEqual(store.status("forest", "sense-a")[0], "partly")
                self.assertEqual(store.status("forest", "sense-b")[0], "explored")

                reopened = Store(root)
                try:
                    self.assertEqual(reopened.exposure_status("forest")[0], "seen")
                    self.assertEqual(reopened.status("forest", "sense-a")[1]["seconds_viewed"], 7.5)
                    self.assertEqual(reopened.status("forest", "sense-a")[0], "partly")
                    self.assertEqual(reopened.status("forest", "sense-b")[0], "explored")
                finally:
                    reopened.close()
            finally:
                store.close()


if __name__ == "__main__":
    unittest.main()
