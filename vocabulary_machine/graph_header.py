"""Explore Graph title, coverage and navigation shortcuts."""

from prompt_toolkit.utils import get_cwidth

from .graph_ui import FOCUS, HEADER_ROWS, LABEL, MUTED, clip
from .word_panel import word_content


def graph_header(tree, width, progress, height=HEADER_ROWS, *, shortcuts=False, canvas=None):
    if canvas:
        title = [(FOCUS, f" {canvas.panel_name}  ⇄ U ", "u")]
        if tree.testing:
            title.append((LABEL, "  /  Test", None))
    else:
        name = "Test" if tree.testing and height == 6 else "Explore Graph"
        if tree.testing and height != 6:
            name += "  /  Test"
        title = [(LABEL, "LATTICE  /  " + name, None)]
    title_width = sum(get_cwidth(text) for _, text, _ in title)
    crumbs = "  \u203a  ".join(p.word for p in tree.trail[-3:])
    explored, percentage = progress.coverage(len(tree.senses))
    coverage = f"{explored:,} / {len(tree.senses):,}  ·  {percentage:.4f}%"
    if shortcuts:
        nav = navigation_rows(tree, canvas)
        split = width - max(sum(get_cwidth(text) for _, text, _ in row) for row in nav)
        path = clip("   " + crumbs, split - title_width - 2) if crumbs else ""
        count = f"{explored:,}/{len(tree.senses):,} · {percentage:.4f}%"
        label = "Words explored " if len(count) + 15 <= split - 2 else "Explored "
        rows = [[*title, (LABEL, path, None), ("", " " * (split - title_width - get_cwidth(path)), None), *nav[0]],
                [(MUTED, (label + count).ljust(split), None), *nav[1]]]
    elif height == 6:
        rows = [[*title, (MUTED, "  " + coverage.replace("  ·  ", " · "), None)]]
    else:
        rows = [[*title, (MUTED, "   " + clip(crumbs, width - title_width - 3), None)],
                [(MUTED, "Words explored  " + coverage, None)]]
    return rows


def header_rows(tree, width, progress, height=HEADER_ROWS, *, shortcuts=False):
    """Unframed tree header for callers that render a single definition."""
    return (graph_header(tree, width, progress, height, shortcuts=shortcuts)
            + word_content(tree, width, progress, height))


def stacked_navigation(columns, height):
    return columns < 80 or height == 16


def navigation_rows(tree, canvas=None):
    """Keep graph shortcuts in the top area, away from the answer field."""
    row_one = [(MUTED, "\u2191", "up"), (MUTED, "\u2193 Branch   ", "down"),
               (MUTED, "\u2190", "left"), (MUTED, "\u2192 Word   ", "right"),
               (LABEL, "Enter Open", "enter")]
    gap = (MUTED, "  ", None)
    row_two = [(LABEL, "/ Search", "/"), gap, (LABEL, "R Random", "r"), gap,
               (LABEL, "Esc Back", "escape"), gap, (LABEL, "Q Close", "q")]
    if canvas is not None:
        row_one = canvas.navigation()
        if hasattr(canvas, "shortcuts"):
            row_two = canvas.shortcuts()
    elif not tree.visible_count:
        row_one = [(MUTED, "No links. Try Search or Random.", None)]
    return [row_one, row_two]
