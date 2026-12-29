"""Explore the offline E5 sample using the same controls as preview_canvas."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from random import Random
from unittest.mock import patch

from preview_canvas import CanvasPreview, Position, Size, packs, run

SAMPLE = Path("build/canvas/sample.json")
METHODS = {"context": "Context", "definition": "Definition", "example": "Example"}


class Neighbors(CanvasPreview):
    extra_keys = ("v", "p", "x")

    def __init__(self, store):
        self.store = store
        self.data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        source = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
        with source.open("rb") as stream:
            dictionary_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        if self.data.get("dictionary_sha256") != dictionary_sha256:
            raise ValueError("This neighbor sample was not built from the installed OEWN archive.")
        all_records = dict(packs.synsets())
        self.records = {k: r for k, r in all_records.items() if k in self.data["context"]}
        self.word_senses = defaultdict(list)
        for sense, record in all_records.items():
            for word in record["members"]:
                if isinstance(word, str):
                    self.word_senses[word].append(sense)
        for senses in self.word_senses.values():
            senses.sort(key=lambda key: (key[-1] != "n", key))
        self.history = []
        self.hidden = self.shuffle = False
        self.method = "context"
        self.probe = 0
        self.current = self.node(self.data["probes"][0])
        self.store.show(self.current)
        self.arrange()

    def node(self, key):
        record = self.records[key]
        word = record["members"][0]
        if not record.get("definition"):
            raise ValueError(f"OEWN meaning {key} has no definition.")
        return Position(word, key)

    def page_title(self):
        return "E5 · " + METHODS[self.method]

    def word_info(self, node):
        senses = self.word_senses[node.word]
        ordinal = senses.index(node.sense) + 1
        pos = packs.POS[self.records[node.sense]["partOfSpeech"]]
        return f"{pos} · Meaning {ordinal}/{len(senses)} · OEWN"

    def toolbar(self):
        return [(18, "X Input", "x"), (27, "V Shuffle" if not self.shuffle else "V Rank", "v"),
                (38, "P Next", "p")]

    def arrange(self):
        self.page = self.selected = 4
        seen = {self.current.word.casefold()}
        neighbors = []
        for key, _ in self.data[self.method][self.current.sense]:
            node = self.node(key)
            # Fit the same labels at 60 columns, even with both focus marks.
            if node.word.casefold() in seen or len(node.word) > 11 or not node.word.isascii():
                continue
            seen.add(node.word.casefold())
            neighbors.append(node)
            if len(neighbors) == 80:
                break
        if len(neighbors) != 80:
            raise ValueError("Sample needs more distinct short labels for " + self.current.word)
        if self.shuffle:
            Random(self.current.sense).shuffle(neighbors)
        # Map rank to distance from the origin across the nine pages.
        def distance(slot):
            page, index = slot
            x = 3 * (page % 3 - 1) + index % 3 - 1
            y = 3 * (page // 3 - 1) + index // 3 - 1
            return x*x + y*y

        slots = [(p, i) for p in range(9) for i in range(9)]
        self.pages = [[None] * 9 for _ in range(9)]
        for (page, index), node in zip(sorted(slots, key=distance), [self.current, *neighbors], strict=True):
            self.pages[page][index] = node

    def act(self, key):
        if key in self.extra_keys:
            if key == "v":
                self.shuffle = not self.shuffle
            elif key == "x":
                methods = list(METHODS)
                self.method = methods[(methods.index(self.method) + 1) % len(methods)]
            else:
                self.probe = (self.probe + 1) % len(self.data["probes"])
                self.history.append((self.page, self.selected, self.current))
                self.current = self.node(self.data["probes"][self.probe])
                self.store.show(self.current)
            self.arrange()
            return
        before = self.current
        super().act(key)
        if self.current != before:
            page, selected = self.page, self.selected
            self.arrange()
            if key == "escape":
                self.page, self.selected = page, selected


def capture(folder):
    from preview_home import App, capture as capture_terminal
    folder.mkdir(parents=True, exist_ok=True)
    with patch.object(App, "run", lambda self: run(Neighbors)):
        for size in (Size(34, 104), Size(16, 60)):
            capture_terminal(folder, [size], steps=iter([
                ("ranked", "v"), ("shuffled", "v"), ("restored", "x"),
                ("definition", "x"), ("example", "p"), ("river", "p"),
                ("finance", "q"),
            ]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    if not SAMPLE.exists():
        parser.error("Run build_canvas_sample.py --model-root PATH first.")
    if args.capture:
        capture(args.capture)
    else:
        run(Neighbors)
