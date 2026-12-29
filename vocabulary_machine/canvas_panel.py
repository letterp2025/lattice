"""Two-dimensional graph panel. The shared Explore screen owns the word and profile."""

from random import Random, choice

from prompt_toolkit.utils import get_cwidth

from .graph_ui import GROUP, LABEL, MUTED, PANEL, STATUS_STYLES, clip
from .navigation_map import CENTER, DIRECTIONS, FIRST_SLOTS
from .word_tree import Link, Position

ARROW = "bold bg:#203448 #60d9c7"
OPEN = "bold bg:#ffcc87 #102334"


def page_positions():
    """Add the closest pages first so a partial outer ring remains reachable."""
    yield CENTER
    radius = 1
    while True:
        for d in range(-radius + 1, radius):
            yield radius, d
            yield -radius, d
            yield d, -radius
            yield d, radius
        for x in (-radius, radius):
            for y in (-radius, radius):
                yield x, y
        radius += 1


def dictionary_pages(tree):
    """Show deduplicated dictionary and authored topic links, keeping topics identifiable."""
    return arrange(tree, list(dictionary_links(tree, include_topics=True))), "OEWN"


def dictionary_links(tree, *, include_topics=False):
    """Yield each sense once, optionally retaining authored topic links."""
    seen = {(tree.pos.word.casefold(), tree.pos.sense)}
    for branch in tree.branches:
        if branch.is_topic and not include_topics:
            continue
        for link in branch.links:
            key = link.word.casefold(), link.sense
            if key not in seen:
                seen.add(key)
                yield link, branch.is_topic


def arrange(tree, items):
    pages = {}
    remaining = iter(items)
    for point in page_positions():
        slots = {}
        if point == CENTER:
            slots[4] = (Link(tree.pos.word, tree.pos.sense), False)
        for slot in FIRST_SLOTS if point == CENTER else range(9):
            item = next(remaining, None)
            if item is None:
                break
            slots[slot] = item
        if not slots:
            break
        pages[point] = slots
    return pages


