"""Read-only, spelling-wide Explore history for the active profile."""

from datetime import datetime

from prompt_toolkit.utils import get_cwidth

from . import terminal
from .explore_progress import duration
from .graph_ui import GROUP, LABEL, MUTED, TEXT, clip, panel


def _date(stamp):
    return datetime.fromisoformat(stamp).astimezone().date().isoformat()


class UserRecordPanel:
    panel_name = "User Record"

    def __init__(self, progress):
        self.progress = progress
        self.resume_timer = progress.started is not None
        progress.pause()
        self.offset = 0
        self.size = 1
        self.total = 0

    def close(self, tree):
        if self.resume_timer:
            self.progress.show(tree.pos)

    def navigation(self):
        return [(LABEL, "↑ ", "up"), (LABEL, "↓ Scroll   ", "down"),
                (LABEL, "PgUp ", "pageup"), (LABEL, "PgDn Page", "pagedown")]

    def shortcuts(self):
        return [(LABEL, "Home ", "home"), (LABEL, "End   ", "end"),
                (LABEL, "Esc Word   ", "escape"), (LABEL, "Q Close", "q")]

    def move(self, action):
        last = max(0, self.total - self.size)
        steps = {"up": -1, "down": 1, "left": -self.size, "right": self.size,
                 "pageup": -self.size, "pagedown": self.size,
                 "home": -self.total, "end": self.total}
        self.offset = min(last, max(0, self.offset + steps.get(action, 0)))

    def rows(self, width, size):
        progress = self.progress
        self.total = progress.word_count()
        self.size = max(1, size)
        self.offset = min(self.offset, max(0, self.total - self.size))
        if not self.total:
            return [[(MUTED, "No words opened yet.", None)]]
        records = progress.word_records(self.offset, self.size)
        show_first = width >= 70
        columns = [("Opens", 7), ("Time", 13), ("Checks", 8)]
        if show_first:
            columns.append(("First seen", 12))
        columns.append(("Last seen", 12))
        space = width - sum(length for _, length in columns)

        def line(word, values, style):
            word = clip(word, space)
            cells = [(style, word + " " * (space - get_cwidth(word)), None)]
            for value, (_, length) in zip(values, columns):
                cells.append((LABEL if style == LABEL else MUTED,
                              clip(str(value), length - 1).rjust(length), None))
            return cells

        rows = [line("Word", [name for name, _ in columns], LABEL)]
        for record in records:
            values = [record["open_count"], duration(record["seconds_viewed"]), record["word_checks"]]
            if show_first:
                values.append(_date(record["first_opened"]))
            values.append(_date(record["last_opened"]))
            word = record["spelling"]
            rows.append(line(word, values, GROUP if word == progress.current else TEXT))
        return rows

    def render(self, tree, progress, width, height):
        if height < 2:
            return [[(MUTED, self.panel_name, None)]] if height == 1 else []
        rows = self.rows(width - 4, height - (3 if height >= 4 else 1))
        end = min(self.total, self.offset + self.size)
        caption = [(GROUP, f" Recently opened  {self.offset + 1}–{end} of {self.total} ", None)]
        return panel(rows, width - 4, height, top=caption if self.total else ())

    def plain(self, back_label):
        while True:
            rows = self.rows(76, 10)
            lines = ["".join(text for _, text, _ in row) for row in rows]
            choices = {}
            if self.offset:
                choices["pageup"] = "Previous"
            if self.offset + self.size < self.total:
                choices["pagedown"] = "Next"
            choices["back"] = back_label
            move = terminal.menu(self.panel_name, "\n".join(lines), choices, True)
            if move == "back":
                return
            self.move(move)
