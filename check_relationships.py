"""Audit an existing full OEWN relationship pack without rebuilding or changing it."""

import argparse
from array import array
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from time import perf_counter

from vocabulary_machine.relationship_pack import (
    DEFAULT_RELATIONSHIP_DIR, INPUT_METHODS, NEIGHBOR_COUNT, candidate_set_id,
    dictionary_records, relationship_record,
)


def status(message):
    print(message, flush=True)


def validate(data, expected, indices, unresolved):
    errors = []
    for field, value in expected.items():
        if field != "methods" and data.get(field) != value:
            errors.append(field)
    methods = data.get("methods")
    if not isinstance(methods, dict):
        return errors + ["methods"]
    if methods.keys() != set(INPUT_METHODS):
        errors.append("method names")
    source = expected["source"]["sense_id"]
    for method in INPUT_METHODS:
        ids = methods.get(method)
        if not isinstance(ids, list):
            errors.append(f"{method} missing or invalid list")
            continue
        if len(ids) != NEIGHBOR_COUNT:
            errors.append(f"{method} count")
        unknown = sum(not isinstance(key, str) or key not in indices for key in ids)
        if unknown:
            unresolved[method] += unknown
            errors.append(f"{method} unknown ID")
        elif len(set(ids)) != len(ids):
            errors.append(f"{method} duplicate")
        if source in ids:
            errors.append(f"{method} self link")
    return errors


def read_record(path):
    try:
        data = json.loads(path.read_bytes())
        if not isinstance(data, dict):
            raise ValueError("expected JSON object")
        return data, None
    except (OSError, ValueError, RecursionError) as exc:
        return None, str(exc)


def read_batches(directory, keys, names, workers):
    # Bound queued reads and decoded data even on Python versions with eager map().
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for start in range(0, len(keys), 512):
            batch = keys[start:start + 512]
            paths = (directory / f"{key}.json" for key in batch if f"{key}.json" in names)
            results = pool.map(read_record, paths)
            for key in batch:
                yield next(results) if f"{key}.json" in names else (None, None)


def scan(directory, records, keys, interval, workers):
    indices = {key: i for i, key in enumerate(keys)}
    candidate_id = candidate_set_id(keys)
    status(f"Checking filenames in {directory}")
    names = {path.name for path in directory.iterdir() if path.suffix.lower() == ".json"}
    extra = sorted(names.difference(f"{key}.json" for key in keys))
    graphs = {method: [()] * len(keys) for method in INPUT_METHODS}
    unresolved = Counter(dict.fromkeys(INPUT_METHODS, 0))
    issues = Counter()
    examples = []
    valid = complete = missing = invalid = 0
    status(f"Scanning {len(names):,} JSON files with {workers} readers")
    started = last = perf_counter()
    results = read_batches(directory, keys, names, workers)
    for i, (data, error) in enumerate(results):
        key = keys[i]
        name = f"{key}.json"
        if name not in names:
            errors = ["missing"]
            missing += 1
        elif error:
            errors = ["unreadable or malformed JSON"]
            invalid += 1
        else:
            expected = relationship_record(key, records[key], {}, candidate_id, len(keys),
                                           complete=True)
            errors = validate(data, expected, indices, unresolved)
            complete += data.get("candidate_set") == expected["candidate_set"]
            if not errors:
                for method, graph in graphs.items():
                    graph[i] = array("I", map(indices.__getitem__, data["methods"][method]))
                valid += 1
            invalid += bool(errors)
        if errors:
            if not issues:
                status(f"First issue at {name}: {error or ', '.join(errors)}")
            issues.update(errors)
            if len(examples) < 10:
                examples.append({"file": name, "errors": errors, "detail": error})
        now = perf_counter()
        done = i + 1
        if now - last >= interval or done == len(keys):
            rate = done / max(now - started, 0.001)
            status(f"Scan {done:,}/{len(keys):,} ({done/len(keys):.1%}) | {valid:,} valid, "
                   f"{missing:,} missing, {invalid:,} invalid | {rate:,.0f} senses/s | "
                   f"elapsed {now-started:.0f}s | ETA {(len(keys)-done)/rate:.0f}s")
            last = now
    return graphs, {
        "expected": len(keys), "json_files": len(names), "valid": valid,
        "missing": missing, "invalid": invalid, "unexpected": len(extra),
        "unexpected_examples": extra[:10], "issue_counts": issues, "examples": examples,
        "candidate_set_id": candidate_id, "matching_candidate_sets": complete,
        "unresolved_ids": unresolved, "neighbors_per_method": NEIGHBOR_COUNT,
    }