class CanvasPanel:
    def __init__(self, source=dictionary_pages):
        self.source = source
        self.map_factory = getattr(source, "map_factory", None)
        self.route = None
        self.current = None
        self.pages = {}
        self.page = CENTER
        self.selected = 4
        self.saved = {}
        self.replay = ()
        self.progress = None
        self.remembered = None

    def navigation(self):
        return [(MUTED, "↑", "up"), (MUTED, "↓", "down"), (MUTED, "←", "left"),
                (MUTED, "→ Select/Page  ", "right"), (LABEL, "Tab Cycle  ", "tab"),
                (LABEL, "Enter Open", "enter")]

    def sync(self, tree, *, reset=False):
        key = tree.pos.word, tree.pos.sense
        if self.current == key and not reset:
            return
        if self.current and not reset and not self.route:
            self.saved[self.current] = self.page, self.selected
        if self.current != key:
            self.replay = ()
        self.current = key
        self.map_start = key
        if self.map_factory and self.source.method != "dictionary" and not self.source.list_view:
            self.route = self.map_factory(tree)
            for direction in self.replay:
                self.route.move(direction)
            self.replay = ()
            self.origin, self.origin_slot = CENTER, 4
            self._show_page()
            return
        self.route = None
        self.pages, self.title = self.source(tree)
        self.origin, self.origin_slot = next(
            (point, i) for point, slots in self.pages.items()
            for i, (link, _) in slots.items() if (link.word, link.sense) == key)
        self.page, self.selected = self.saved.get(key, (self.origin, self.origin_slot))
        if reset or self.selected not in self.pages.get(self.page, {}):
            self.page, self.selected = self.origin, self.origin_slot

    def _contents(self, point):
        return [[i, node.word, node.sense] for i, (node, _) in sorted(self.pages[point].items())]

    def _save_opening(self, word, sense, point, slot):
        location = dict(version=1, start=self.map_start, config=self.source.map_config(),
                        point=point, slot=slot, contents=self._contents(point),
                        moves=self.route.moves if self.route else [])
        self.progress.save_opening(word, sense, location)
        self.remembered = word, sense

    def remember(self, tree):
        """Search, Random, Back and the meaning picker open a new map at its origin."""
        key = tree.pos.word, tree.pos.sense
        if self.progress and key != self.remembered:
            self.sync(tree)
            self._save_opening(*key, self.origin, self.origin_slot)

    def resume(self, tree, progress):
        if not hasattr(self.source, "map_config"):
            return
        self.progress = progress
        saved = progress.last_opening()
        if not saved:
            return
        word, sense, location = saved
        if sense not in tree.senses.get(word, ()):
            return
        defaults = self.source.map_config()
        try:
            start, start_sense = location["start"]
            if location["version"] != 1 or start_sense not in tree.senses.get(start, ()):
                raise ValueError("Unavailable map origin")
            self.source.restore_config(location["config"])
            tree.restore(Position(start, start_sense))
            self.sync(tree, reset=True)
            if self.route:
                self.route.replay_moves(location["moves"])
                self._show_page()
            point, slot = tuple(location["point"]), location["slot"]
            if (any(type(value) is not int for value in point)
                    or (self.route and point != self.page) or type(slot) is not int
                    or self._contents(point) != location["contents"]
                    or self.pages[point][slot][0] != Link(word, sense)):
                raise ValueError("Saved page changed")
            self.page, self.selected = point, slot
            if self.route:
                self.route.page.selected = slot
            self.current = self.remembered = word, sense
        except (KeyError, TypeError, ValueError, OSError):
            # A missing or changed pack must not lose a valid dictionary meaning.
            self.source.restore_config(defaults)
            self.current = self.route = None
        tree.restore(Position(word, sense))

    def adjacent(self, direction):
        x, y = self.page
        dx, dy = DIRECTIONS[direction]
        return x + dx, y + dy

    def _show_page(self):
        page = self.route.page
        self.page, self.selected = self.route.point, page.selected
        self.pages = {self.page: {i: (node, False) for i, node in page.nodes.items()}}
        self.title = (page.notice.split(" - ")[0] if page.notice else
                      "Resumed" if page.resumed is not None else self.source.map_title)

    def directional_slot(self, direction):
        """Prefer a straight line, then the nearest occupied slot on that side."""
        dx, dy = DIRECTIONS[direction]
        row, column = divmod(self.selected, 3)
        choices = []
        for slot in self.pages[self.page]:
            y, x = divmod(slot, 3)
            x, y = x - column, y - row
            if x * dx + y * dy > 0:
                choices.append((x * dy != y * dx, x * x + y * y, slot))
        return min(choices)[2] if choices else None

    def is_page_action(self, action):
        return ((isinstance(action, tuple) and action[0] == "page")
                or bool(action == "escape" and self.route and self.route.trail))

    def opens_node(self, action):
        return action == "enter" or (isinstance(action, tuple) and action[0] == "node"
                                     and (not self.route or self.selected == action[1]))

    def selected_link(self, tree):
        """Return the sense selected on the visible canvas."""
        self.sync(tree)
        return self.pages[self.page][self.selected][0]

    def link_label(self, tree, link):
        """Format one spelling and its sense position consistently in all canvas views."""
        senses = tree.senses.get(link.word, ())
        if len(senses) > 1 and link.sense in senses:
            pos = {"n": "n", "v": "v", "a": "a", "s": "a", "r": "r"}[link.sense[-1]]
            return f"{link.word} {pos}{senses.index(link.sense) + 1}/{len(senses)}"
        return link.word

    def open_link(self, tree, link):
        """Open a canvas sense once, without adding the current sense to Back history."""
        self.sync(tree)
        if self.progress:
            # Plain mode can open any stored candidate, even on another fixed page.
            for point, slots in self.pages.items():
                slot = next((i for i, (node, _) in slots.items() if node == link), None)
                if slot is not None:
                    self._save_opening(link.word, link.sense, point, slot)
                    break
        if (link.word, link.sense) == self.current:
            return False
        tree.open(link)
        return True

    def can_move(self, direction):
        return self.route is not None or self.adjacent(direction) in self.pages

    def map_details(self, tree):
        route = self.route
        page = route.page
        node = self.selected_link(tree)
        if self.selected in page.sources:
            parent, rank = page.sources[self.selected]
            if self.source.shuffle:
                rank = self.source.sense_data(parent.sense)["methods"][self.source.method].index(node.sense) + 1
            if self.selected in page.incoming:
                detail = f"Incoming · {node.word} #{rank} → {parent.word}"
            else:
                detail = f"{parent.word} #{rank} → {node.word}"
        elif self.selected == page.resumed:
            detail = f"Resumed · {node.word}"
        elif self.selected in page.shared:
            detail = f"Shared · {node.word}"
        else:
            detail = f"{'Start' if route.point == (0, 0) else 'Inventory'} · {node.word}"
        mode = "Both directions" if route.incoming else "Outgoing only"
        status = f"{mode} · {len(route.shown):,} senses on map"
        if page.resumed is not None:
            status = f"Resumed from {page.nodes[page.resumed].word} · {mode}"
        elif page.notice:
            status = page.notice
        settings = route.settings
        controls = [(LABEL, f"G Shared {settings.overlap}  ", "g"),
                    (LABEL, f"B Batch {settings.batch}  ", "b"), (LABEL, "Z Reset  ", "z"),
                    (LABEL, "I Hide", "i")]
        summary = f"{len(route.pages)} pages | {len(route.trail)} steps | {status}"
        rows = [controls, [(MUTED, summary, None)], [(GROUP, f"{node.sense}  {detail}", None)]]
        if not tree.testing:
            rows.append([(MUTED, " ".join(tree.records[node.sense]["definition"]), None)])
        return rows

    def act(self, action, tree, *, on_page=None):
        self.sync(tree)
        if action in DIRECTIONS:
            slot = self.directional_slot(action)
            if slot is not None:
                self.selected = slot
                return True
            if not self.can_move(action):
                return True
            action = ("page", action)
        if self.map_factory and action in ("g", "b", "z", "i"):
            if not self.route:
                return True
            if action == "i":
                self.source.inspect_map = not self.source.inspect_map
                return True
        if self.is_page_action(action):
            if on_page:
                on_page()
            if self.route:
                self.route.page.selected = self.selected
                if action == "escape":
                    self.route.back()
                else:
                    self.route.move(action[1])
                self._show_page()
            else:
                self.page = self.adjacent(action[1])
                slots = self.pages[self.page]
                self.selected = 4 if 4 in slots else min(slots)
        elif action in ("tab", "s-tab"):
            slots = sorted(self.pages[self.page])
            self.selected = slots[(slots.index(self.selected) + (1 if action == "tab" else -1)) % len(slots)]
        elif self.opens_node(action):
            if action != "enter":
                self.selected = action[1]
            self.open_link(tree, self.selected_link(tree))
        elif isinstance(action, tuple) and action[0] == "node":
            self.selected = action[1]
        elif action == "r":
            word = choice(list(tree.senses))
            tree.open(Link(word, choice(tree.senses[word])))
        elif action == "escape" and self.page != self.origin:
            self.page, self.selected = self.origin, self.origin_slot
        elif hasattr(self.source, "act") and self.source.act(action, tree):
            if action in ("g", "b", "x"):
                if self.route:
                    self.replay = self.route.trail
            else:
                self.replay = ()
            self.sync(tree, reset=True)
        else:
            return False
        return True

    def render(self, tree, progress, width, height):
        self.sync(tree)
        title = self.title(self.page) if callable(self.title) else self.title
        if height < 4:
            return [[(MUTED, clip(title, width), None)]] if height > 0 else []
        footer = []
        if self.route and self.source.inspect_map and height >= 7:
            footer = self.map_details(tree)[:height - 6]
            for i, row in enumerate(footer):
                if len(row) == 1:
                    style, text, action = row[0]
                    footer[i] = [(style, clip(text, width), action)]
            height -= len(footer)
        slots = self.pages[self.page]
        rows = [[] for _ in range(height)]

        def put(y, x, text, style, action=None):
            rows[y].append((x, text, style, action))

        def edge(y, left, right, direction, arrow):
            if self.can_move(direction):
                start = (width - 3) // 2
                put(y, 0, left + "─" * (start - 1), PANEL)
                put(y, start, arrow, ARROW, ("page", direction))
                put(y, start + 3, "─" * (width - start - 4) + right, PANEL)
            else:
                put(y, 0, left + "─" * (width - 2) + right, PANEL)

        edge(0, "╭", "╮", "up", " ↑ ")
        edge(-1, "╰", "╯", "down", " ↓ ")
        middle = height // 2
        for y in range(1, height - 1):
            for x, direction, arrow in ((0, "left", " ← "), (width - 3, "right", " → ")):
                if y == middle and self.can_move(direction):
                    put(y, x, arrow, ARROW, ("page", direction))
                else:
                    put(y, width - 1 if x else 0, "│", PANEL)
        if self.route:
            caption = f"({self.page[0]}, {self.page[1]})"
            if len(caption) > width - 51:
                caption = clip(caption, width - 51)
        else:
            pages = sorted(self.pages, key=lambda p: (p[1], p[0]))
            caption = f"Page {pages.index(self.page)+1}/{len(pages)}"
        if any(topic for _, topic in slots.values()):
            title += "  ·  * Topic"
        if len(self.pages) == 1 and len(slots) == 1 and not hasattr(self.source, "toolbar"):
            title += "  ·  No links here. Try Search or Random."
        if height >= 6:
            put(1, 2, clip(title, 14 if hasattr(self.source, "toolbar") else width - len(caption) - 6), GROUP)
            put(1, width - len(caption) - 2, caption, MUTED)
            if hasattr(self.source, "toolbar"):
                for x, label, action in self.source.toolbar(tree):
                    put(1, x, label, LABEL, action)

        first = 2 if height >= 6 else 1
        last = height - 2
        if last - first >= 10:
            first += 1
            last -= 1
        span = last - first
        rng = Random(f"{self.map_start[1]}/{self.page}")
        offsets = [rng.sample([-1, 0, 1], 3) for _ in range(3)]
        if self.page == CENTER:
            offsets[1] = [-1, 0, 1]
        for i, (link, topic) in sorted(slots.items()):
            row, col = divmod(i, 3)
            if height == 4 and row != self.selected // 3:
                continue
            start = max(4, width * col // 3 + 1)
            end = min(width - 4, width * (col + 1) // 3 - 1)
            label = " " + clip(("*" if topic else "") + self.link_label(tree, link), end - start - 4) + " "
            cells = get_cwidth(label)
            left = rng.randint(start + 1, end - cells - 1)
            if i == 4 and self.page == CENTER:
                left = (width - cells) // 2
            band = row * 3 + 1 + offsets[row][col]
            y = first + round(span * (band / 8 if span >= 8 else row / 2))
            state, _ = progress.exposure_status(link.word)
            style = STATUS_STYLES["new" if state == "new" else "explored"]
            if (link.word, link.sense) == self.current:
                style = OPEN
            action = ("node", i)
            if i == self.selected:
                put(y, left - 1, "›", GROUP, action)
                put(y, left + cells, "‹", GROUP, action)
            put(y, left, label, style, action)
        if span >= 8:
            for y in range(first + 1, last, 3):
                for x in range(5, width - 4, 8):
                    if all(x < start - 1 or x > start + get_cwidth(text) for start, text, *_ in rows[y]):
                        put(y, x, "·", "#304458")
        if self.route and self.route.page.notice and height >= 14:
            put(height - 2, 2, clip(self.route.page.notice, width - 4), MUTED)
        elif not self.route and len(self.pages) == 1 and len(slots) == 1 and hasattr(self.source, "empty_hint") and height >= 10:
            hint = self.source.empty_hint(tree)
            if hint:
                put(height - 2, 2, clip(hint, width - 4), MUTED)
        result = []
        for row in rows:
            line, cursor = [], 0
            for x, text, style, action in sorted(row):
                if x > cursor:
                    line.append(("", " " * (x - cursor), None))
                line.append((style, text, action))
                cursor = x + get_cwidth(text)
            result.append(line)
        return result + footer
