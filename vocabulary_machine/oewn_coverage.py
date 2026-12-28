"""Summarize predefined-question coverage against the OEWN lexical inventory."""

import argparse
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from zipfile import ZipFile

from . import packs

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "DATA/dictionaries/oewn/2026/english-wordnet-2026-json.zip"
RANKS = ROOT / "vocabulary_machine/packs/en.txt"
REPORT = ROOT / "DOCS/OFFLINE/METHOD-JUST-CREATE-IT-ONE-BY-ONE_COVERAGE.md"
ENTRY_FILE = re.compile(r"src/yaml/entries-.*\.json$")
POS_MAP = {
    "n": "noun", "n-1": "noun", "n-2": "noun",
    "v": "verb", "v-1": "verb", "v-2": "verb",
    "a": "adjective", "s": "adjective", "a-1": "adjective", "a-2": "adjective",
    "r": "adverb",
}


def load_ranks(path=RANKS):
    ranks = {}
    for position, word in enumerate(Path(path).read_text(encoding="utf-8").split(), 1):
        ranks.setdefault(word.casefold(), position)
    return ranks


def load_inventory(archive=ARCHIVE):
    """Return one row per OEWN lexical word/POS record (the release count unit)."""
    inventory = {}
    with ZipFile(archive) as source:
        names = sorted(name for name in source.namelist() if ENTRY_FILE.fullmatch(name))
        if not names:
            raise ValueError("OEWN archive has no lexical-entry JSON files.")
        for name in names:
            entries = json.loads(source.read(name))
            for word, poses in entries.items():
                for source_pos, entry in poses.items():
                    key = (word, source_pos)
                    if key in inventory:
                        raise ValueError(f"Duplicate OEWN lexical entry: {word} / {source_pos}")
                    inventory[key] = {
                        "word": word,
                        "source_pos": source_pos,
                        "pos": POS_MAP.get(source_pos),
                        "senses": {sense.get("synset") for sense in entry.get("sense", [])
                                   if sense.get("synset")},
                        "rank": None,
                        "band": "unranked",
                    }
    return inventory


def load_datasets(paths):
    items = []
    for path in paths:
        path = Path(path)
        if path.suffix == ".gz":
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                records = [json.loads(line) for line in stream if line.strip()]
            if not records or records[0].get("_type") != "metadata":
                raise ValueError(f"JSONL question dataset needs a metadata header: {path}")
            draft_pack = records[0].get("status") == "draft"
            rows = records[1:]
        else:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("items"), list):
                raise ValueError(f"Question dataset needs an items array: {path}")
            draft_pack = data.get("status") == "draft"
            rows = data["items"]
        for item in rows:
            if isinstance(item, dict):
                items.append((path.name, draft_pack, item))
    return items


def source_key(item, inventory, by_word):
    word = item.get("word")
    pos = item.get("pos")
    sense = item.get("sense")
    source_pos = item.get("oewn_pos")
    if not all(isinstance(value, str) and value.strip() for value in (word, pos, sense)):
        return None
    candidates = by_word.get(word.casefold(), [])
    exact = [key for key in candidates if key[0] == word]
    if exact:
        candidates = exact
    matches = [key for key in candidates
               if inventory[key]["pos"] == pos
               and (not source_pos or key[1] == source_pos)
               and sense in inventory[key]["senses"]]
    return matches[0] if len(matches) == 1 else None


def valid_choices(item):
    wrong = item.get("distractors")
    values = [item.get("meaning"), *(wrong if isinstance(wrong, list) else [])]
    return (isinstance(wrong, list) and len(wrong) == 2
            and all(isinstance(option, str) and option.strip() for option in wrong)
            and isinstance(item.get("meaning"), str) and item["meaning"].strip()
            and len({re.sub(r"\s+", " ", value).strip().casefold() for value in values}) == 3)


def complete_item(item):
    if item.get("draft"):
        return False
    base_fields = ("id", "word", "pos", "sense", "meaning")
    if not all(isinstance(item.get(field), str) and item[field].strip()
               for field in base_fields):
        return False
    if any(field in item and not isinstance(item[field], str) for field in ("context", "hint")):
        return False
    formats = item.get("answer_formats")
    if not isinstance(formats, list):
        if "distractors" in item:
            formats = ["choose", "explain"] if valid_choices(item) else []
        else:
            formats = ["explain"]
    return "explain" in formats or ("choose" in formats and valid_choices(item))


