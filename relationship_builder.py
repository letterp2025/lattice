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
from vocabulary_machine import packs, profile

RELATIONS = ("hypernym", "similar", "also", "mero_member", "attribute", "entails", "causes")
CASES = list(dict.fromkeys([*PROBES, "08437235-n", "02095459-a", "01297005-s", "02577165-s"]))
OUT = Path("build/canvas")
ROOT = Path(__file__).resolve().parent
DEFAULT_RELATIONSHIP_DIR = ROOT / "DATA/languages/en/vocabulary/relationships/oewn-2026"
SUBJECT_ID = "english"
SUBMODULE_ID = "vocabulary"
LANGUAGE_ID = "en"
EMBEDDING_METHOD_ID = "e5-cosine-neighbors-v1"
INPUT_METHODS = ("definition", "example", "headword")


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


def dictionary_records():
    with (packs.dictionary_dir() / "english-wordnet-2026-json.zip").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != OEWN_SHA256:
            raise ValueError("Expected OEWN 2026")
    return dict(packs.synsets())


def candidate_vectors(records, model_root):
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
    return keys, queries, text, vec


def target_senses(records, word=None, sense_id=None):
    if sense_id:
        if sense_id not in records:
            raise ValueError(f"Unknown OEWN sense ID: {sense_id}")
        return [sense_id]
    folded = word.casefold()
    matches = [key for key, record in records.items()
               if any(member.casefold() == folded for member in record["members"])]
    if not matches:
        raise ValueError(f"OEWN has no exact spelling {word!r}.")
    return sorted(matches)


def active_profile(explicit):
    return profile.select(explicit) if explicit else profile.active_root()


def relationship_output(explicit_dir, explicit_profile):
    root = active_profile(explicit_profile)
    saved = profile.relationship_directory(root, SUBJECT_ID, SUBMODULE_ID) if root else None
    if explicit_dir:
        if root is None:
            raise ValueError("A custom relationship folder requires an active profile or --profile PATH.")
        return explicit_dir.expanduser().resolve(), root, True
    if saved:
        return saved.resolve(), root, False
    return DEFAULT_RELATIONSHIP_DIR, root, False


def build_relationships(model_root, word=None, sense_id=None, output_dir=None, profile_root=None,
                        save_override=False):
    started = perf_counter()
    records = dictionary_records()
    targets = target_senses(records, word=word, sense_id=sense_id)
    keys, _, text, vec = candidate_vectors(records, model_root)
    target_text = {key: variants(records[key]) for key in targets}
    missing = list(dict.fromkeys(t for group in target_text.values() for t in group if t not in vec))
    target_vec = {}
    if missing:
        digest = hashlib.sha256(json.dumps([REVISION, missing]).encode()).hexdigest()
        cache = OUT / "queries" / f"{digest}.npy"
        cache.parent.mkdir(exist_ok=True, parents=True)
        if not cache.exists():
            np.save(cache, encode(["query: " + t for t in missing], model_root / MODEL))
        target_vec = dict(zip(missing, np.load(cache), strict=True))

    matrices = {method: np.stack([vec[group[index]] for group in text])
                for index, method in enumerate(INPUT_METHODS)}
    key_index = {key: index for index, key in enumerate(keys)}
    candidate_digest = hashlib.sha256("\n".join(keys).encode()).hexdigest()
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for key in targets:
        methods = {}
        for column, method in enumerate(INPUT_METHODS):
            query_text = target_text[key][column]
            query_vector = vec.get(query_text, target_vec.get(query_text))
            scores = matrices[method] @ query_vector
            if key in key_index:
                scores[key_index[key]] = -np.inf
            order = np.argsort(-scores, kind="stable")[:32]
            methods[method] = [keys[index] for index in order]
        record = records[key]
        data = {
            "schema": 1,
            "learning_scope": {
                "subject_id": SUBJECT_ID,
                "submodule_id": SUBMODULE_ID,
                "language_id": LANGUAGE_ID,
            },
            "source": {
                "dictionary_id": "oewn",
                "dictionary_version": "2026",
                "dictionary_sha256": OEWN_SHA256,
                "source_url": "https://en-word.net/",
                "release_url": "https://github.com/globalwordnet/english-wordnet/releases/tag/2026-edition",
                "attribution": "Open English Wordnet 2026 core, by the Open English Wordnet team, derived from Princeton University WordNet.",
                "license": "CC BY 4.0; underlying Princeton University WordNet licence terms apply.",
                "sense_id": key,
                "members": record["members"],
                "pos": packs.POS[key[-1]],
                "definition": record["definition"],
            },
            "builder": {
                "method_id": EMBEDDING_METHOD_ID,
                "model": MODEL,
                "revision": REVISION,
                "similarity": "cosine",
            },
            "candidate_set": {
                "id": f"oewn-2026-{candidate_digest[:16]}",
                "size": len(keys),
                "complete": False,
            },
            "methods": methods,
        }
        path = output_dir / f"{key}.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(path)
        print(path)
    if save_override and profile_root:
        profile.save_relationship_directory(profile_root, SUBJECT_ID, SUBMODULE_ID, output_dir)
    print(f"Wrote {len(written)} sense files in {perf_counter() - started:.1f}s")


def evaluate(model_root):
    start = perf_counter()
    records = dictionary_records()
    keys, queries, text, vec = candidate_vectors(records, model_root)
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
    members = [{w.casefold() for w in records[k]["members"]} for k in keys]
    different = [{j for j in group if members[i].isdisjoint(members[j])}
                 for i, group in zip(ids, targets)]
    for column, method in enumerate(("definition", "example", "headword", "overlap")):
        if method != "overlap":
            matrix = np.stack([vec[t[column]] for t in text])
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
    print(report["seconds"], "seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--word", help="Build files for every OEWN meaning of this exact spelling.")
    mode.add_argument("--sense-id", help="Build one OEWN synset, such as 08455525-n.")
    mode.add_argument("--evaluate", action="store_true", help="Run the broader quality study.")
    parser.add_argument("--relationship-dir", type=Path,
                        help="Override the relationship folder and save it to the selected profile.")
    parser.add_argument("--profile", type=Path, help="Profile whose English/Vocabulary data path is used.")
    args = parser.parse_args()
    if args.evaluate:
        if args.relationship_dir or args.profile:
            parser.error("--evaluate does not use a profile-specific relationship folder.")
        evaluate(args.model_root)
    else:
        try:
            output_dir, root, custom = relationship_output(args.relationship_dir, args.profile)
            build_relationships(args.model_root, word=args.word, sense_id=args.sense_id,
                                output_dir=output_dir, profile_root=root, save_override=custom)
        except (OSError, ValueError) as error:
            parser.error(str(error))
