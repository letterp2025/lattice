"""Preview shared, precomputed OEWN sense-neighbor data in Explore Graph."""

import argparse
from pathlib import Path

from preview_canvas import capture
from vocabulary_machine.canvas_panel import CanvasPanel
from vocabulary_machine.explore import explore
from vocabulary_machine.relationship_neighbors import RelationshipNeighbors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--word", default="forest", help="Exact OEWN spelling")
    args = parser.parse_args()
    if args.capture:
        capture(args.capture, RelationshipNeighbors, [
            ("ranked", "v"), ("shuffled", "v"), ("restored", "x"),
            ("dictionary", "x"), ("definition", "x"), ("example", "p"),
            ("river", "click:All 18 meanings"), ("meanings", "\x1b[6~"), ("scrolled", "\x1b[F"),
            ("last", "\x1b[H"), ("first", "\x1b[B\x1b[B\x1b[B"),
            ("selected", "\r"), ("institution", "p"), ("finance", "t"),
            ("hidden", "e"), ("answer", "A place for banking.\r"),
            ("compare", "3"), ("rated", "h"), ("history", "finish"),
        ])
    else:
        explore(start=args.word, canvas=CanvasPanel(RelationshipNeighbors()))
