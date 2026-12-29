"""Inline test controls and rating comparison."""

from prompt_toolkit.utils import get_cwidth

from .graph_ui import (GROUP, LABEL, MUTED, NODE, STATUS_CONTEXT, STATUS_STYLES,
                       TEXT, clip, wrap_entries)
from .session import RATINGS


def control_rows(tree, width, record=None):
    """Reserve the area below the word for testing and history."""
    field = []
    toggle = "T Exit test" if tree.testing else "T Start test"
    actions = [("bold " + TEXT, f"[{toggle.center(14)}]", "test")]
    if record and record["word_checks"]:
        count = record["word_checks"]
        history = f"H History  ·  {count} check" + ("s" if count != 1 else "")
        if get_cwidth(history + " for this word") <= width - 19:
            history += " for this word"
        actions.extend([("", "   ", None), (LABEL, history, "history")])
    if tree.testing and record and record["test_count"]:
        field = [(GROUP, f"Saved rating  ·  {RATINGS[record['last_rating']]}", None),
                 (MUTED, "   ", None), (LABEL, "E Try again", "explain")]
    elif tree.testing:
        prompt = clip(f"Explain {tree.pos.word}", width - 30) + "  "
        field = [(GROUP, prompt, "explain"),
                 (NODE, " > Click or press E to type".ljust(width - get_cwidth(prompt)), "explain")]
    return [actions, field] if tree.testing else [actions]


def comparison_rows(answer, definition, width, page):
    """Keep the comparison and four self-ratings together above the tree."""
    lines = wrap_entries([("You", answer), ("Definition", definition)], width)
    pages = (len(lines) + 2) // 3
    page = min(max(0, page), pages - 1)
    rows = [[(TEXT, line, None)] for line in lines[page * 3:page * 3 + 3]]
    rows.extend([[] for _ in range(3 - len(rows))])
    controls = [(LABEL, "Esc Cancel", "cancel")]
    if pages > 1:
        controls.extend([(MUTED, f"    {page + 1}/{pages}   ", None),
                         (LABEL, "↑ Previous", "up"), (LABEL, "   ↓ Next", "down")])
    rows.append(controls)
    for number, (code, context) in enumerate(STATUS_CONTEXT.items(), 1):
        rows.append([(STATUS_STYLES[code], f" {number} {RATINGS[code]} ", code),
                     (MUTED, " " + context, code)])
    return rows, page
