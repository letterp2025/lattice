"""Browse and reopen words from the active profile's Explore history."""

from datetime import datetime

from prompt_toolkit.utils import get_cwidth

from . import terminal
from .explore_progress import duration
from .graph_ui import FOCUS, GROUP, LABEL, MUTED, TEXT, clip, panel


def _date(stamp):
    return datetime.fromisoformat(stamp).astimezone().date().isoformat()


class UserRecordPanel:
    panel_name = "User Record"

    def __init__(self, progress):
        self.progress = progress
        self.resume_timer = progress.started is not None
        progress.pause()
        self.offset = 0
        self.cursor = 0
        self.words = []
        self.size = 1
        self.total = 0

    def close(self, tree):
        if self.resume_timer:
            self.progress.show(tree.pos)

    def navigation(self):
        return [(LABEL, "↑", "up"), (LABEL, "↓ Select  ", "down"),
                (LABEL, "PgUp ", "pageup"), (LABEL, "PgDn  ", "pagedown"),
                (LABEL, "Enter Open", "enter")]

    def shortcuts(self):
        return [(LABEL, "Home ", "home"), (LABEL, "End   ", "end"),
                (LABEL, "Esc Word   ", "escape"), (LABEL, "Q Close", "q")]

    def _keep_visible(self):
        last = max(0, self.total - self.size)
        self.cursor = max(0, min(self.cursor, self.total - 1))
        self.offset = min(last, self.cursor, max(0, self.offset, self.cursor - self.size + 1))

    def move(self, action):
        steps = {"up": -1, "down": 1, "left": -self.size, "right": self.size,
                 "pageup": -self.size, "pagedown": self.size,
                 "wheel-up": -1, "wheel-down": 1,
                 "home": -self.total, "end": self.total}
        step = steps.get(action, 0)
        self.cursor += step
        if action not in ("up", "down"):
            self.offset += step
        self._keep_visible()

    def act(self, action, tree, canvas):
        """Return to the map only when the selected spelling can be opened."""
        if action == "enter" and self.total:
            index = self.cursor - self.rendered_offset
            if 0 <= index < len(self.words):
                word = self.words[index]
            else:
                # A page key and Enter may arrive together before the next draw.
                rows = self.progress.word_records(self.cursor, 1)
                if not rows:
                    return False
                word = rows[0]["spelling"]
        elif isinstance(action, tuple) and action[0] == "record":
            word = action[1]
        else:
            self.move(action)
            return False
        if not tree.senses.get(word):
            return False
        if word != tree.pos.word:
            canvas.open_link(tree, tree.default_link(word))
        canvas.sync(tree, reset=True)
        self.progress.show(tree.pos)
        return True

    def rows(self, width, size):
        progress = self.progress
        self.total = progress.word_count()
        self.size = max(1, size)
        self._keep_visible()
        self.rendered_offset = self.offset
        self.words = []
        if not self.total:
            return [[(MUTED, "No words opened yet.", None)]]
        records = progress.word_records(self.offset, self.size)
        show_first = width >= 70
        columns = [("Opens", 7), ("Time", 13), ("Checks", 8)]
        if show_first:
            columns.append(("First seen", 12))
        columns.append(("Last seen", 12))
        space = width - sum(length for _, length in columns)

        def line(word, values, style, action=None):
            word = clip(word, space)
            cells = [(style, word + " " * (space - get_cwidth(word)), action)]
            for value, (_, length) in zip(values, columns):
                cells.append((LABEL if style == LABEL else MUTED,
                              clip(str(value), length - 1).rjust(length), None))
            return cells

        rows = [line("Word", [name for name, _ in columns], LABEL)]
        for index, record in enumerate(records, self.offset):
            values = [record["open_count"], duration(record["seconds_viewed"]), record["word_checks"]]
            if show_first:
                values.append(_date(record["first_opened"]))
            values.append(_date(record["last_opened"]))
            word = record["spelling"]
            self.words.append(word)
            style = FOCUS if index == self.cursor else GROUP if word == progress.current else TEXT
            rows.append(line(word, values, style, ("record", word)))
        return rows

    def render(self, tree, progress, width, height):
        if height < 2:
            return [[(MUTED, self.panel_name, None)]] if height == 1 else []
        rows = self.rows(width - 4, height - (3 if height >= 4 else 1))
        end = min(self.total, self.offset + self.size)
        caption = [(GROUP, f" Recently opened  {self.offset + 1}–{end} of {self.total} ", None)]
        return panel(rows, width - 4, height, top=caption if self.total else ())

    def plain(self, tree, canvas):
        while True:
            rows = self.rows(76, 10)
            lines = ["".join(text for _, text, _ in row) for row in rows]
            choices = {f"word-{i}": line for i, line in enumerate(lines[1:])}
            if self.offset:
                choices["pageup"] = "Previous"
            if self.offset + self.size < self.total:
                choices["pagedown"] = "Next"
            choices["back"] = canvas.panel_name
            move = terminal.menu(self.panel_name, "     " + lines[0], choices, True)
            if move == "back":
                self.close(tree)
                return
            if move.startswith("word-"):
                move = ("record", self.words[int(move.removeprefix("word-"))])
            if self.act(move, tree, canvas):
                return
