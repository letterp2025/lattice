"""Shared OEWN relationship record format for offline generation and inspection."""

import hashlib
from pathlib import Path

from . import packs

MODEL = "intfloat/multilingual-e5-small"
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
OEWN_SHA256 = "126d271824ccfb57a991bbdfdf4d73b2662bda54b461a010b1aed83eb2a04597"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RELATIONSHIP_DIR = ROOT / "DATA/languages/en/vocabulary/relationships/oewn-2026"
SUBJECT_ID = "english"
SUBMODULE_ID = "vocabulary"
LANGUAGE_ID = "en"

NEIGHBOR_COUNT = 32
EMBEDDING_METHOD_ID = "e5-cosine-neighbors-v1"
INPUT_METHODS = ("definition", "example", "headword")


def dictionary_records():
    with (packs.dictionary_dir() / "english-wordnet-2026-json.zip").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != OEWN_SHA256:
            raise ValueError("Expected OEWN 2026")
    return dict(packs.synsets())


def candidate_set_id(sorted_keys):
    digest = hashlib.sha256("\n".join(sorted_keys).encode()).hexdigest()
    return f"oewn-2026-{digest[:16]}"


def relationship_record(key, record, methods, candidate_id, candidate_size, *, complete):
    return {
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
            "id": candidate_id,
            "size": candidate_size,
            "complete": complete,
        },
        "methods": methods,
    }
