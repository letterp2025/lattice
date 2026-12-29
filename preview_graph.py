"""Open the live word tree or revisit the three earlier layout studies."""

import argparse
from collections import defaultdict
from html import escape
from pathlib import Path
from textwrap import wrap

from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.mouse_events import MouseEventType
from prompt_toolkit.styles import Style
from prompt_toolkit.utils import get_cwidth

from vocabulary_machine import packs

STYLES = {
    "label": "bold #b3c4e3", "muted": "#a3abc0", "line": "#64869e",
    "text": "#edf2fa", "group": "bold #60d9c7", "word": "bold #ffcc87",
    "focus": "bold bg:#60d9c7 #102334", "node": "bg:#203448 #edf2fa",
    "tab": "bold bg:#203448 #60d9c7",
}
VIEWS = ("A Map", "B Tree", "C Split")
GROUPS = ("Broader", "Same meaning", "More specific")


def clip(text, width):
    if get_cwidth(text) <= width:
        return text
    text = text[:width - 1]
    while get_cwidth(text) >= width:
        text = text[:-1]
    return text + "…"


class Canvas:
    """Fixed-height terminal rows shared by the live view and comparison sheet."""

    def __init__(self, width):
        self.width = width
        self.rows = [[] for _ in range(16)]

    def put(self, y, x, text, style="text", action=None):
        self.rows[y].append((x, text, style, action))

    def center(self, y, x, text, *args):
        self.put(y, x - get_cwidth(text) // 2, text, *args)

    def fragments(self):
        for y, row in enumerate(self.rows):
            if y:
                yield "\n", "text", None
            pos = 0
            for x, text, style, action in sorted(row):
                if x > pos:
                    yield " " * (x - pos), "text", None
                yield text, style, action
                pos = max(pos, x) + get_cwidth(text)


class Explorer:
    def __init__(self, word):
        self.data = dict(packs.synsets())
        self.senses = defaultdict(list)
        self.kinds = defaultdict(list)
        for key, record in self.data.items():
            for member in record["members"]:
                if isinstance(member, str):
                    self.senses[member].append(key)
            for parent in record.get("hypernym", []):
                self.kinds[parent].append(key)
        if word not in self.senses:
            raise ValueError(f"No exact OEWN spelling for {word!r}. Try forest.")
        # Show the three branches from the design study together on the first page.
        self.kinds["08455525-n"].sort(key=lambda k: k not in {"08455920-n", "08456014-n", "08456118-n"})
        self.view = 0
        self.trail = []
        for senses in self.senses.values():
            senses.sort(key=lambda key: (key[-1] != "n", key))
        self.load(word, self.senses[word][0])
        if word == "forest":
            self.selected = next((i for i, (_, name, _) in enumerate(self.links)
                                  if name == "rainforest"), 0)

    def load(self, word, key, selected=0):
        self.word, self.key, self.selected = word, key, selected
        record = self.data[key]
        self.links = []
        for group, keys in enumerate((record.get("hypernym", []), [key], self.kinds[key])):
            for target in keys:
                names = [m for m in self.data[target]["members"] if isinstance(m, str)]
                if group != 1:
                    names = [min(names, key=lambda name: name.count(" "))]
                self.links.extend((group, name, target) for name in names if name != word or key != target)

    def act(self, action):
        if isinstance(action, int):
            self.selected = action
        elif action in ("a", "b", "c"):
            self.view = "abc".index(action)
        elif action == "tab":
            self.view = (self.view + 1) % 3
        elif action in ("up", "down") and self.links:
            self.selected = (self.selected + (1 if action == "down" else -1)) % len(self.links)
        elif action == "enter" and self.links:
            self.trail.append((self.word, self.key, self.selected))
            _, name, target = self.links[self.selected]
            self.load(name, target)
        elif action == "m":
            senses = self.senses[self.word]
            self.load(self.word, senses[(senses.index(self.key) + 1) % len(senses)])
        elif action == "escape":
            if self.trail:
                self.load(*self.trail.pop())
            else:
                return True
        return action == "q"

    def group(self, kind):
        indices = [i for i, (group, _, _) in enumerate(self.links) if group == kind]
        start = indices.index(self.selected) // 3 * 3 if self.selected in indices else 0
        page = indices[start:start + 3]
        label = GROUPS[kind]
        if len(indices) > 3:
            label += f" {start + 1}–{start + len(page)}/{len(indices)}"
        return label, page

    def node(self, canvas, y, center, i, width):
        active = self.selected == i
        name = clip(self.links[i][1], width - 3)
        canvas.center(y, center, ("› " if active else "  ") + name + " ",
                      "focus" if active else "node", i)

    def draw(self, width=72):
        c = Canvas(width)
        mid = width // 2
        c.put(0, 0, "LATTICE  /  Explore Graph", "label")
        for i, tab in enumerate(VIEWS):
            c.put(0, width - 29 + 10 * i, f" {tab} ", "tab" if i == self.view else "muted", "abc"[i])
        senses = self.senses[self.word]
        pos = packs.POS[self.key[-1]]
        info = f"{pos}  ·  {senses.index(self.key) + 1}/{len(senses)}"
        definition = self.data[self.key]["definition"][0]
        if self.view == 0:
            self.map(c, info)
            c.center(12, mid, clip(definition, width), "text")
        else:
            name = clip(self.word, width - 23)
            c.put(2, 0, name, "word")
            c.put(2, get_cwidth(name) + 2, info, "muted", "m")
            c.put(3, 0, clip(definition, width))
            if self.view == 1:
                self.tree(c)
            else:
                self.split(c)
        if not self.links:
            c.center(10, mid, "No links for this meaning. Try M or go back.", "muted")
        if self.trail:
            trail = "  ›  ".join(t[0] for t in self.trail[-3:]) + "  ›  " + self.word
            c.put(14, 0, clip(trail, width), "muted")
        for x, label, action in [(0, "↑", "up"), (2, "↓ Move", "down"), (10, "Enter Open", "enter"),
                                 (22, "M Meaning", "m"), (33, "Esc Back", "escape"),
                                 (43, "Q Quit", "q")]:
            c.put(15, x, label, "muted", action)
        return c

    def map(self, c, info):
        mid, side = c.width // 2, c.width // 6
        for kind, x in [(0, side), (1, c.width - side)]:
            label, page = self.group(kind)
            if page:
                c.center(3, x, clip(label, 2 * side), "group")
                for row, i in enumerate(page):
                    self.node(c, 5 + row, x, i, side * 2 - 1)
                start = side * 2 if kind == 0 else c.width - side * 2 - 4
                c.put(5, start, "←───" if kind == 0 else "────", "line")
        c.center(5, mid, clip(self.word, c.width - side * 4 - 10), "word")
        c.center(6, mid, info, "muted", "m")
        label, page = self.group(2)
        if page:
            c.put(7, mid, "│", "line")
            c.center(8, mid, label, "group")
            if len(page) == 1:
                c.put(9, mid, "│", "line")
                self.node(c, 10, mid, page[0], c.width - 4)
            else:
                arm = mid - side - 1
                c.center(9, mid, "╭" + "─" * arm + ("┼" if len(page) == 3 else "┴")
                         + "─" * arm + "╮", "line")
                columns = [side, mid, 2 * mid - side] if len(page) == 3 else [side, 2 * mid - side]
                for i, x in zip(page, columns):
                    self.node(c, 10, x, i, side * 2 - 1)

    def tree(self, c):
        groups = [self.group(k) for k in range(3)]
        groups = [(label, page) for label, page in groups if page]
        if groups:
            c.put(4, 0, "│", "line")
        for row, (label, page) in enumerate(groups):
            y = 5 + row * 3
            c.put(y, 0, "├── " if row + 1 < len(groups) else "╰── ", "line")
            c.put(y, 4, label, "group")
            if row + 1 < len(groups):
                c.put(y + 1, 0, "│", "line")
                c.put(y + 2, 0, "│", "line")
            x = 4
            for i in page:
                name = clip(self.links[i][1], (c.width - 4) // len(page) - 4)
                active = i == self.selected
                c.put(y + 1, x, ("› " if active else "  ") + name + " ",
                      "focus" if active else "node", i)
                x += get_cwidth(name) + 4

    def split(self, c):
        if not self.links:
            return
        divider = c.width // 2
        start = self.selected // 8 * 8
        for y in range(5, 13):
            c.put(y, divider, "│", "line")
        for row, (kind, name, _) in enumerate(self.links[start:start + 8]):
            i = start + row
            active = i == self.selected
            prefix = ("› " if active else "  ") + ("↑ ", "= ", "↓ ")[kind]
            c.put(5 + row, 0, prefix + clip(name, divider - 6) + " ",
                  "focus" if active else "text", i)
        kind, name, key = self.links[self.selected]
        x = divider + 3
        size = c.width - x
        c.put(5, x, GROUPS[kind], "group")
        c.put(7, x, clip(name, size), "label")
        lines = wrap(self.data[key]["definition"][0], size)
        for row, line in enumerate(lines[:5]):
            c.put(8 + row, x, clip(line + ("…" if row == 4 and len(lines) > 5 else ""), size))
        c.put(13, 0, f"{self.selected + 1} of {len(self.links)} connections", "muted")


def run(explorer):
    keys = KeyBindings()

    def choose(action):
        if explorer.act(action):
            app.exit()
        else:
            app.invalidate()

    def click(action):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                choose(action)
        return handle

    for key in ("a", "b", "c", "tab", "up", "down", "enter", "m", "escape", "q"):
        keys.add(key, eager=True)(lambda event, k=key: choose(k))
    keys.add("c-c")(lambda event: app.exit())

    def content():
        h, w = app.output.get_size()
        if w < 60 or h < 16:
            return [("class:label", "Resize to 60 × 16 or larger. Q quits.")]
        canvas = explorer.draw(min(w - 2, 72))
        pad = " " * ((w - canvas.width) // 2)
        result = [("", "\n" * ((h - 16) // 2) + pad)]
        for text, style, action in canvas.fragments():
            fragment = ("class:" + style, text if text != "\n" else "\n" + pad)
            result.append(fragment if action is None else (*fragment, click(action)))
        return result

    control = FormattedTextControl(content, focusable=True, show_cursor=False)
    app = Application(layout=Layout(Window(control)), style=Style.from_dict(STYLES),
                      key_bindings=keys, mouse_support=True, full_screen=True)
    app.run()


def compare(explorer, path):
    """Save the same terminal cells as three stacked, offline HTML previews."""
    style = Style.from_dict(STYLES)
    html = ['<meta charset="utf-8"><title>Lattice · Explore Graph</title>',
            '<style>body{margin:0;background:#141e29}pre{margin:0 auto 10px;'
            'width:72ch;padding:1.25em 3ch;background:#0c0c0c;'
            'font:16px/1.25 Consolas,monospace}pre:last-child{margin-bottom:0}</style>']
    for explorer.view in range(3):
        html.append("<pre>")
        for text, name, _ in explorer.draw().fragments():
            attrs = style.get_attrs_for_style_str("class:" + name)
            css = f"color:#{attrs.color};"
            if attrs.bgcolor:
                css += f"background:#{attrs.bgcolor};"
            if attrs.bold:
                css += "font-weight:bold"
            html.append(f'<span style="{css}">{escape(text)}</span>')
        html.append("</pre>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(html), encoding="utf8")


def capture_tree(folder):
    """Render the integrated tree using a temporary profile and real menu actions."""
    from preview_home import capture
    from prompt_toolkit.data_structures import Size

    folder.mkdir(parents=True, exist_ok=True)
    capture(folder, [Size(34, 104)], steps=iter([
        ("home", "1"), ("english", "1"), ("plan", "0"),
        ("forest-first-group", "wait"), ("forest-two-groups", "wait"),
        ("forest-three-groups", "click:Show remaining now"),
        ("forest-all-groups", "click:+5 more"), ("remaining", "click:Back"),
        ("forest-topic", "click:camping"), ("camping-first-group", "wait"),
        ("camping-two-groups", "click:Show remaining now"),
        ("camping-all-groups", "click:shelter"), ("shelter-first-group", "wait"),
        ("shelter-two-groups", "click:Show remaining now"),
        ("shelter-all-groups", "click:architecture"), ("architecture", "click:Esc Back"),
        ("restored-shelter", "click:Esc Back"), ("restored-camping", "click:Esc Back"),
        ("restored-forest", "click:chirp"), ("chirp-first-group", "wait"),
        ("chirp-two-groups", "click:Esc Back"),
        ("sound-selected", "d"), ("topic-details", "1"), ("forest-next-meaning", "m"),
        ("forest-list", "\x1b[B\r"), ("forest-land", "click:Q Close"),
        ("returned", "click:Home"), ("end", "4"),
    ]))
    capture(folder, [Size(34, 104)], steps=iter([
        ("home", "1"), ("english", "click:Vocabulary"), ("plan", "0"),
        ("recall-first-group", "wait"), ("recall-all-groups", "click:Show remaining now"),
        ("recall-prompt", "t"),
        ("recall-hidden", "click:Click or press E"),
        ("recall-input", "A large area covered with trees."),
        ("recall-typed", "click:Show definition"), ("recall-rating", "click:Partly"),
        ("recall-rated", "click:H History"),
        ("recall-history", "click:Esc Back"),
        ("recall-saved", "click:chirp"),
        ("recall-linked-first", "wait"),
        ("recall-linked-all", "click:Show remaining now"),
        ("recall-colored-node", "click:Esc Back"),
        ("recall-back", "m"), ("recall-new-meaning", "d"),
        ("recall-details", "1"), ("recall-return", "click:Esc Back"),
        ("recall-original", "click:T Exit test"), ("recall-explore", "q"),
        ("recall-returned", "0"), ("recall-reopened", "h"),
        ("recall-reopened-history", "finish"),
    ]))
    capture(folder, [Size(16, 60)], steps=iter([
        ("home", "1"), ("english", "1"), ("plan", "0"),
        ("forest-first-group", "wait"), ("forest-two-groups", "wait"),
        ("forest-three-groups", "wait"), ("forest-four-groups", "wait"),
        ("forest-five-groups", "wait"), ("forest-six-groups", "click:N Show rest"),
        ("forest-sounds", "click:T Start test"),
        ("test-hidden", "e"), ("test-input", "Many trees grow together."),
        ("test-typed", "\r"), ("test-compare", "4"),
        ("test-rated", "h"), ("test-history", "click:Esc Back"),
        ("test-saved", "click:chirp"),
        ("chirp-first-group", "click:Esc Back"),
        ("back", "/"), ("search", "rainforest\r"), ("rainforest", "q"),
        ("returned", "click:Home"), ("end", "4"),
    ]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", default="forest", help="Exact OEWN spelling")
    parser.add_argument("--capture", type=Path, help="Capture the Vocabulary menu and forest walk")
    parser.add_argument("--compare", type=Path, help="Write the original layout comparison as HTML")
    parser.add_argument("--layouts", action="store_true", help="Try the original three layout studies")
    args = parser.parse_args()
    if args.capture:
        from unittest.mock import patch
        from vocabulary_machine.explore import explore

        with patch("vocabulary_machine.explore.explore",
                   lambda plain, root, canvas: explore(plain, root=root)):
            capture_tree(args.capture)
        raise SystemExit(0)
    try:
        if not args.layouts and not args.compare:
            from vocabulary_machine.explore import explore

            explore(start=args.word)
            raise SystemExit(0)
        explorer = Explorer(args.word)
    except ValueError as error:
        parser.error(str(error))
    if args.compare:
        compare(explorer, args.compare)
    else:
        run(explorer)
