"""Try a hand-placed word canvas without loading a model or learner profile."""

import argparse
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from random import Random, choice
from tempfile import TemporaryDirectory
from unittest.mock import patch

from prompt_toolkit import Application
from prompt_toolkit.data_structures import Size
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.mouse_events import MouseEventType
from prompt_toolkit.utils import get_cwidth

from vocabulary_machine import explore, explore_progress, packs
from vocabulary_machine.word_tree import Position


# Nine pages in reading order. Pin the noun meanings to OEWN 2026 so words
# like bark, current and trunk open the meaning intended for this scene.
PAGES = (
    ("Weather", "sun cloud storm breeze fog thunder frost rain snow",
     "11505767 09270316 11482925 11451868 11478731 07411955 14939773 11521799 11528800"),
    ("Trees", "crown branch leaf twig tree bark root trunk sap",
     "13148762 13184148 13173519 13184889 13124818 13183195 13145876 13186713 15062694"),
    ("Birds", "owl sparrow nest feather bird wing eagle chirp beak",
     "01623768 01542214 09392066 89570581 01505702 02154277 01615935 07394009 01760949"),
    ("Landscape", "meadow valley hillside hill mountain ridge field grass plain",
     "08588163 09491734 09326434 09325914 09382700 09432630 08587527 12122650 09416498"),
    ("Woodlands", "grove vegetation rainforest jungle forest woodland underbrush rustle wildlife",
     "08455920 08453769 08456118 08456014 08455525 09306921 08456468 07407383 08010218"),
    ("Camping", "hiking shelter backpack trail camping tent compass campfire firewood",
     "00289814 04198638 02772753 04473848 01057089 04418399 03084501 07318203 15125211"),
    ("Water", "lake stream water pond river current shore waterfall creek",
     "09351810 09471510 07951744 09420266 09434308 07421365 09456346 09498422 09252316"),
    ("Plants", "fern flower moss wildflower plant mushroom seed vine petal",
     "11566165 11690372 11557957 11692851 00017402 13018679 11704458 13121436 11710924"),
    ("Animals", "wolf fox deer bear animal rabbit squirrel hare raccoon",
     "02116752 02120985 02432691 02134305 00015568 02326697 02357879 02329084 02510652"),
)
DIRECTIONS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
ARROW = "bold bg:#203448 #60d9c7"
OPEN = "bold bg:#ffcc87 #102334"


