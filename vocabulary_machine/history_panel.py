"""View the saved answers for a spelling and its individual meanings."""

from datetime import datetime

from . import explore_progress
from .graph_ui import CONTROL_ROWS, GROUP, LABEL, MUTED, TEXT, wrap_entries
from .session import RATINGS


def history_entries(tree, progress):
    """Show each saved answer alongside its meaning, timestamp and self-rating."""
    word = tree.pos.word
    attempts, summaries = progress.history(word)
    senses = tree.senses[word]
    entries = []
    for item in attempts:
        number = senses.index(item["sense_id"]) + 1
        stamp = datetime.fromisoformat(item["tested_at"]).astimezone().strftime("%Y-%m-%d %H:%M:%S")
        entries.append(("", f"{stamp}  ·  Meaning {number}/{len(senses)}  ·  {RATINGS[item['rating']]}"))
        entries.append(("You", item["explanation"]))
    earlier = sum(row["test_count"] for row in summaries) - len(attempts)
    if earlier:
        entries.append(("", f"Earlier checks without saved answers: {earlier}"))
        for row in summaries:
            number = senses.index(row["sense_id"]) + 1
            totals = ", ".join(f"{RATINGS[key]} {row[column]}" for key, column in
                               explore_progress.RATING_COLUMNS.items() if row[column])
            entries.append((f"Meaning {number}/{len(senses)} overall", totals))
    return entries


def history_rows(entries, width, page):
    lines = wrap_entries(entries, width)
    size = CONTROL_ROWS - 2
    pages = max(1, (len(lines) + size - 1) // size)
    page = min(max(0, page), pages - 1)
    rows = [[(GROUP, "Answer history", None), (MUTED, f"   {page + 1}/{pages}", None)]]
    rows.extend([(TEXT, line, None)] for line in lines[page * size:page * size + size])
    rows.extend([[] for _ in range(CONTROL_ROWS - 1 - len(rows))])
    controls = [(LABEL, "Esc Back", "cancel")]
    if pages > 1:
        controls.extend([(LABEL, "    ↑ Previous", "up"), (LABEL, "   ↓ Next", "down")])
    return [*rows, controls], page
