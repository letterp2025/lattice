"""Build one Explore page at a time from an injected, ordered neighbor reader."""

from collections import OrderedDict
from dataclasses import dataclass, field
from itertools import chain, cycle, islice
from typing import ClassVar

from .navigation_index import load_index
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
    OVERLAP_CHOICES: ClassVar[tuple[int, ...]] = (1, 2, 3)
    BATCH_CHOICES: ClassVar[tuple[int, ...]] = tuple(range(1, 9))

    overlap: int = 2
    batch: int = 1

    def __post_init__(self):
        if self.overlap not in self.OVERLAP_CHOICES or self.batch not in self.BATCH_CHOICES:
            raise ValueError("Choose 1–3 shared words and 1–8 candidates per turn.")

    @classmethod
    def next_overlap(cls, current):
        index = cls.OVERLAP_CHOICES.index(current)
        return cls.OVERLAP_CHOICES[(index + 1) % len(cls.OVERLAP_CHOICES)]

    @classmethod
    def next_batch(cls, current):
        index = cls.BATCH_CHOICES.index(current)
        return cls.BATCH_CHOICES[(index + 1) % len(cls.BATCH_CHOICES)]


@dataclass
class Page:
    nodes: dict[int, Link]
    sources: dict[int, tuple[Link, int]]
    shared: tuple[int, ...] = ()
    notice: str = ""
    selected: int = 4
    incoming: set[int] = field(default_factory=set)
    resumed: int | None = None


class NavigationMap:
    """One map per starting sense, reader and configuration. Movement never opens a word."""

    def __init__(self, start, neighbors, inventory, settings=MapSettings(), *, incoming=None):
        self.neighbors = neighbors
        self.incoming = incoming
        self.pending = OrderedDict([(start.sense, start)])
        self.prune_at = 128
        self.settings = settings
        self.inventory = cycle(inventory)
        self.point = CENTER
        self.trail = []
        self.moves = []
        self.shown = {start.sense}
        self.pages = {CENTER: self._fill({4: start}, [start], FIRST_SLOTS)}

    @property
    def page(self):
        return self.pages[self.point]

    def _candidates(self, origin, page, repeats):
        """Yield unused senses in saved order, then incoming links with original ranks."""
        try:
            links = self.neighbors(origin)
            if not links:
                page.notice = f"No candidates for {origin.word}"
            for rank, link in enumerate(links, 1):
                item = origin, rank, link, False
                if link.sense in self.shown:
                    repeats.append(item)
                else:
                    yield item
            if self.incoming:
                for rank, link in self.incoming(origin, self.shown):
                    if link.sense not in self.shown:
                        yield origin, rank, link, True
        except FileNotFoundError:
            page.notice = f"Missing record for {origin.word}"
        except (OSError, ValueError):
            page.notice = f"Unreadable or invalid record for {origin.word}"
        # Once exhausted, this list cannot have new senses until the next pass.
        self.pending.pop(origin.sense, None)

    def _mix(self, anchors, page, repeats):
        streams = [self._candidates(origin, page, repeats) for origin in anchors]
        while streams:
            pending = []
            for stream in streams:
                for _ in range(self.settings.batch):
                    item = next(stream, None)
                    if item is None:
                        break
                    yield item
                else:
                    pending.append(stream)
            streams = pending

    def _prune(self):
        # Near exhaustion the unseen side is much smaller than the pending stack.
        # Keep the same branch order, discarding sources with no link to that side.
        if not isinstance(self.incoming, IncomingReader):
            return
        remaining = len(self.incoming.index.keys) - len(self.shown)
        if remaining > self.prune_at:
            return
        self.prune_at = remaining // 2
        try:
            useful = self.incoming.adjacent_to_unshown(self.shown)
        except (OSError, ValueError):
            return  # Fall back to the ordinary search if the local pack changed.
        self.pending = OrderedDict((key, link) for key, link in self.pending.items()
                                   if key in useful)

    def _fill(self, nodes, anchors, slots):
        page = Page(nodes, {}, tuple(nodes) if self.point != CENTER else ())
        present = {link.sense for link in nodes.values()}
        for link in nodes.values():
            if link.sense not in self.shown:
                self.shown.add(link.sense)
                self.pending[link.sense] = link
        repeats = []
        free = list(slots)

        def place(slot, item):
            origin, rank, link, reverse = item
            nodes[slot] = link
            present.add(link.sense)
            page.sources[slot] = origin, rank
            if reverse:
                page.incoming.add(slot)
            if link.sense not in self.shown:
                self.shown.add(link.sense)
                self.pending[link.sense] = link

        for item in self._mix(anchors, page, repeats):
            place(free.pop(0), item)
            if not free:
                return page
        if not page.sources and self.point != CENTER:
            # A branch can run dry even though another displayed sense has more links.
            self._prune()
            while self.pending:
                origin = next(reversed(self.pending.values()))
                branch_repeats = []
                stream = self._candidates(origin, page, branch_repeats)
                first = next(stream, None)
                if first is None:
                    continue
                if origin.sense not in present:
                    page.resumed = free.pop(0)
                    nodes[page.resumed] = origin
                    present.add(origin.sense)
                for slot, item in zip(free, chain([first], stream)):
                    place(slot, item)
                repeats.extend(branch_repeats)
                free = [i for i in free if i not in nodes]
                break
        for item in repeats:
            if not free:
                break
            if item[2].sense not in present:
                place(free.pop(0), item)
        if not page.sources and self.point != CENTER:
            page.notice = "New area - " + (page.notice or "no further links")
            for link in islice(self.inventory, 2 * len(free)):
                if link.sense in present:
                    continue
                nodes[free.pop(0)] = link
                present.add(link.sense)
                self.shown.add(link.sense)
                self.pending[link.sense] = link
                if not free:
                    break
        elif not self.pending and self.point != CENTER:
            page.notice = "Revisiting - available links explored"
            self.shown = present
            self.prune_at = 128
            self.pending = OrderedDict((link.sense, link) for link in nodes.values())
        if page.selected not in nodes:
            page.selected = min(nodes)
        return page

    def move(self, direction):
        dx, dy = DIRECTIONS[direction]
        x, y = self.point
        previous = self.page
        self.moves.append((direction, previous.selected))
        self.trail.append(direction)
        self.point = x + dx, y + dy
        if self.point not in self.pages:
            edge = [(src, dst) for src, dst in EDGES[direction] if src in previous.nodes]
            shared = {dst: previous.nodes[src] for src, dst in edge[:self.settings.overlap]}
            if not shared:
                shared[EDGES[direction][0][1]] = previous.nodes[previous.selected]
            anchors = list(shared.values())
            for side, (sx, sy) in DIRECTIONS.items():
                neighbor = self.pages.get((x + dx + sx, y + dy + sy))
                if neighbor and {n.sense for n in shared.values()}.isdisjoint(
                        n.sense for n in neighbor.nodes.values()):
                    dst = EDGES[side][0][0]
                    opposite = EDGES[side][0][1]
                    shared[dst] = neighbor.nodes.get(opposite, neighbor.nodes[neighbor.selected])
            slots = [slot for slot in range(9) if slot not in shared]
            self.pages[self.point] = self._fill(shared, anchors, slots)
        return self.page

    def back(self):
        if self.trail:
            self.moves.append(("back", self.page.selected))
            dx, dy = DIRECTIONS[self.trail.pop()]
            x, y = self.point
            self.point = x - dx, y - dy
        return self.page

    def replay_moves(self, moves):
        """Recreate even branches left via Back, which still affect later pages."""
        for direction, slot in moves:
            if slot not in self.page.nodes:
                raise ValueError("Saved selection is unavailable")
            self.page.selected = slot
            if direction == "back":
                self.back()
            else:
                self.move(direction)


