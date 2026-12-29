"""Capture scripted Explore Graph sessions with temporary profiles."""

import argparse
from pathlib import Path

from preview_canvas import capture
from vocabulary_machine.navigation_map import MapSettings
from vocabulary_machine.relationship_neighbors import RelationshipNeighbors
from vocabulary_machine.relationship_pack import INPUT_METHODS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", default="forest")
    parser.add_argument("--method", choices=INPUT_METHODS, default="headword")
    parser.add_argument("--overlap", type=int, choices=MapSettings.OVERLAP_CHOICES, default=MapSettings.overlap)
    parser.add_argument("--batch", type=int, choices=MapSettings.BATCH_CHOICES, default=MapSettings.batch)
    parser.add_argument("--capture", type=Path, required=True)
    args = parser.parse_args()

    def source():
        return RelationshipNeighbors(method=args.method, settings=MapSettings(args.overlap, args.batch),
                                     inspect_map=True)

    try:
        capture(args.capture, source, [
            ("start", "\x1b[C"), ("selected-east", "\x1b[C"), ("east", "g"),
            ("shared", "b"), ("batch", "z"),
            ("reset", "v"), ("shuffled", "v"), ("ranked", "x"), ("input", "x"),
            ("next-input", "t"), ("hidden", "e"), ("answer", "My explanation.\r"),
            ("compare", "3"), ("rated", "h"), ("history", "finish"),
        ], start=args.word)
        capture(args.capture, source, [
            ("bank", "click:All 18 meanings"), ("meanings", "\x1b[6~"),
            ("scrolled", "\x1b[F"), ("last", "\x1b[H"),
            ("first", "\x1b[B\x1b[B\x1b[B"), ("selected", "\r"),
            ("institution", "finish"),
        ], start="bank")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
