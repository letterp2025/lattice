"""Build Lattice's static Explain/reference row for each OEWN word/POS record."""

import argparse
import gzip
import hashlib
import io
import json
import re
from pathlib import Path
from zipfile import ZipFile

from . import packs

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "DATA/dictionaries/oewn/2026/english-wordnet-2026-json.zip"
LEGACY = packs.ENGLISH
AUTHORED = packs.ENGLISH.with_name("en-oewn-authored.json")
OUTPUT = packs.ENGLISH.with_name("en-oewn-predefined.jsonl.gz")
POS_MAP = {
    "n": "noun", "n-1": "noun", "n-2": "noun",
    "v": "verb", "v-1": "verb", "v-2": "verb",
    "a": "adjective", "s": "adjective", "a-1": "adjective", "a-2": "adjective",
    "r": "adverb",
}
SOURCE = (
    "Lattice questions and answer choices, with sense references and dictionary text from Open English "
    "Wordnet 2026 core, by the Open English Wordnet team, derived from Princeton University "
    "WordNet. Licensed under CC BY 4.0, with underlying Princeton WordNet licence terms. "
    "https://en-word.net/"
)
PROMPTS = {
    "noun": "Explain what this noun means in your own words.",
    "verb": "Explain what it means to do this in your own words.",
    "adjective": "Explain what this adjective describes in your own words.",
    "adverb": "Explain what this adverb tells you in your own words.",
}


def exact_example(word, examples):
    """Use an OEWN example only when it contains this exact headword form."""
    if not isinstance(examples, list):
        return ""
    for example in examples:
        if isinstance(example, dict):
            example = example.get("text", "")
        if not isinstance(example, str) or not example.strip():
            continue
        pattern = r"(?<!\w)" + re.escape(word) + r"(?!\w)"
        if re.search(pattern, example, re.IGNORECASE):
            return example.strip()
    return ""


def stable_id(word, source_pos):
    digest = hashlib.sha256(f"{word}\0{source_pos}".encode("utf-8")).hexdigest()[:16]
    return f"oewn-{digest}"


def legacy_index(path=LEGACY, authored=AUTHORED):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = {}
    for source in (path, authored):
        source_data = data if Path(source) == Path(path) else json.loads(
            Path(source).read_text(encoding="utf-8"))
        for item in source_data.get("items", []):
            key = (item.get("word", "").casefold(), item.get("pos"))
            rows.setdefault(key, []).append(item)
    return data, rows


def build_rows(archive=ARCHIVE, legacy=LEGACY, authored=AUTHORED):
    metadata, old_items = legacy_index(legacy, authored)
    archive_sha256 = hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    entry_files = []
    synsets = {}
    with ZipFile(archive) as source:
        for name in source.namelist():
            if re.fullmatch(r"src/yaml/entries-.*\.json", name):
                entry_files.append((name, json.loads(source.read(name))))
            elif re.fullmatch(r"src/yaml/(noun|verb|adj|adv)\..*\.json", name):
                synsets.update(json.loads(source.read(name)))

    rows = []
    missing = []
    for _name, entries in sorted(entry_files):
        for word, poses in sorted(entries.items(), key=lambda pair: pair[0].casefold()):
            for source_pos, entry in sorted(poses.items()):
                pos = POS_MAP.get(source_pos)
                if not pos:
                    missing.append((word, source_pos, "unsupported part of speech"))
                    continue
                selected = None
                for sense in entry.get("sense", []):
                    synset_id = sense.get("synset")
                    record = synsets.get(synset_id, {})
                    definitions = [value.strip() for value in record.get("definition", [])
                                   if isinstance(value, str) and value.strip()]
                    if definitions:
                        selected = (synset_id, definitions[0], record.get("example", []))
                        break
                if selected is None:
                    missing.append((word, source_pos, "no sense with a definition"))
                    continue
                synset_id, meaning, examples = selected
                valid_senses = {sense.get("synset") for sense in entry.get("sense", [])}
                old = next((item for item in old_items.get((word.casefold(), pos), [])
                            if item.get("sense") in valid_senses
                            and item.get("oewn_pos", source_pos) == source_pos
                            and item["word"] == word), None)
                if old:
                    item = dict(old)
                    item["answer_formats"] = ["choose", "explain"]
                    item["oewn_pos"] = source_pos
                    item.setdefault("predefined_origin", "existing-authored-item")
                    item.setdefault("prompt", PROMPTS[pos])
                else:
                    item = {
                        "id": stable_id(word, source_pos),
                        "word": word,
                        "pos": pos,
                        "sense": synset_id,
                        "oewn_pos": source_pos,
                        "context": exact_example(word, examples),
                        "hint": "Try to describe the meaning in a short phrase.",
                        "meaning": meaning,
                        "prompt": PROMPTS[pos],
                        "answer_formats": ["explain"],
                        "predefined_origin": "OEWN-2026 first listed sense with a definition",
                    }
                rows.append(item)

    rows.sort(key=lambda item: (item["word"].casefold(), item["oewn_pos"], item["id"]))
    return {
        "language": "en",
        "version": "en-oewn-predefined-2026-2",
        "dictionary": "OEWN 2026 core",
        "source_archive_sha256": archive_sha256,
        "frequency": metadata.get("frequency", "Google Books via Norvig 61753219"),
        "source": SOURCE,
        "question_policy": "One static Explain item per OEWN word/POS record; authored multiple-choice items are retained.",
        "items": rows,
    }, missing


def write_pack(pack, output=OUTPUT):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    header = {key: value for key, value in pack.items() if key != "items"}
    with output.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=raw, mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps({"_type": "metadata", **header}, ensure_ascii=False) + "\n")
                for item in pack["items"]:
                    stream.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description="Prepare static question data for every OEWN word/POS record.")
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--legacy", type=Path, default=LEGACY)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    pack, missing = build_rows(args.archive, args.legacy)
    path = write_pack(pack, args.output)
    print(f"Predefined rows: {len(pack['items']):,}")
    print(f"Multiple-choice rows retained: {sum('choose' in i.get('answer_formats', []) for i in pack['items']):,}")
    print(f"Rows without a source definition: {len(missing):,}")
    print(f"Data file: {path}")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
