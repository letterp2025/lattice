"""Data packs supply words and senses. Ranks use exact headword forms."""

import json
import random
import re
import gzip
from bisect import bisect_left
from pathlib import Path
from zipfile import ZipFile

from .profile import read

ENGLISH = Path(__file__).parent / "packs/en.json"
OEWN_PREDEFINED = Path(__file__).parent / "packs/en-oewn-predefined.jsonl.gz"
BANDS = ("1", "2", "3", "4", "5", "unranked")
POS = {"n": "noun", "v": "verb", "a": "adjective", "s": "adjective", "r": "adverb"}


def band(rank):
    return BANDS[bisect_left((1000, 2000, 3000, 5000), rank)] if rank else "unranked"


def language_id(value):
    if not isinstance(value, str) or not re.fullmatch("[a-z]{2,8}(-[a-z0-9]{1,8})*", value):
        raise ValueError("Use a lowercase language tag such as en or en-au.")
    return value


def load(path=None):
    path = Path(path) if path else ENGLISH
    pack = read(path)
    if pack.get("status") == "draft":
        raise ValueError("Draft questions are restricted to ungraded review.")
    language_id(pack.get("language"))
    if not all(isinstance(pack.get(k), str) and pack[k].strip()
               for k in ("version", "dictionary", "frequency", "source")):
        raise ValueError("A pack needs version, dictionary, frequency and source.")
    ranks = {}
    for i, word in enumerate(path.with_suffix(".txt").read_text(encoding="utf-8").split(), 1):
        ranks.setdefault(word, i)
    seen = set()
    if not isinstance(pack.get("items"), list) or not pack["items"]:
        raise ValueError("Pack needs a list of reviewed items.")
    for item in pack["items"]:
        if isinstance(item, dict) and item.get("draft"):
            raise ValueError("Draft questions are restricted to ungraded review.")
        fields = ("id", "word", "pos", "sense", "context", "hint", "meaning")
        if not isinstance(item, dict) or not all(
                isinstance(item.get(k), str) and item[k].strip() for k in fields):
            raise ValueError(f"Each item needs {', '.join(fields)}.")
        if item["id"] in seen:
            raise ValueError(f"Duplicate item ID {item['id']}")
        seen.add(item["id"])
        wrong = item.get("distractors")
        if (not isinstance(wrong, list) or len(wrong) != 2
                or not all(isinstance(w, str) and w.strip() for w in wrong)
                or len(set([item["meaning"], *wrong])) != 3):
            raise ValueError("Each item needs two distinct distractors.")
        item["rank"] = ranks.get(item["word"])
        item["band"] = band(item["rank"])
    return pack, ranks


def load_oewn_predefined(path=OEWN_PREDEFINED):
    """Load the static, all-word OEWN question bank when its method is selected."""
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        header = json.loads(next(stream))
        if header.get("_type") != "metadata":
            raise ValueError("The predefined OEWN bank is missing its metadata header.")
        items = [json.loads(line) for line in stream if line.strip()]
    pack = {key: value for key, value in header.items() if key != "_type"}
    pack["items"] = items
    language_id(pack.get("language"))
    if not all(isinstance(pack.get(key), str) and pack[key].strip()
               for key in ("version", "dictionary", "frequency", "source")):
        raise ValueError("The predefined OEWN bank needs version and source metadata.")
    if len(items) != 136018:
        raise ValueError(f"Expected 136,018 OEWN word/POS items, found {len(items):,}.")
    ranks = {}
    for position, word in enumerate(ENGLISH.with_suffix(".txt").read_text(encoding="utf-8").split(), 1):
        ranks.setdefault(word.casefold(), position)
    seen = set()
    for item in items:
        fields = ("id", "word", "pos", "sense", "meaning", "prompt")
        if not isinstance(item, dict) or not all(
                isinstance(item.get(key), str) and item[key].strip() for key in fields):
            raise ValueError("Each predefined OEWN item needs an ID, word, POS, sense, meaning and prompt.")
        if item["id"] in seen:
            raise ValueError(f"Duplicate predefined OEWN item ID {item['id']}.")
        seen.add(item["id"])
        item["rank"] = ranks.get(item["word"].casefold())
        item["band"] = band(item["rank"])
    return pack, ranks


def sample(items, count, selected):
    """Shuffle without replacement, alternating available frequency bands."""
    pools = {}
    for item in items:
        if not selected or item["band"] == selected:
            pools.setdefault(item["band"], []).append(item)
    for pool in pools.values():
        random.shuffle(pool)
    result = []
    while pools and len(result) < count:
        for key in random.sample(list(pools), len(pools)):
            result.append(pools[key].pop())
            if not pools[key]:
                del pools[key]
            if len(result) == count:
                break
    return result


def dictionary_dir():
    # In a source checkout the archive lives outside the Python package.
    directory = Path(__file__).parent / "oewn"
    if not directory.exists():
        directory = directory.parent.parent / "DATA/dictionaries/oewn/2026"
    return directory


def synsets():
    with ZipFile(dictionary_dir() / "english-wordnet-2026-json.zip") as archive:
        for name in archive.namelist():
            if re.match(r"src/yaml/(noun|verb|adj|adv)\..*\.json$", name):
                yield from json.loads(archive.read(name)).items()


def lookup(word):
    for sense, entry in synsets():
        for member in entry.get("members", []):
            if isinstance(member, str) and member.casefold() == word.casefold():
                yield member, sense, entry
                break


def extra_practice(pack, ranks):
    """Extend daily practice with dictionary examples, never the assessment."""
    excluded = {item["word"] for item in pack["items"]}
    for sense, entry in synsets():
        examples = [e for e in entry.get("example", []) if isinstance(e, str)]
        for word in entry.get("members", []):
            if not isinstance(word, str) or word in excluded or word not in ranks:
                continue
            context = next((e for e in examples if word in e.lower().split()), None)
            if context and entry.get("definition"):
                excluded.add(word)
                yield {
                    "id": f"oewn-{sense}-{word}", "word": word, "sense": sense,
                    "dictionary_card": True,
                    "pos": POS[sense[-1]], "context": context, "rank": ranks[word],
                    "band": band(ranks[word]), "meaning": entry["definition"][0],
                    "hint": "Related words: " + ", ".join(
                        m for m in entry["members"] if isinstance(m, str) and m != word
                    ) if len(entry["members"]) > 1 else "Consider the word's role in the sentence.",
                    "source": "Open English Wordnet 2026 and Princeton WordNet, CC BY 4.0, https://en-word.net/",
                }
