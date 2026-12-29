"""Reproduce the dashboard page study against the complete local OEWN pack."""

from functools import lru_cache
from itertools import cycle, islice
import json
from pathlib import Path
from random import Random
from statistics import mean

from check_relationships import component_sizes, scan
from vocabulary_machine.navigation_index import Incoming
from vocabulary_machine.navigation_map import DIRECTIONS, IncomingReader, MapSettings, NavigationMap
from vocabulary_machine.relationship_neighbors import RelationshipNeighbors
from vocabulary_machine.relationship_pack import DEFAULT_RELATIONSHIP_DIR, dictionary_records
from vocabulary_machine.word_tree import Link, representative_link

STARTS = """08455525-n 09236472-n 02790795-n 04857348-n 05777468-n 07755101-n
00590283-v 02187108-v 00815538-s 01760804-s 00086161-r 00162829-r""".split()
OUTPUT = Path("build/canvas/navigation-v2.json")


def spiral():
    for i, direction in enumerate(cycle(("right", "down", "left", "up"))):
        for _ in range(1 + i // 2):
            yield direction


def paths(steps):
    for direction in DIRECTIONS:
        yield direction, [direction] * steps
    yield "spiral", list(islice(spiral(), steps))
    yield "random", Random(716).choices(list(DIRECTIONS), k=steps)


class PackedSource(RelationshipNeighbors):
    """Use the validated lists in memory while keeping the dashboard's label resolution."""

    def __init__(self, keys, graph, method):
        self.keys = keys
        self.index = dict(zip(keys, graph, strict=True))
        self.method = method
        self.shuffle = False

    def sense_data(self, sense_id):
        return {"methods": {self.method: [self.keys[i] for i in self.index[sense_id]]}}


def walk(start, neighbors, settings, path, *, incoming=None, target=0):
    route = NavigationMap(start, neighbors, (), settings, incoming=incoming)
    senses = {link.sense for link in route.page.nodes.values()}
    words = {link.word for link in route.page.nodes.values()}
    union = set(senses)
    layouts = {tuple(route.page.nodes[i].sense for i in range(9))}
    empty = broken = same = streak = longest = 0
    resumed = reverse = deep = 0
    samples = []
    milestones = {}
    for step, direction in enumerate(path, 1):
        old = senses
        size = len(route.pages)
        page = route.move(direction)
        if (page.notice and not page.notice.startswith("Revisiting")) or len(page.nodes) != 9:
            raise ValueError((start, step, page.notice))
        layout = tuple(page.nodes[i].sense for i in range(9))
        senses = set(layout)
        if len(senses) != 9 or any(rank > 32 for _, rank in page.sources.values()):
            raise ValueError((start, step, page))
        broken += old.isdisjoint(senses)
        same += old == senses
        labels = [page.nodes[i].word for i in range(9)]
        if step <= 5 and start.sense == STARTS[0]:
            samples.append(labels)
        if len(route.pages) > size:
            empty += not set(labels).difference(words)
            resumed += page.resumed is not None
            reverse += len(page.incoming)
            deep += sum(rank > 8 for _, rank in page.sources.values())
            if target and not senses.difference(union):
                raise ValueError(f"Discovery stalled on step {step} at {len(union)}")
        streak = 0 if set(labels).difference(words) else streak + 1
        longest = max(longest, streak)
        words.update(labels)
        union.update(senses)
        layouts.add(layout)
        if step in (10, 100, 1000, 10000):
            milestones[step] = len(words)
        if target and len(union) == target:
            break
    if target and len(union) != target:
        raise ValueError("Did not visit the entire sense inventory")
    return dict(start=start.sense, steps=step, created=len(route.pages)-1,
                resumed=resumed, incoming=reverse, ranks_above_eight=deep,
                senses=len(union), words=len(words), layouts=len(layouts),
                fresh_pages_without_new_spelling=empty, longest_dry_run=longest,
                no_shared_sense=broken, same_senses=same, word_counts=milestones,
                samples=samples)


def summarize(runs):
    created = sum(r["created"] for r in runs)
    empty = sum(r["fresh_pages_without_new_spelling"] for r in runs)
    return dict(mean_words=round(mean(r["words"] for r in runs), 2),
                created=created, empty=empty, empty_pct=round(100 * empty / created, 2),
                no_shared=sum(r["no_shared_sense"] for r in runs),
                same=sum(r["same_senses"] for r in runs))


def study(records, keys, graph, method):
    source = PackedSource(keys, graph, method)
    index = Incoming(keys, method)
    for target_id, key in enumerate(keys):
        for parent, rank in index.references(key):
            if source.index[parent][rank-1] != target_id:
                raise ValueError("Rebuild the reverse index for this pack")
    incoming = IncomingReader(source, index, lambda sense: representative_link(records, sense))

    @lru_cache(maxsize=8192)
    def neighbors(link):
        return source.links_for(records, link)

    starts = [Link(records[k]["members"][0], k) for k in STARTS]
    root = keys.index(STARTS[0])
    reachable = {n: next(component_sizes([root], [row[:n] for row in graph]))
                 for n in (8, 32)}
    print(method, "reachable from forest by rank limit", reachable, flush=True)
    runs = []
    for label, path in paths(1000):
        for start in starts:
            runs.append(dict(path=label, **walk(start, neighbors, MapSettings(), path, incoming=incoming)))
        print(method, label, summarize(runs[-len(starts):]), flush=True)
    result = dict(reachable=reachable, runs=runs, summary=summarize(runs))
    result["full"] = walk(starts[0], neighbors, MapSettings(), ["right"] * len(keys),
                          incoming=incoming, target=len(keys))
    print(method, "all senses reached in", result["full"]["steps"], "moves", flush=True)
    if method == "headword":
        result["long"] = walk(starts[0], neighbors, MapSettings(), ["right"] * 10000, incoming=incoming)
        result["settings"] = {}
        for overlap in range(1, 4):
            for batch in range(1, 9):
                settings = MapSettings(overlap, batch)
                trials = [walk(start, neighbors, settings, path, incoming=incoming)
                          for _, path in paths(100) for start in starts]
                result["settings"][f"{overlap}/{batch}"] = summarize(trials)
            print("Compared all batches for overlap", overlap, flush=True)
    neighbors.cache_clear()
    return result


def main():
    records = dictionary_records()
    keys = sorted(records)
    graphs, audit = scan(DEFAULT_RELATIONSHIP_DIR, records, keys, 5, 32)
    if audit["valid"] != len(keys) or audit["unexpected"]:
        raise ValueError("Study requires a complete validated pack")
    report = {"candidate_set": audit["candidate_set_id"]}
    for method, graph in graphs.items():
        report[method] = study(records, keys, graph, method)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Saved", OUTPUT, flush=True)


if __name__ == "__main__":
    main()