def summarize(inventory, datasets, ranks):
    by_word = defaultdict(list)
    for row in inventory.values():
        row["rank"] = ranks.get(row["word"].casefold())
        row["band"] = packs.band(row["rank"])
    for key in inventory:
        by_word[key[0].casefold()].append(key)

    by_source = defaultdict(list)
    choice_rows = defaultdict(list)
    reviewed_choice_sources = set()
    source_occurrences = Counter()
    source_item_ids = defaultdict(list)
    blocked = Counter()
    invalid = Counter()
    draft = Counter()
    duplicate_id_count = 0
    duplicate_ids = set()
    seen_ids = set()
    for dataset_name, draft_pack, item in datasets:
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            invalid["missing item ID"] += 1
        elif item_id in seen_ids:
            duplicate_id_count += 1
            duplicate_ids.add(item_id)
        else:
            seen_ids.add(item_id)

        key = source_key(item, inventory, by_word)
        if key is None:
            invalid["no exact OEWN word/POS/sense match"] += 1
            continue
        source_occurrences[key] += 1
        if isinstance(item_id, str) and item_id.strip():
            source_item_ids[key].append(item_id)
        if draft_pack or item.get("draft"):
            draft[key] += 1
            continue
        if item.get("blocked"):
            blocked[key] += 1
            continue
        if not complete_item(item):
            invalid["incomplete question data"] += 1
            continue
        by_source[key].append((dataset_name, item_id))
        if "choose" in item.get("answer_formats", ["choose", "explain"]) and valid_choices(item):
            choice_rows[key].append(item)

    data_covered = set(by_source)
    duplicate_sources = sum(max(0, count - 1) for count in source_occurrences.values())
    choice_sources = {key for key, rows in choice_rows.items()
                      if len(rows) == 1 and key not in blocked and source_occurrences[key] == 1
                      and not any(item_id in duplicate_ids for item_id in source_item_ids[key])}
    for key in choice_sources:
        item = choice_rows[key][0]
        if item.get("reviewed") is True or item.get("review_status") in ("reviewed", "approved"):
            reviewed_choice_sources.add(key)
    groups = {}
    for group in packs.BANDS:
        keys = [key for key, row in inventory.items() if row["band"] == group]
        done = sum(key in choice_sources for key in keys)
        data_done = sum(key in data_covered for key in keys)
        total = len(keys)
        remaining = total - done
        groups[group] = {
            "total": total,
            "covered": done,
            "remaining": remaining,
            "remaining_pct": 100 * remaining / total if total else 0.0,
            "data_items": data_done,
        }
    total = len(inventory)
    remaining = total - len(choice_sources)
    return {
        "total": total,
        "covered": len(choice_sources),
        "remaining": remaining,
        "covered_pct": 100 * len(choice_sources) / total if total else 0.0,
        "remaining_pct": 100 * remaining / total if total else 0.0,
        "data_covered": len(data_covered),
        "data_covered_pct": 100 * len(data_covered) / total if total else 0.0,
        "choice_ready": len(choice_sources),
        "choice_remaining": remaining,
        "choice_ready_pct": 100 * len(choice_sources) / total if total else 0.0,
        "reviewed_choice_ready": len(reviewed_choice_sources),
        "blocked_items": sum(blocked.values()),
        "next_item": next(({
            "word": inventory[key]["word"],
            "pos": inventory[key]["pos"] or inventory[key]["source_pos"],
            "source_pos": inventory[key]["source_pos"],
        } for key in inventory if key not in choice_sources), None),
        "groups": groups,
        "draft_items": sum(draft.values()),
        "invalid_items": sum(invalid.values()),
        "invalid_reasons": invalid,
        "duplicate_item_ids": duplicate_id_count,
        "duplicate_source_items": duplicate_sources,
        "dataset_count": len({name for name, _, _ in datasets}),
    }


