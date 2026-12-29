"""OEWN definitions for the open spelling, with a scrollable inline picker."""

from dataclasses import dataclass

from .graph_ui import FOCUS, GROUP, LABEL, MUTED, TEXT, clip, wrap_entries
from .word_tree import Link


@dataclass
class Definitions:
    expanded: bool = False
    cursor: int = 0
    offset: int = 0
    height: int = 1
    lines: tuple[tuple[int, str], ...] = ()

    def toggle(self, tree):
        self.expanded = not self.expanded
        self.cursor = tree.senses[tree.pos.word].index(tree.pos.sense)
        self.offset = 0
        self.lines = ()

    def extra(self, tree, height, width):
        if tree.testing:
            return 0
        if self.expanded:
            limit = min(18, height // 2 - 4)
            size = 0
            for sense in tree.senses[tree.pos.word]:
                for text in tree.records[sense]["definition"]:
                    size += len(wrap_entries([("", text)], width - 11))
                    if size > limit:
                        return limit
            return size - 1
        # Four definitions fit on ordinary terminals without taking over the map.
        return min(len(tree.senses[tree.pos.word]) - 1, 3) if height >= 24 else 0

    def move(self, action):
        if not self.lines:
            return
        if action in ("home", "end"):
            self.cursor = 0 if action == "home" else self.lines[-1][0]
            self.offset = 0 if action == "home" else max(0, len(self.lines) - self.height)
            return
        step = self.height if action in ("pageup", "pagedown") else 1
        direction = -1 if action in ("up", "pageup") else 1
        if step == 1:
            # Scroll through a long definition before moving to the next one.
            edge = self.offset if direction < 0 else self.offset + self.height - 1
            target = edge + direction
            if (0 <= target < len(self.lines) and self.lines[target][0] == self.cursor
                    and sum(i == self.cursor for i, _ in self.lines) > self.height):
                self.offset += direction
                return
            self.cursor = max(0, min(self.lines[-1][0], self.cursor + direction))
            self.keep_visible()
            return
        self.offset = max(0, min(len(self.lines) - self.height, self.offset + direction * step))
        self.cursor = self.lines[self.offset][0]

    def select(self, tree, index):
        sense = tree.senses[tree.pos.word][index]
        if sense != tree.pos.sense:
            tree.open(Link(tree.pos.word, sense))
        self.expanded = False

    def keep_visible(self):
        positions = [j for j, (i, _) in enumerate(self.lines) if i == self.cursor]
        first, last = positions[0], positions[-1]
        if len(positions) <= self.height:
            self.offset = min(first, max(self.offset, last - self.height + 1))
        elif self.offset > last or first >= self.offset + self.height:
            self.offset = first
        self.offset = max(0, min(self.offset, len(self.lines) - self.height))

    def rows(self, tree, width, count):
        if tree.testing:
            return [[]]
        senses = tree.senses[tree.pos.word]
        active = senses.index(tree.pos.sense)
        if not self.expanded and count == 1:
            return [[(TEXT, clip(tree.definition, width), "meanings")]]
        if not self.expanded:
            first = min(active, len(senses) - count)
            return [self.line(i, tree.records[senses[i]]["definition"][0], senses, active, width)
                    for i in range(first, first + count)]
        lines = []
        for i, sense in enumerate(senses):
            for definition in tree.records[sense]["definition"]:
                for line in wrap_entries([("", definition)], width - 11):
                    lines.append((i, line))
        self.lines, self.height = tuple(lines), count
        self.keep_visible()
        rows = []
        for j in range(self.offset, min(self.offset + count, len(lines))):
            i, text = lines[j]
            continuation = j > self.offset and i == lines[j - 1][0]
            rows.append(self.line(i, text, senses, active, width, continuation))
        return rows + [[] for _ in range(count - len(rows))]

    def line(self, i, text, senses, active, width, continuation=False):
        pos = {"n": "n.", "v": "v.", "s": "adj", "a": "adj", "r": "adv"}[senses[i][-1]]
        label = " " * 11 if continuation else f"{'›' if i == active else ' '}{i+1:3} {pos:3}   "
        action = ("sense", i)
        selected = self.expanded and i == self.cursor
        return [(FOCUS if selected else GROUP if i == active else MUTED, label, action),
                (TEXT if i == active or selected else MUTED, clip(text, width - 11), action)]

    def caption(self, tree):
        if self.expanded:
            return [(LABEL, " ↑ ", "up"), (LABEL, "↓ Select ", "down"), (LABEL, " PgUp ", "pageup"),
                    (LABEL, " PgDn ", "pagedown"), (LABEL, " Enter Open ", "enter"),
                    (LABEL, " Esc Fold ", "escape")]
        total = len(tree.senses[tree.pos.word])
        label = f" M  All {total} meanings " if total > 1 else " M  Full definition "
        return [(LABEL, label, "meanings"), (MUTED, "· OEWN ", "meanings")]
