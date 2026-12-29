"""Review E5 neighborhoods using Lattice's real Explore Graph screen."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random

from preview_canvas import capture
from vocabulary_machine import packs, profile
from vocabulary_machine.canvas_panel import CanvasPanel, arrange, dictionary_pages
from vocabulary_machine.explore import explore
from vocabulary_machine.word_tree import Link

ROOT = Path(__file__).resolve().parent
DEFAULT_RELATIONSHIP_DIR = ROOT / "DATA/languages/en/vocabulary/relationships/oewn-2026"
SUBJECT_ID = "english"
SUBMODULE_ID = "vocabulary"
METHODS = {"definition": "Gloss", "example": "Example", "headword": "Word", "dictionary": "OEWN"}


def relationship_dir():
    root = profile.active_root()
    if root:
        saved = profile.relationship_directory(root, SUBJECT_ID, SUBMODULE_ID)
        if saved:
            return saved.resolve()
    return DEFAULT_RELATIONSHIP_DIR


class Neighbors:
    extra_keys = ("v", "p", "x")

    def __init__(self):
        self.directory = relationship_dir()
        self.data = {}
        source = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
        with source.open("rb") as stream:
            self.dictionary_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        self.method = "headword"
        self.shuffle = False
        self.probe = 0
        self.probes = sorted(path.stem for path in self.directory.glob("*.json"))

    def sense_data(self, sense_id):
        if sense_id not in self.data:
            path = self.directory / f"{sense_id}.json"
            if not path.is_file():
                self.data[sense_id] = None
            else:
                data = json.loads(path.read_text(encoding="utf-8"))
                source = data.get("source", {})
                scope = data.get("learning_scope", {})
                if (source.get("dictionary_sha256") != self.dictionary_sha256
                        or source.get("sense_id") != sense_id
                        or scope != {"subject_id": SUBJECT_ID, "submodule_id": SUBMODULE_ID,
                                     "language_id": "en"}):
                    raise ValueError(f"Relationship file does not match this English/Vocabulary OEWN pack: {path}")
                self.data[sense_id] = data
        return self.data[sense_id]

    def toolbar(self, tree):
        controls = [(29, "X Input", "x")]
        if self.probes:
            controls.append((39, "P Next", "p"))
        data = self.sense_data(tree.pos.sense)
        if data and data.get("methods", {}).get(self.method):
            controls.append((17, "V Shuffle" if not self.shuffle else "V Rank", "v"))
        return controls

    def __call__(self, tree):
        data = self.sense_data(tree.pos.sense)
        keys = data.get("methods", {}).get(self.method) if data else None
        if not keys:
            return dictionary_pages(tree)
        links = []
        seen = {tree.pos.sense}
        for key in keys:
            if key in seen:
                continue
            seen.add(key)
            members = tree.records[key]["members"]
            word = tree.pos.word if tree.pos.word in members else next(iter(members), None)
            if word:
                links.append((Link(word, key), False))
        if self.shuffle:
            Random(tree.pos.sense).shuffle(links)
        return arrange(tree, links), "E5 · " + METHODS[self.method]

    def act(self, action, tree):
        if action == "v":
            self.shuffle = not self.shuffle
        elif action == "x":
            methods = list(METHODS)
            self.method = methods[(methods.index(self.method) + 1) % len(methods)]
        elif action == "p":
            if not self.probes:
                return False
            self.probe = (self.probe + 1) % len(self.probes)
            key = self.probes[self.probe]
            names = tree.records[key]["members"]
            tree.open(Link("bank" if "bank" in names else names[0], key))
        else:
            return False
        return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--word", default="forest", help="Exact OEWN spelling")
    args = parser.parse_args()
    if args.capture:
        capture(args.capture, Neighbors, [
            ("ranked", "v"), ("shuffled", "v"), ("restored", "x"),
            ("dictionary", "x"), ("definition", "x"), ("example", "p"),
            ("river", "click:All 18 meanings"), ("meanings", "\x1b[6~"), ("scrolled", "\x1b[F"),
            ("last", "\x1b[H"), ("first", "\x1b[B\x1b[B\x1b[B"),
            ("selected", "\r"), ("institution", "p"), ("finance", "t"),
            ("hidden", "e"), ("answer", "A place for banking.\r"),
            ("compare", "3"), ("rated", "h"), ("history", "finish"),
        ])
    else:
        explore(start=args.word, canvas=CanvasPanel(Neighbors()))
