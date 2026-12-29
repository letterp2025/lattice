"""Shared table navigation for profile word lists in Explore Graph."""

from prompt_toolkit.utils import get_cwidth

from . import terminal
from .graph_ui import FOCUS, GROUP, LABEL, MUTED, TEXT, clip, panel


class RecordPanel:
    view = None
    summary = ""

    def __init__(self, progress, previous=None):
        self.progress = progress
        self.resume_timer = previous.resume_timer if previous else progress.started is not None
        if not previous:
            progress.pause()
        self.offset = 0
        self.cursor = 0
        self.size = 1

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
            # Page movement and Enter can arrive before the next draw.
            word = self.word_at(self.cursor)
        elif isinstance(action, tuple) and action[0] == "record":
            word = action[1]
        elif action == "f" and self.view:
            self.view.toggle()
            self.cursor = self.offset = 0
            return False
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

    def find(self, text):
        self.view.find(text)
        self.cursor = self.offset = 0

    def rows(self, tree, width, size):
        self.size = max(1, size)
        self._keep_visible()
        if not self.total:
            return [[(MUTED, clip(self.empty, width), None)]]
        columns, records = self.page(tree, width)
        space = width - sum(length for _, length in columns)

        def line(word, values, style, action=None):
            word = clip(word, space)
            cells = [(style, word + " " * (space - get_cwidth(word)), action)]
            for value, (_, length) in zip(values, columns):
                cells.append((LABEL if style == LABEL else MUTED,
                              clip(str(value), length - 1).rjust(length), action))
            return cells

        rows = [line("Word", [name for name, _ in columns], LABEL)]
        for index, (word, values) in enumerate(records, self.offset):
            style = FOCUS if index == self.cursor else GROUP if word == self.progress.current else TEXT
            rows.append(line(word, values, style, ("record", word) if tree.senses.get(word) else None))
        return rows

    def caption(self, width):
        if not self.total:
            return clip(self.title, width)
        end = min(self.total, self.offset + self.size)
        span = f"  {self.offset + 1:,}–{end:,} of {self.total:,}"
        return clip(self.title, width - len(span)) + span

    def render(self, tree, progress, width, height):
        if height < 2:
            return [[(MUTED, self.panel_name, None)]] if height == 1 else []
        rows = self.rows(tree, width - 4, height - (3 if height >= 4 else 1))
        caption = [(GROUP, f" {self.caption(width - 6)} ", None)]
        footer = [(MUTED, f" {clip(self.summary, width - 6)} ", None)] if self.summary else ()
        return panel(rows, width - 4, height, top=caption, bottom=footer)

    def plain(self, tree, canvas):
        while True:
            rows = self.rows(tree, 76, 10)
            lines = ["".join(text for _, text, _ in row) for row in rows]
            choices = {f"word-{i}": line for i, line in enumerate(lines[1:])}
            if self.offset:
                choices["pageup"] = "Previous"
            if self.offset + self.size < self.total:
                choices["pagedown"] = "Next"
            if self.view:
                choices.update(f=self.view.action, search="Find a word")
            choices["back"] = canvas.panel_name
            prompt = "\n".join(filter(None, (self.summary, self.caption(76), "     " + lines[0])))
            move = terminal.menu(self.panel_name, prompt, choices, True)
            if move == "back":
                self.close(tree)
                return
            if move == "search":
                try:
                    self.find(terminal.field(self.panel_name, self.view.search_prompt, True))
                except terminal.Back:
                    pass
                continue
            if move.startswith("word-"):
                self.cursor = self.offset + int(move.removeprefix("word-"))
                move = "enter"
            if self.act(move, tree, canvas):
                return