def render(report, dataset_paths, archive=ARCHIVE):
    lines = [
        "# METHOD-JUST-CREATE-IT-ONE-BY-ONE coverage",
        "",
        f"- Generated: {date.today().isoformat()}",
        f"- OEWN source: `{Path(archive).name}`",
        f"- OEWN archive SHA-256: `{hashlib.sha256(Path(archive).read_bytes()).hexdigest()}`",
        f"**Question datasets checked:** {', '.join(f'`{Path(p).name}`' for p in dataset_paths)}",
        "",
        "> Multiple-choice-ready means exactly one complete, non-draft, non-blocked item maps to an exact OEWN word/POS/synset and has one meaning plus two distinct distractors. The checker does not establish that choices are plausible or unambiguous. Review metadata is counted only when an item has `reviewed: true` or `review_status: reviewed|approved`.",
        "",
        "## Multiple-choice coverage",
        "",
        f"- OEWN inventory: **{report['total']:,}** word/POS records",
        f"- Multiple-choice-ready items: **{report['covered']:,} / {report['total']:,} ({report['covered_pct']:.4f}%)**",
        f"- Remaining: **{report['remaining']:,} ({report['remaining_pct']:.4f}%)**",
        f"- Items without a unique, complete multiple-choice set: **{report['remaining']:,}**",
        f"- Multiple-choice items with explicit review metadata: **{report['reviewed_choice_ready']:,}**",
        f"- Explain/reference data present: **{report['data_covered']:,} / {report['total']:,} ({report['data_covered_pct']:.4f}%)**; this does not count toward multiple-choice coverage",
        f"- Draft items: **{report['draft_items']:,}**",
        f"- Blocked items: **{report['blocked_items']:,}**",
        f"- Invalid items: **{report['invalid_items']:,}**",
        f"- Duplicate item IDs: **{report['duplicate_item_ids']:,}**",
        f"- Duplicate source mappings: **{report['duplicate_source_items']:,}**",
        "",
        "## Coverage by frequency band",
        "",
        "| Band/group | Inventory | MC-ready | MC remaining | % remaining | Explain/reference data |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for band, row in report["groups"].items():
        lines.append(f"| {band} | {row['total']:,} | {row['covered']:,} | {row['remaining']:,} | {row['remaining_pct']:.4f}% | {row['data_items']:,} |")
    lines += ["", "## Data issues", ""]
    if report["invalid_reasons"]:
        for reason, count in sorted(report["invalid_reasons"].items()):
            lines.append(f"- {reason}: **{count:,}**")
    else:
        lines.append("- No malformed or unmapped dataset rows detected. Missing multiple-choice items are counted above.")
    next_item = report["next_item"]
    lines += ["", "## Next source item", ""]
    if next_item:
        lines.append(f"- `{next_item['word']}` ({next_item['pos']}; OEWN POS `{next_item['source_pos']}`)")
    else:
        lines.append("- None. Every inventory item has a unique, structurally complete multiple-choice item.")
    lines += [
        "",
        "The checker compares the full OEWN inventory internally and keeps this report concise.",
        "Regenerate the static bank with `python -m vocabulary_machine.oewn_predefined`.",
        "Refresh this report with `python -m vocabulary_machine.oewn_coverage`.",
        "",
    ]
    return "\n".join(lines)


def default_datasets():
    pack_dir = ROOT / "vocabulary_machine/packs"
    complete = pack_dir / "en-oewn-predefined.jsonl.gz"
    if complete.exists():
        return [complete]
    paths = [pack_dir / "en.json"]
    paths.extend(sorted(pack_dir.glob("en-oewn-predefined-*.json")))
    return paths


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check predefined question coverage against OEWN.")
    parser.add_argument("--dataset", action="append", type=Path,
                        help="Question dataset to include (repeat for multiple files). Defaults to the current predefined OEWN bank.")
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--ranks", type=Path, default=RANKS)
    parser.add_argument("--report", type=Path, default=REPORT)
    args = parser.parse_args(argv)
    dataset_paths = args.dataset or default_datasets()
    inventory = load_inventory(args.archive)
    datasets = load_datasets(dataset_paths)
    report = summarize(inventory, datasets, load_ranks(args.ranks))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render(report, dataset_paths, args.archive), encoding="utf-8")
    print(f"Multiple-choice coverage: {report['covered']:,}/{report['total']:,} ({report['covered_pct']:.4f}%)")
    print(f"Multiple-choice items remaining: {report['remaining']:,} ({report['remaining_pct']:.4f}%)")
    print(f"Explain/reference data present: {report['data_covered']:,}/{report['total']:,}")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