class CanvasPreview:
    extra_keys = ()

    def word_info(self, node):
        senses = self.word_senses[node.word]
        ordinal = senses.index(node.sense) + 1
        pos = packs.POS[self.records[node.sense]["partOfSpeech"]]
        return f"{pos} · Meaning {ordinal}/{len(senses)} · OEWN"

    def page_title(self):
        return PAGES[self.page][0]

    def toolbar(self):
        return []

    def __init__(self, store):
        self.store = store
        self.pages = [
            [Position(word, key + "-n") for word, key in zip(words.split(), keys.split(), strict=True)]
            for _, words, keys in PAGES
        ]
        wanted = {node.sense for page in self.pages for node in page}
        all_records = dict(packs.synsets())
        self.records = {key: record for key, record in all_records.items() if key in wanted}
        self.word_senses = defaultdict(list)
        for sense, record in all_records.items():
            for word in record["members"]:
                if isinstance(word, str):
                    self.word_senses[word].append(sense)
        for senses in self.word_senses.values():
            senses.sort(key=lambda key: (key[-1] != "n", key))
        for node in (node for page in self.pages for node in page):
            record = self.records.get(node.sense)
            if not record or node.word not in record.get("members", ()) or not record.get("definition"):
                raise ValueError(f"Canvas item {node.word!r} does not match an OEWN meaning.")
        self.page = self.selected = 4
        self.current = self.pages[4][4]
        self.history = []
        self.hidden = False
        store.show(self.current)

    def adjacent(self, direction):
        dx, dy = DIRECTIONS[direction]
        x, y = self.page % 3 + dx, self.page // 3 + dy
        if 0 <= x < 3 and 0 <= y < 3:
            return y * 3 + x

    def act(self, key):
        if key == "escape":
            if not self.history:
                return
            self.page, self.selected, self.current = self.history.pop()
            self.store.show(self.current)
            return
        if key in ("tab", "s-tab"):
            self.selected = (self.selected + (1 if key == "tab" else -1)) % 9
            return
        if key == "t":
            self.hidden = not self.hidden
            return
        previous = self.page, self.selected, self.current
        if key in DIRECTIONS:
            target = self.adjacent(key)
            if target is None:
                return
            self.page, self.selected = target, 4
        else:
            if key == "r":
                self.page, self.selected = choice([(p, i) for p, page in enumerate(self.pages)
                                                   for i, node in enumerate(page) if node != self.current])
            elif isinstance(key, int):
                self.selected = key
            self.current = self.pages[self.page][self.selected]
            self.store.show(self.current)
        if previous != (self.page, self.selected, self.current):
            self.history.append(previous)

    def draw(self, width, height):
        rows = [[] for _ in range(height)]

        def put(y, x, text, style, action=None):
            rows[y].append((x, text, style, action))

        def center(y, text, style, action=None):
            put(y, (width - get_cwidth(text)) // 2, text, style, action)

        def edge(y, start, end, direction):
            label = {"up": " ↑ ", "down": " ↓ "}[direction]
            if self.adjacent(direction) is None:
                put(y, 0, start + "─" * (width - 2) + end, explore.PANEL)
            else:
                left = (width - len(label)) // 2
                put(y, 0, start + "─" * (left - 1), explore.PANEL)
                center(y, label, ARROW, direction)
                put(y, left + len(label), "─" * (width - left - len(label) - 1) + end, explore.PANEL)

        compact = height < 23
        put(0, 1, "LATTICE  /  Canvas preview", explore.LABEL)
        for label, action, offset in (("Tab Select", "tab", 31), ("Enter Open", "enter", 19), ("Q Quit", "q", 7)):
            put(0, width - offset, label, explore.LABEL, action)
        node = self.current
        info = self.word_info(node)
        status = explore.status_line(self.store, node.word, node.sense)
        definition = self.records[node.sense]["definition"][0]
        lines = explore.wrap_entries([("", definition)], width - 4)
        if compact:
            word = [[(explore.STATUS_STYLES["explored"], f" {node.word} ", None),
                     (explore.MUTED, "  " + info + "  ·  " + status.split(" · ")[0], None)]]
        else:
            word = explore.word_rows(node.word, info, status, explore.STATUS_STYLES["explored"], width - 4)
            word = [[], *word, []]
        for i in range(2):
            text = lines[i] if i < len(lines) else ""
            if i == 1 and len(lines) > 2:
                text = explore.clip(" ".join(lines[1:]), width - 4)
            word.append([] if self.hidden else [(explore.TEXT, text, None)])
        header = explore.panel(word, width - 4, len(word) + 2)
        for y, row in enumerate(header, 1):
            x = 0
            for style, text, _ in row:
                put(y, x, text, style)
                x += get_cwidth(text)
        controls = len(header) + 1
        put(controls, 1, "[ T Show definition ]" if self.hidden else "[ T Hide definition ]", explore.LABEL, "t")
        put(controls, width - 23, "R Random", explore.LABEL, "r")
        put(controls, width - 11, "Esc Back", explore.LABEL if self.history else explore.LINE, "escape")
        top, bottom = controls + 1, height - 1
        edge(top, "╭", "╮", "up")
        edge(bottom, "╰", "╯", "down")
        mid = (top + bottom) // 2
        for y in range(top + 1, bottom):
            for x, direction, label in ((0, "left", " ← "), (width - 3, "right", " → ")):
                if y == mid and self.adjacent(direction) is not None:
                    put(y, x, label, ARROW, direction)
                else:
                    put(y, x if not x else width - 1, "│", explore.PANEL)
        put(top + 1, 2, self.page_title(), explore.GROUP)
        for offset, label, action in self.toolbar():
            put(top + 1, offset, label, explore.LABEL, action)
        put(top + 1, width - 10, f"Page {self.page + 1}/9", explore.MUTED)

        # Seed by page so revisits, timer redraws and focus changes stay still.
        rng = Random(PAGES[self.page][0])
        first, last = top + 2, bottom - 1
        if last - first >= 10:
            first += 1
            last -= 1
        span = last - first
        # Stagger each row in a different order. Keep the opening word central.
        offsets = [rng.sample([-1, 0, 1], 3) for _ in range(3)]
        if self.page == 4:
            offsets[1] = [-1, 0, 1]
        for i, item in enumerate(self.pages[self.page]):
            row, col = divmod(i, 3)
            # Reserve each label's focus marks and the side arrows.
            label = f" {item.word} "
            half = get_cwidth(label) // 2
            start = max(4, width * col // 3 + 1)
            end = min(width - 4, width * (col + 1) // 3 - 1)
            x = rng.randint(start + half + 1, end - (len(label) - half) - 1)
            if self.page == 4 and i == 4:
                x = width // 2
            band = row * 3 + 1 + offsets[row][col]
            y = first + round(span * (band / 8 if span >= 8 else row / 2))
            style = explore.STATUS_STYLES["new"]
            if item == node:
                style = OPEN
            elif self.store.exposure_status(item.word)[0] == "seen":
                style = explore.STATUS_STYLES["explored"]
            left = x - half
            if i == self.selected:
                put(y, left - 1, "›", explore.GROUP, i)
                put(y, left + len(label), "‹", explore.GROUP, i)
            put(y, left, label, style, i)
        if last - first >= 8:
            for y in range(first + 1, last, 3):
                for x in range(5, width - 4, 8):
                    if all(x < start - 1 or x > start + len(text) for start, text, *_ in rows[y]):
                        put(y, x, "·", "#304458")
        return rows


def run(factory=CanvasPreview):
    keys = KeyBindings()

    def choose(action):
        if action == "q":
            app.exit()
        else:
            preview.act(action)
            app.invalidate()

    def click(action):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                choose(action)
        return handle

    for key in (*DIRECTIONS, *factory.extra_keys, "tab", "s-tab", "enter", "escape", "q", "t", "r"):
        keys.add(key, eager=True)(lambda event, k=key: choose(k))
    keys.add("c-c")(lambda event: choose("q"))

    def content():
        height, columns = app.output.get_size()
        if columns < 60 or height < 16:
            return [(explore.LABEL, "Resize to 60 × 16 or larger. Q quits.")]
        width = min(80, columns)
        margin = " " * ((columns - width) // 2)
        fragments = []
        for y, row in enumerate(preview.draw(width, height)):
            fragments.append(("", ("\n" if y else "") + margin))
            cursor = 0
            for x, text, style, action in sorted(row):
                fragments.append(("", " " * (x - cursor)))
                fragments.append((style, text, click(action)) if action is not None else (style, text))
                cursor = x + get_cwidth(text)
        return fragments

    with TemporaryDirectory() as temp, closing(explore_progress.Store(Path(temp))) as store:
        preview = factory(store)
        window = Window(FormattedTextControl(content, show_cursor=False), wrap_lines=False)
        app = Application(layout=Layout(window), key_bindings=keys, mouse_support=True,
                          full_screen=True, refresh_interval=1)
        app.run()


def capture(folder):
    from preview_home import App, capture as capture_terminal

    folder.mkdir(parents=True, exist_ok=True)
    with patch.object(App, "run", lambda self: run()):
        for size in (Size(34, 104), Size(16, 60)):
            capture_terminal(folder, [size], steps=iter([
                ("forest", "click: → "), ("east", "click:campfire"), ("campfire", "\x1b[D"),
                ("west", "\x1b[A"), ("north", "click: ↓ "), ("south", "q"),
            ]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, help="Save a short terminal walkthrough")
    args = parser.parse_args()
    if args.capture:
        capture(args.capture)
    else:
        run()