class IncomingReader:
    """Only use an incoming edge if it is still present at its saved JSON rank."""

    def __init__(self, source, index, representative):
        self.source = source
        self.index = index
        self.representative = representative

    def outgoing(self, sense):
        data = self.source.sense_data(sense)
        return data["methods"].get(self.source.method) if data else None

    def adjacent_to_unshown(self, shown):
        candidates = set()
        for sense in self.index.ids.keys() - shown:
            ids = self.outgoing(sense)
            if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
                raise ValueError("Invalid outgoing list")
            candidates.update(ids)
            candidates.update(key for key, _ in self.index.references(sense))
        return candidates

    def __call__(self, origin, shown):
        for sense, rank in self.index.references(origin.sense):
            if sense in shown:
                continue
            ids = self.outgoing(sense)
            if isinstance(ids, list) and len(ids) >= rank and ids[rank-1] == origin.sense:
                yield rank, self.representative(sense)


def build_map(tree, source, settings=MapSettings()):
    """Adapt the shared JSON source to the page builder without opening any nodes."""
    inventory = (tree.representative(key) for key in tree.records)
    index = load_index(source, tree.records)

    def neighbors(link):
        links = source.links_for(tree.records, link)
        if not links and source.sense_data(link.sense) is None:
            raise FileNotFoundError(link.sense)
        return links

    return NavigationMap(Link(tree.pos.word, tree.pos.sense), neighbors, inventory, settings,
                         incoming=IncomingReader(source, index, tree.representative) if index else None)
