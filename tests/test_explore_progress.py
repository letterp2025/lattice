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
    def test_word_controls_and_branch_panels_fit_without_spacer_rows(self):
        link = SimpleNamespace(word="vegetation")
        branch = SimpleNamespace(is_topic=False, conversational_label="Category", links=[link])
        tree = SimpleNamespace(pos=Position("forest", "a"), trail=[], senses={"forest": ["a"]},
                               info="noun", definition="The trees in a wooded area",
                               branches=[branch], visible_count=1, has_more=False)
        with tempfile.TemporaryDirectory() as folder, closing(Store(Path(folder))) as store:
            store.show(tree.pos)
            for columns, height in ((60, 16), (104, 34), (100, 44)):
                for tree.testing, size in ((False, 1), (True, 2)):
                    top = explore.graph_rows("header", tree, store, columns, height, size)
                    controls = explore.control_rows(tree, min(columns - 2, 76))
                    body = explore.graph_rows("body", tree, store, columns, height, size)
                    self.assertEqual(len(controls), size)
                    border = next(i for i, row in enumerate(top) if row[0][1].startswith("╭"))
                    self.assertIn("enter", [a for row in top[:border] for _, _, a in row])
                    self.assertNotIn("enter", [a for row in controls + body for _, _, a in row])
                    self.assertTrue(all(controls))
                    self.assertEqual(len(top + controls + body), height)
                    self.assertTrue(top[-1][0][1].startswith("╰"))
                    self.assertTrue(body[0][0][1].startswith("╭"))
                    self.assertIn(("open", 0, 0), [a for row in body for _, _, a in row])
                    for row in top + controls + body:
                        self.assertLessEqual(sum(explore.get_cwidth(s) for _, s, _ in row), columns)

    def test_test_button_is_pinned_beside_optional_history(self):
        tree = SimpleNamespace(testing=False, visible_count=0, has_more=False)
        for width in (58, 76):
            button = explore.control_rows(tree, width)[0][0]
            self.assertEqual(button[1:], ("[ T Start test ]", "test"))
            self.assertNotIn("bg:", button[0])
            for count in (1, 123456):
                rows = explore.control_rows(tree, width, {"word_checks": count})
                self.assertEqual(rows[0][0], button)
                self.assertEqual(rows[0][-1][2], "history")
                self.assertLessEqual(sum(explore.get_cwidth(text) for _, text, _ in rows[0]), width)
                self.assertNotIn("test", [action for row in explore.navigation_rows(tree)
                                          for _, _, action in row])
            tree.testing = True
            tree.pos = Position("forest", "a")
            exit_button = explore.control_rows(tree, width)[0][0]
            self.assertIn("T Exit test", exit_button[1])
            self.assertEqual(len(exit_button[1]), len(button[1]))
            tree.testing = False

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
            attempts, _ = store.history("forest")
            self.assertEqual([a["explanation"] for a in attempts], ["A grove of trees"])
            controls = str(explore.control_rows(tree, 58, row))
            self.assertIn("Saved rating", controls)
            self.assertIn("Try again", controls)
            self.assertNotIn("Click or press E", controls)

    def test_repeated_answers_and_ratings_survive_restart_across_meanings(self):
        tree = SimpleNamespace(pos=Position("forest", "a"), senses={"forest": ["a", "b"]})
        with tempfile.TemporaryDirectory() as folder:
            with closing(Store(Path(folder))) as store:
                store.show(tree.pos)
                store.rate("forest", "a", "missed", "A meadow")
                store.rate("forest", "b", "partly", "A wooded place")
                store.rate("forest", "a", "got_it", "Trees growing together")
            with closing(Store(Path(folder))) as store:
                attempts, _ = store.history("forest")
                self.assertEqual([(a["sense_id"], a["rating"], a["explanation"]) for a in attempts],
                                 [("a", "got_it", "Trees growing together"),
                                  ("b", "partly", "A wooded place"), ("a", "missed", "A meadow")])
                self.assertTrue(all(a["tested_at"] for a in attempts))
                self.assertFalse(store.history("tree")[0])
                _, row = store.status("forest", "a")
                self.assertEqual((row["word_checks"], row["test_count"]), (3, 2))
                self.assertIn("Meaning 2/2", str(explore.history_entries(tree, store)))

    def test_previous_summary_is_preserved_without_inventing_previous_answers(self):
        tree = SimpleNamespace(pos=Position("forest", "a"), senses={"forest": ["a"]})
        with tempfile.TemporaryDirectory() as folder:
            with closing(Store(Path(folder))) as store:
                store.show(tree.pos)
                with store.db:
                    store.db.execute("DROP TABLE attempts")
                    store.db.execute("""INSERT INTO meanings
                        (spelling, sense_id, test_count, last_rating, partly_count)
                        VALUES ('forest', 'a', 2, 'partly', 2)""")
            with closing(Store(Path(folder))) as store:
                store.rate("forest", "a", "got_it", "A stand of trees")
                history = str(explore.history_entries(tree, store))
                self.assertIn("without saved answers: 2", history)
                self.assertIn("Partly 2", history)
                self.assertIn("A stand of trees", history)
                self.assertEqual(store.status("forest", "a")[1]["test_count"], 3)

    def test_graph_controls_omits_link_previews_and_all_in_both_modes(self):
        link = SimpleNamespace(word="wood", sense="a", example="")
        tree = SimpleNamespace(pos=Position("forest", "a"), testing=True, trail=[],
                               senses={"forest": ["a"]}, info="noun", definition="A wooded area",
                               visible_count=1, branch=SimpleNamespace(links=[link]), has_more=False,
                               records={"a": {"definition": ["A wooded area"]}})
        with tempfile.TemporaryDirectory() as folder, closing(Store(Path(folder))) as store:
            store.show(tree.pos)
            for width in (58, 76):
                def render():
                    rows = (explore.header_rows(tree, width, store) + explore.control_rows(tree, width)
                            + explore.navigation_rows(tree))
                    self.assertEqual([action for _, _, action in rows[-2]],
                                     ["up", "down", "left", "right", "enter"])
                    self.assertNotIn("all", [action for _, _, action in rows[-1]])
                    return "\n".join("".join(cell[1] for cell in row) for row in rows)

                tree.testing = False
                link.example = ""
                header = explore.header_rows(tree, width, store)
                self.assertEqual(len(header), explore.HEADER_ROWS)
                self.assertEqual(header[2], [])
                self.assertEqual(header[-3:], [[], [(explore.TEXT, tree.definition, "d")], []])
                self.assertEqual(header[3][1][1].strip(), "forest")
                for row in header[3:6]:
                    self.assertEqual(row[0][0], explore.STATUS_STYLES["explored"])
                    self.assertIn("▀", row[0][1])
                self.assertEqual(render().count(tree.definition), 1)
                link.example = "They walked through the wood."
                self.assertNotIn(link.example, render())
                self.assertNotIn("Missed", render())
                tree.testing = True
                self.assertEqual(explore.header_rows(tree, width, store)[-3:], [[], [], []])
                self.assertNotIn(tree.definition, render())
                self.assertNotIn("Missed", render())
                self.assertNotIn(link.example, render())

    def test_headword_spacing_and_fallback_across_terminal_sizes(self):
        with tempfile.TemporaryDirectory() as folder, closing(Store(Path(folder))) as store:
            for word in ("forest", "café", "a very long dictionary phrase"):
                tree = SimpleNamespace(pos=Position(word, "a"), testing=False, trail=[],
                                       senses={word: ["a"]}, info="noun  ·  1/1", definition="Example")
                store.show(tree.pos)
                for height in (16, 17, 18, 19, 34):
                    top = explore.header_height(height)
                    rows = explore.header_rows(tree, 58, store, top)
                    self.assertEqual(len(rows), top)
                    self.assertGreaterEqual(height - top - explore.CONTROL_ROWS, 2)
                    self.assertEqual(rows[1 if height == 16 else 2], [])
                    for row in rows:
                        self.assertLessEqual(sum(explore.get_cwidth(text) for _, text, _ in row), 58)
                    if height >= 19:
                        self.assertIn(word, str(rows[3]))

    def test_long_comparisons_fit_and_can_be_read_in_full(self):
        answer = "木" * 170
        rows, page = explore.comparison_rows(answer, "A wooded area", 58, 999)
        self.assertGreater(page, 0)
        self.assertEqual(len(rows), explore.COMPARISON_ROWS)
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
                store.rate("forest", "sense-a", "partly", "A group of trees.")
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
