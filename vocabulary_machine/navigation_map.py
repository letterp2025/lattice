"""Build one Explore page at a time from an injected, ordered neighbor reader."""

from dataclasses import dataclass
from itertools import cycle

from .word_tree import Link


DIRECTIONS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
CENTER = (0, 0)
FIRST_SLOTS = (1, 3, 5, 7, 0, 2, 6, 8)
# Facing edge first, then the corresponding slots on the arriving page.
EDGES = {
    "right": ((5, 3), (2, 0), (8, 6)),
    "left": ((3, 5), (0, 2), (6, 8)),
    "up": ((1, 7), (0, 6), (2, 8)),
    "down": ((7, 1), (6, 0), (8, 2)),
}


@dataclass(frozen=True)
class MapSettings:
    overlap: int = 2
    batch: int = 1

    def __post_init__(self):
        if self.overlap not in (1, 2, 3) or self.batch not in range(1, 9):
            raise ValueError("Choose 1–3 shared words and 1–8 candidates per turn.")


@dataclass
class Page:
    nodes: dict[int, Link]
    sources: dict[int, tuple[Link, int]]
    shared: tuple[int, ...] = ()
    notice: str = ""
    selected: int = 4


class NavigationMap:
    """One map per starting sense, reader and configuration. Movement never opens a word."""

    def __init__(self, start, neighbors, inventory, settings=MapSettings()):
        self.neighbors = neighbors
        self.settings = settings
        self.inventory = cycle(inventory)
        self.point = CENTER
        self.trail = []
        self.pages = {CENTER: self._fill({4: start}, [start], FIRST_SLOTS)}

    @property
    def page(self):
        return self.pages[self.point]

    def _fill(self, nodes, anchors, slots):
        page = Page(nodes, {}, tuple(nodes) if self.point != CENTER else ())
        seen = {link.sense for link in nodes.values()}
        streams = []
        for anchor in anchors:
            try:
                links = self.neighbors(anchor)
            except (OSError, ValueError) as exc:
                page.notice = str(exc)
                continue
            if links:
                streams.append((anchor, enumerate(links, 1)))
            else:
                page.notice = f"No candidates for {anchor.word}"
        remaining = iter(slots)
        while streams:
            pending = []
            for origin, stream in streams:
                for _ in range(self.settings.batch):
                    candidate = next(stream, None)
                    if candidate is None:
                        break
                    rank, link = candidate
                    if link.sense in seen:
                        continue
                    slot = next(remaining, None)
                    if slot is None:
                        return page
                    nodes[slot] = link
                    page.sources[slot] = origin, rank
                    seen.add(link.sense)
                else:
                    pending.append((origin, stream))
            streams = pending
        if not page.sources and self.point != CENTER:
            page.notice = "New area · " + (page.notice or "no further links")
            for slot in remaining:
                link = next(self.inventory, None)
                if link is None:
                    break
                if link.sense not in seen:
                    nodes[slot] = link
                    seen.add(link.sense)
        if page.selected not in nodes:
            page.selected = min(nodes)
        return page

    def move(self, direction):
        dx, dy = DIRECTIONS[direction]
        x, y = self.point
        previous = self.page
        self.trail.append(direction)
        self.point = x + dx, y + dy
        if self.point not in self.pages:
            edge = [(src, dst) for src, dst in EDGES[direction] if src in previous.nodes]
            shared = {dst: previous.nodes[src] for src, dst in edge[:self.settings.overlap]}
            if not shared:
                shared[EDGES[direction][0][1]] = previous.nodes[previous.selected]
            slots = [slot for slot in range(9) if slot not in shared]
            self.pages[self.point] = self._fill(shared, list(shared.values()), slots)
        return self.page

    def back(self):
        if self.trail:
            dx, dy = DIRECTIONS[self.trail.pop()]
            x, y = self.point
            self.point = x - dx, y - dy
        return self.page


def build_map(tree, source, settings=MapSettings()):
    """Adapt the shared JSON source to the page builder without opening any nodes."""
    inventory = (tree.representative(key) for key in tree.records)
    return NavigationMap(Link(tree.pos.word, tree.pos.sense),
                         lambda link: source.links_for(tree.records, link), inventory, settings)
