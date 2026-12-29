"""Try the nine hand-placed pages using Lattice's Explore Graph screen."""

import argparse
from pathlib import Path
from unittest.mock import patch

from prompt_toolkit.data_structures import Size

from vocabulary_machine.canvas_panel import CanvasPanel, dictionary_pages
from vocabulary_machine.explore import explore
from vocabulary_machine.word_tree import Link


# Nine pages in reading order. Pin the noun meanings to OEWN 2026 so words
# like bark, current and trunk open the meaning intended for this scene.
PAGES = (
    ("Weather", "sun cloud storm breeze fog thunder frost rain snow",
     "11505767 09270316 11482925 11451868 11478731 07411955 14939773 11521799 11528800"),
    ("Trees", "crown branch leaf twig tree bark root trunk sap",
     "13148762 13184148 13173519 13184889 13124818 13183195 13145876 13186713 15062694"),
    ("Birds", "owl sparrow nest feather bird wing eagle chirp beak",
     "01623768 01542214 09392066 89570581 01505702 02154277 01615935 07394009 01760949"),
    ("Landscape", "meadow valley hillside hill mountain ridge field grass plain",
     "08588163 09491734 09326434 09325914 09382700 09432630 08587527 12122650 09416498"),
    ("Woodlands", "grove vegetation rainforest jungle forest woodland underbrush rustle wildlife",
     "08455920 08453769 08456118 08456014 08455525 09306921 08456468 07407383 08010218"),
    ("Camping", "hiking shelter backpack trail camping tent compass campfire firewood",
     "00289814 04198638 02772753 04473848 01057089 04418399 03084501 07318203 15125211"),
    ("Water", "lake stream water pond river current shore waterfall creek",
     "09351810 09471510 07951744 09420266 09434308 07421365 09456346 09498422 09252316"),
    ("Plants", "fern flower moss wildflower plant mushroom seed vine petal",
     "11566165 11690372 11557957 11692851 00017402 13018679 11704458 13121436 11710924"),
    ("Animals", "wolf fox deer bear animal rabbit squirrel hare raccoon",
     "02116752 02120985 02432691 02134305 00015568 02326697 02357879 02329084 02510652"),
)


class Scenes:
    def __call__(self, tree):
        pages = {}
        for index, (_, words, keys) in enumerate(PAGES):
            slots = {}
            for i, (word, key) in enumerate(zip(words.split(), keys.split(), strict=True)):
                sense = key + "-n"
                if sense not in tree.senses.get(word, ()):
                    raise ValueError(f"Unknown OEWN meaning for {word}")
                slots[i] = Link(word, sense), False
            pages[index % 3 - 1, index // 3 - 1] = slots
        if not any((link.word, link.sense) == (tree.pos.word, tree.pos.sense)
                   for slots in pages.values() for link, _ in slots.values()):
            return dictionary_pages(tree)
        return pages, self.page_title

    def page_title(self, page):
        x, y = page
        return PAGES[4 + y * 3 + x][0]


def capture(folder, source, steps, start="forest"):
    from preview_home import App, capture as capture_terminal

    folder.mkdir(parents=True, exist_ok=True)
    def launch(app):
        explore(start=start, root=app.root, canvas=CanvasPanel(source()))

    with patch.object(App, "run", launch):
        for size in (Size(34, 104), Size(16, 60)):
            capture_terminal(folder, [size], steps=iter(steps))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    if args.capture:
        capture(args.capture, Scenes, [
            ("forest", "click: → "), ("east", "click:campfire"), ("campfire", "\x1b[D"),
            ("west", "\x1b[A"), ("north", "click: ↓ "), ("south", "q"),
        ])
    else:
        explore(canvas=CanvasPanel(Scenes()))
