"""Offline E5 comparison for the standalone canvas. Run in the builder environment."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from vocabulary_machine import packs

PROBES = """08455525-n 09236472-n 02790795-n 04857348-n 05777468-n
03652230-n 07407383-n 00917783-v 02347796-v 00814485-a 00815538-s
01760804-s 00086161-r""".split()
MODEL = "intfloat/multilingual-e5-small"
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
OEWN_SHA256 = "126d271824ccfb57a991bbdfdf4d73b2662bda54b461a010b1aed83eb2a04597"
FILES = {
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    "onnx/model.onnx": "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
}


def sample():
    records = dict(packs.synsets())
    ids = set(PROBES)
    themes = set("forest woods tree wilderness jungle grove river water shore money finance bank loan fair dream voice speed slow briefly success desire sound".split())
    ids.update(k for k, r in records.items() if themes.intersection(r["members"]))
    for k in sorted(ids):
        for relation in ("hypernym", "hyponym", "similar", "mero_member", "also"):
            ids.update(records[k].get(relation, [])[:10])
    ids.update(Random(42).sample(sorted(records), 1000))
    return {k: records[k] for k in sorted(ids.intersection(records))}, records


def encode(texts, model):
    for filename, expected in FILES.items():
        with (model / filename).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise ValueError(f"{filename} does not match {MODEL} at {REVISION}")
    tokenizer = Tokenizer.from_file(str(model / "tokenizer.json"))
    tokenizer.padding = tokenizer.truncation = None
    tokenizer = tokenizer.compile()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 6
    session = ort.InferenceSession(str(model / "onnx/model.onnx"), options, providers=["CPUExecutionProvider"])
    vectors = np.empty((len(texts), 384), dtype=np.float32)
    # Tokenize in bounded chunks so a complete OEWN build does not retain all
    # token objects in memory at once. The model session stays loaded throughout.
    for chunk_start in range(0, len(texts), 512):
        chunk = texts[chunk_start:chunk_start + 512]
        tokens = tokenizer.encode_batch(chunk)
        order = sorted(range(len(tokens)), key=lambda i: sum(tokens[i].attention_mask))
        for start in range(0, len(order), 32):
            batch = order[start:start + 32]
            length = sum(tokens[batch[-1]].attention_mask)
            ids = np.full((len(batch), length), tokenizer.token_to_id("<pad>"), dtype=np.int64)
            mask = np.zeros_like(ids)
            for row, i in enumerate(batch):
                sequence = tokens[i].ids
                ids[row, :len(sequence)] = sequence
                mask[row, :len(sequence)] = 1
            states, = session.run(None, dict(input_ids=ids, attention_mask=mask,
                                             token_type_ids=np.zeros_like(ids)))
            pooled = (states * mask[:, :, None].astype(np.float32)).sum(axis=1)
            vectors[chunk_start + np.asarray(batch)] = pooled / np.linalg.norm(
                pooled, axis=1, keepdims=True)
    return vectors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("build/canvas/sample.json"))
    args = parser.parse_args()
    start = perf_counter()
    source = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
    with source.open("rb") as stream:
        dictionary_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    if dictionary_sha256 != OEWN_SHA256:
        raise ValueError(f"Dictionary archive is not the recorded OEWN 2026 release: {source}")
    records, dictionary = sample()
    variants = {}
    for key, record in records.items():
        text = "query: " + record["definition"][0]
        example = next((e for e in record.get("example", []) if isinstance(e, str)), "")
        names = ", ".join(record["members"][:3])
        parent = ", ".join(dictionary[p]["members"][0] for p in record.get("hypernym", [])[:2] if p in dictionary)
        context = f"query: {names}. {record['definition'][0]}."
        variants[key] = (text, text + " " + example if example else text,
                         context + (" " + parent if parent else ""))
    texts = list(dict.fromkeys(t for pair in variants.values() for t in pair))
    print(len(records), "meanings,", len(texts), "texts", flush=True)
    vectors = dict(zip(texts, encode(texts, args.model_root / MODEL), strict=True))
    keys = list(records)
    output = dict(model=MODEL, revision=REVISION, dictionary="OEWN 2026",
                  dictionary_sha256=dictionary_sha256, probes=PROBES)
    for column, name in enumerate(("definition", "example", "context")):
        matrix = np.stack([vectors[pair[column]] for pair in variants.values()])
        scores = matrix @ matrix.T
        np.fill_diagonal(scores, -np.inf)
        ranks = np.argsort(-scores, axis=1, kind="stable")[:, :240]
        output[name] = {k: [[keys[j], round(float(scores[i, j]), 5)] for j in ranks[i]]
                        for i, k in enumerate(keys)}
        for k in PROBES:
            print(name, k, records[k]["members"][0], [records[j]["members"][0] for j, _ in output[name][k][:5]])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, separators=(",", ":")), encoding="utf-8")
    print(args.output.stat().st_size, "bytes,", round(perf_counter() - start, 1), "seconds")


if __name__ == "__main__":
    main()
