"""Draw the active OEWN word with profile totals and its selected meaning."""

from prompt_toolkit.utils import get_cwidth

from . import explore_progress
from .graph_ui import (COMPARISON_ROWS, HEADER_ROWS, LABEL, MUTED, PANEL, STATUS_LABELS,
                       STATUS_STYLES, TEXT, clip, panel)


def status_line(progress, word, sense):
    status, entry = progress.status(word, sense)
    return format_status(progress, word, status, entry)


def graph_definition(tree):
    """Return every gloss for the active OEWN meaning in the graph UI."""
    records = getattr(tree, "records", None)
    if records is None:
        return tree.definition
    return " / ".join(records[tree.pos.sense]["definition"])


def format_status(progress, word, status, entry):
    if not entry:
        return "New · not opened"
    opens = entry["open_count"]
    total = entry["seconds_viewed"] + (progress.elapsed() if word == progress.current else 0)
    details = [f"Total {explore_progress.duration(total)}", STATUS_LABELS[status]]
    details.append(f"{opens} open" + ("" if opens == 1 else "s"))
    if status == "explored":
        details.append("no saved rating")
    checks = entry["test_count"]
    if checks:
        details.append(f"{checks} check" + ("" if checks == 1 else "s"))
    return " · ".join(details)


# Three terminal rows per letter. Keep the exact dictionary spelling beside
# the display capitals so learners can still read case and copy the word.
_LETTERS = {
    "A": ("▄▀▄", "█▀█", "▀ ▀"), "B": ("█▀▄", "█▀▄", "▀▀ "),
    "C": ("█▀▀", "█  ", "▀▀▀"), "D": ("█▀▄", "█ █", "▀▀ "),
    "E": ("█▀▀", "█▀ ", "▀▀▀"), "F": ("█▀▀", "█▀ ", "▀  "),
    "G": ("█▀▀", "█ █", "▀▀▀"), "H": ("█ █", "█▀█", "▀ ▀"),
    "I": ("▀█▀", " █ ", "▀▀▀"), "J": ("  █", "▄ █", "▀▀▀"),
    "K": ("█ ▄▀", "█▀▄ ", "▀  ▀"), "L": ("█  ", "█  ", "▀▀▀"),
    "M": ("█▄ ▄█", "█ ▀ █", "▀   ▀"), "N": ("█▄  █", "█ ▀▄█", "▀   ▀"),
    "O": ("█▀█", "█ █", "▀▀▀"), "P": ("█▀█", "█▀▀", "▀  "),
    "Q": ("█▀█ ", "█ █ ", "▀▀▀▄"), "R": ("█▀█", "█▀▄", "▀ ▀"),
    "S": ("█▀▀", "▀▀█", "▀▀▀"), "T": ("▀█▀", " █ ", " ▀ "),
    "U": ("█ █", "█ █", "▀▀▀"), "V": ("█   █", "▀▄ ▄▀", "  ▀  "),
    "W": ("█   █", "█ ▄ █", " ▀ ▀ "), "X": ("▀▄ ▄▀", " ▄▀▄ ", "▀   ▀"),
    "Y": ("▀▄ ▄▀", "  █  ", "  ▀  "), "Z": ("▀▀▀█", " ▄▀ ", "▀▀▀▀"),
    "-": ("   ", "▀▀▀", "   "), " ": (" ", " ", " "), "'": ("█", " ", " "),
}


def header_height(height):
    # Keep at least the branch heading and one row of clickable words.
    return HEADER_ROWS if height >= 19 else min(7, height - COMPARISON_ROWS - 2)


def word_rows(word, info, status, style, width):
    letters = word.upper()
    if word.isascii() and all(c in _LETTERS for c in letters):
        banner = [" " + " ".join(_LETTERS[c][i] for c in letters) + " " for i in range(3)]
        available = width - get_cwidth(banner[0]) - 3
        parts = status.split(" · ")
        # Choose the layout independently of the live timer and rating.
        if available >= max(get_cwidth(word + "   " + info), 26):
            return [[(style, banner[0], None), (LABEL, "   " + word, None), (MUTED, "   " + info, "m")],
                    [(style, banner[1], None), (MUTED, "   " + clip(" · ".join(parts[:2]), available), None)],
                    [(style, banner[2], None), (MUTED, "   " + clip(" · ".join(parts[2:]), available), None)]]
    # Never substitute letters or drop accents to make a banner fit.
    return [[("bold " + style, "  " + clip(word, width - 4) + "  ", None)],
            [(MUTED, info, "m")], [(MUTED, clip(status, width), None)]]


def word_panel_height(height):
    return header_height(height) + (2 if height >= 36 else 0)


def word_content(tree, width, progress, height):
    pos = tree.pos
    info = tree.info
    state, entry = progress.status(pos.word, pos.sense)
    status = format_status(progress, pos.word, state, entry)
    word_style = STATUS_STYLES["explored" if entry else "new"]
    rows = [[]]
    if height == HEADER_ROWS:
        rows.extend(word_rows(pos.word, info, status, word_style, width))
    else:
        word = " " + clip(pos.word, width - get_cwidth(info) - 27) + " "
        remaining = width - get_cwidth(word) - get_cwidth(info) - 6
        while get_cwidth(status) > remaining and " · " in status:
            status = status.rsplit(" · ", 1)[0]
        rows.append([("bold " + word_style, word, None), (MUTED, "   " + info, "m"),
                     (MUTED, "   " + clip(status, remaining), None)])
    definition = [] if tree.testing else [(TEXT, clip(graph_definition(tree), width), "d")]
    return [*rows, [], definition, []]


def word_panel(tree, progress, width, height, padding, definitions):
    """Frame the same headword, timer and meanings for every graph layout."""
    word = word_content(tree, width, progress, header_height(height))[1:-1]
    if definitions:
        count = definitions.extra(tree, height, width) + 1
        word[-1:] = definitions.rows(tree, width, count)
    if height >= 36:
        word = [[], *word, []]
    result = panel(word, width, len(word) + 2, padding)
    if definitions and not tree.testing:
        caption = definitions.caption(tree)
        used = sum(get_cwidth(text) for _, text, _ in caption)
        result[-1] = [(PANEL, "╰──", None), *caption,
                      (PANEL, "─" * (width + 2 * padding - used - 2) + "╯", None)]
    return result
