"""Build official embedding-based OEWN sense neighbors and evaluate link recovery."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import re
from time import perf_counter

import numpy as np

from build_canvas_sample import MODEL, OEWN_SHA256, PROBES, REVISION, encode
from vocabulary_machine import packs

RELATIONS = ("hypernym", "similar", "also", "mero_member", "attribute", "entails", "causes")
CASES = list(dict.fromkeys([*PROBES, "08437235-n", "02095459-a", "01297005-s", "02577165-s"]))
OUT = Path("build/canvas")


def links(record):
    return {key for rel in RELATIONS for key in record.get(rel, ())}


def select(records):
    rng = Random(716)
    pool = set(rng.sample(sorted(records), 8000))
    queries = []
    for pos in ("noun", "verb", "adjective", "adverb"):
        eligible = [k for k in sorted(records) if packs.POS[k[-1]] == pos and links(records[k])]
        queries.extend(rng.sample(eligible, min(300, len(eligible))))
    pool.update(queries)
    pool.update(CASES)
    for key in queries + CASES:
        pool.update(links(records[key]))
    # Include ambiguous spellings and difficult negatives for qualitative review.
    pool.update(k for k, r in records.items() if set(r["members"]).intersection(
        {"bank", "river", "loan", "shore", "deposit", "money", "tree", "forest", "unwilling", "hesitant"}))
    return sorted(pool.intersection(records)), queries


def variants(record):
    gloss = " ".join(record["definition"])
    example = next((x for x in record.get("example", []) if isinstance(x, str)), "")
    return [gloss, (gloss + " " + example).strip(), record["members"][0] + ". " + gloss]


def study(model_root):
    start = perf_counter()
    with (packs.dictionary_dir() / "english-wordnet-2026-json.zip").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != OEWN_SHA256:
            raise ValueError("Expected OEWN 2026")
    records = dict(packs.synsets())
    keys, queries = select(records)
    text = [variants(records[k]) for k in keys]
    unique = list(dict.fromkeys(t for group in text for t in group))
    print(len(keys), "candidates,", len(queries), "queries,", len(unique), "texts", flush=True)
    OUT.mkdir(exist_ok=True, parents=True)
    digest = hashlib.sha256(json.dumps([REVISION, unique]).encode()).hexdigest()
    cache = OUT / f"{digest}.npy"
    if not cache.exists():
        np.save(cache, encode(["query: " + t for t in unique], model_root / MODEL))
    vec = dict(zip(unique, np.load(cache), strict=True))
    indices = {k: i for i, k in enumerate(keys)}
    ids = [indices[k] for k in queries + CASES]
    targets = [{indices[j] for j in links(records[k]) if j in indices} for k in queries]
    # Baseline uses binary token overlap with length normalization.
    tokens = [set(re.findall(r"[a-z]+", row[0].lower())) for row in text]
    postings = {}
    for i, words in enumerate(tokens):
        for w in words:
            postings.setdefault(w, []).append(i)
    lengths = np.sqrt([max(1, len(words)) for words in tokens])
    report = dict(model=MODEL, revision=REVISION, dictionary_sha256=OEWN_SHA256,
                  candidates=len(keys), queries=queries, methods={})
    preview = dict(model=MODEL, revision=REVISION, dictionary_sha256=OEWN_SHA256,
                   probes=CASES, methods={})
    members = [{w.casefold() for w in records[k]["members"]} for k in keys]
    different = [{j for j in group if members[i].isdisjoint(members[j])}
                 for i, group in zip(ids, targets)]
    for column, method in enumerate(("definition", "example", "headword", "overlap")):
        if method != "overlap":
            matrix = np.stack([vec[t[column]] for t in text])
            neighbors = {}
            for offset in range(0, len(keys), 128):
                block = matrix[offset:offset + 128] @ matrix.T
                for i, values in enumerate(block, offset):
                    values[i] = -np.inf
                    best = np.argpartition(-values, 32)[:32]
                    neighbors[keys[i]] = [keys[j] for j in sorted(best, key=lambda j: (-values[j], j))]
            preview["methods"][method] = neighbors
        ranks = []
        filtered = []
        details = {}
        for start_row in range(0, len(ids), 96):
            batch = ids[start_row:start_row + 96]
            if method == "overlap":
                scores = np.zeros((len(batch), len(keys)), dtype=np.float32)
                for row, i in enumerate(batch):
                    for w in tokens[i]:
                        scores[row, postings[w]] += 1
                scores /= lengths[batch, None] * lengths
            else:
                scores = matrix[batch] @ matrix.T
            for i, values in zip(batch, scores, strict=True):
                values[i] = -np.inf
                order = np.argsort(-values, kind="stable")
                if len(ranks) < len(queries):
                    expected = targets[len(ranks)]
                    eligible = different[len(ranks)]
                    if eligible:
                        top = []
                        for j in order:
                            if members[i].isdisjoint(members[j]) and values[j] > 0:
                                top.append(j)
                                if len(top) == 8:
                                    break
                        filtered.append(bool(eligible.intersection(top)))
                    ranks.append(next((r for r, j in enumerate(order[:8], 1)
                                       if j in expected and values[j] > 0), 0))
                else:
                    details[keys[i]] = [[keys[j], records[keys[j]]["members"][0],
                                         round(float(values[j]), 5)] for j in order[:20]]
        by_pos = {}
        for pos in ("noun", "verb", "adjective", "adverb"):
            sub = [r for k, r in zip(queries, ranks) if packs.POS[k[-1]] == pos]
            by_pos[pos] = [sum(bool(r) for r in sub), len(sub)]
        report["methods"][method] = dict(hits=sum(bool(r) for r in ranks),
            first=ranks.count(1), by_pos=by_pos, ranks=ranks, cases=details,
            without_shared_spelling=[sum(filtered), len(filtered)])
        print(method, sum(bool(r) for r in ranks), ranks.count(1), by_pos, sum(filtered), len(filtered), flush=True)
    report["seconds"] = round(perf_counter() - start, 1)
    (OUT / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (OUT / "study.json").write_text(json.dumps(preview, separators=(",", ":")), encoding="utf-8")
    print(report["seconds"], "seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    study(parser.parse_args().model_root)
