"""Review E5 neighborhoods using Lattice's real Explore Graph screen."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random

from preview_canvas import capture
from vocabulary_machine import packs
from vocabulary_machine.canvas_panel import CanvasPanel, arrange, dictionary_pages
from vocabulary_machine.explore import explore
from vocabulary_machine.word_tree import Link

SAMPLE = Path("build/canvas/study.json")
METHODS = {"definition": "Gloss", "example": "Example", "headword": "Word", "dictionary": "OEWN"}


class Neighbors:
    extra_keys = ("v", "p", "x")

    def __init__(self):
        self.data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        source = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
        with source.open("rb") as stream:
            if self.data["dictionary_sha256"] != hashlib.file_digest(stream, "sha256").hexdigest():
                raise ValueError("The neighbor sample requires a matching OEWN archive.")
        self.method = "headword"
        self.shuffle = False
        self.probe = 0

    def toolbar(self, tree):
        controls = [(29, "X Input", "x"), (39, "P Next", "p")]
        if tree.pos.sense in self.data["methods"].get(self.method, {}):
            controls.append((17, "V Shuffle" if not self.shuffle else "V Rank", "v"))
        return controls

    def __call__(self, tree):
        keys = self.data["methods"].get(self.method, {}).get(tree.pos.sense)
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
            probes = self.data["probes"]
            self.probe = (self.probe + 1) % len(probes)
            key = probes[self.probe]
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
    if not SAMPLE.exists():
        parser.error("Run relationship_builder.py --model-root PATH in the builder environment first.")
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