def finish_order(graph):
    """Iterative DFS postorder for the first pass of Kosaraju's algorithm."""
    seen = bytearray(len(graph))
    order = []
    for root in range(len(graph)):
        if seen[root]:
            continue
        seen[root] = 1
        stack = [(root, iter(graph[root]))]
        while stack:
            node, children = stack[-1]
            for child in children:
                if not seen[child]:
                    seen[child] = 1
                    stack.append((child, iter(graph[child])))
                    break
            else:
                order.append(node)
                stack.pop()
    return order


def component_sizes(roots, *graphs):
    seen = bytearray(len(graphs[0]))
    for root in roots:
        if seen[root]:
            continue
        size = 0
        seen[root] = 1
        stack = [root]
        while stack:
            node = stack.pop()
            size += 1
            for graph in graphs:
                for child in graph[node]:
                    if not seen[child]:
                        seen[child] = 1
                        stack.append(child)
        yield size


def connectivity(method, graph, start):
    status(f"{method}: indexing incoming links")
    reverse = [array("I") for _ in graph]
    for node, links in enumerate(graph):
        for child in links:
            reverse[child].append(node)
    status(f"{method}: checking reachability and weak components")
    reachable = next(component_sizes([start], graph))
    weak = list(component_sizes(range(len(graph)), graph, reverse))
    status(f"{method}: checking strongly connected components")
    strong = list(component_sizes(reversed(finish_order(graph)), reverse))
    status(f"{method}: {len(weak):,} weak, {len(strong):,} strong, "
           f"{reachable:,}/{len(graph):,} reachable from start including itself")
    return {
        "edges": sum(map(len, graph)), "no_incoming": sum(not links for links in reverse),
        "no_outgoing": sum(not links for links in graph), "isolated": weak.count(1),
        "weak_components": len(weak), "largest_weak": max(weak),
        "strong_components": len(strong), "largest_strong": max(strong),
        "reachable_including_start": reachable,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relationship-dir", type=Path, default=DEFAULT_RELATIONSHIP_DIR)
    parser.add_argument("--report", type=Path, default=Path("build/canvas/relationship-check.json"))
    parser.add_argument("--interval", type=int, default=5, help="Seconds between scan updates")
    parser.add_argument("--workers", type=int, default=16, help="Concurrent file readers")
    parser.add_argument("--start", default="08455525-n", help="Reachability origin (default forest n1)")
    args = parser.parse_args()
    if args.interval < 1 or args.workers < 1 or not args.relationship_dir.is_dir():
        parser.error("Expected positive interval and workers, and an existing relationship directory")
    if args.report.resolve().is_relative_to(args.relationship_dir.resolve()):
        parser.error("Save the report outside the relationship pack")
    started = perf_counter()
    status("Verifying OEWN 2026 archive and loading sense IDs")
    records = dictionary_records()
    keys = sorted(records)
    if args.start not in records:
        parser.error(f"Unknown start sense {args.start}")
    status(f"Expected {len(keys):,} records, {NEIGHBOR_COUNT} links per method")
    graphs, report = scan(args.relationship_dir, records, keys, args.interval, args.workers)
    del records
    report["start"] = args.start
    report["connectivity"] = {}
    for method in INPUT_METHODS:
        report["connectivity"][method] = connectivity(method, graphs.pop(method), keys.index(args.start))
    passed = report["valid"] == len(keys) and not report["unexpected"]
    report["integrity_passed"] = passed
    report["elapsed_seconds"] = round(perf_counter() - started, 2)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    status(f"Integrity {'PASS' if passed else 'FAIL'} in {report['elapsed_seconds']}s | "
           f"{report['unexpected']} unexpected files | Report: {args.report}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
