"""Render the relationship tree."""

from prompt_toolkit.utils import get_cwidth

from .graph_ui import (FOCUS, GROUP, LABEL, LINE, MUTED, PANEL, STATUS_STYLES,
                       TOPIC_MARK, clip, panel)


def heading(branch, width=None):
    text = branch.conversational_label
    if width is not None and get_cwidth(text) > width:
        return clip(branch.short_label, width)
    return text


def body_rows(tree, width, height, progress):
    """Build the scrollable branches below the fixed word and controls."""
    count = tree.visible_count
    total = len(tree.branches)
    if count == 0 or height <= 0:
        return []

    limit = max(1, height // 2)
    has_navigation = count > limit
    if has_navigation:
        limit = max(1, (height - 1) // 2)
    start = max(0, min(tree.pos.row - limit + 1, count - limit))
    end = min(start + limit, count)
    roomy = not has_navigation and height >= 3 * count - 1
    rows = []
    if has_navigation and height > 2:
        navigation = [(MUTED, f"Branches {start + 1}\u2013{end} of {count}   ", None)]
        if start:
            navigation.extend([(LABEL, "\u2191 Previous", "up"), (MUTED, "   ", None)])
        if end < count:
            navigation.append((LABEL, "\u2193 Next", "down"))
        rows.append(navigation)

    for row in range(start, end):
        branch = tree.branches[row]
        last = row == total - 1
        marker = TOPIC_MARK if branch.is_topic else ""
        # At 16 rows the branch and its choices have just two lines together.
        pager = []
        if has_navigation and height == 2:
            pager = [(LABEL, "  ↑ ", "up"), (MUTED, f"{row + 1}/{count}", None), (LABEL, " ↓", "down")]
        space = width - 4 - get_cwidth(marker) - sum(get_cwidth(text) for _, text, _ in pager)
        title = heading(branch, space)
        rows.append([(LINE, "\u2570\u2500\u2500 " if last else "\u251c\u2500\u2500 ", None),
                     (GROUP, title, ("branch", row)), (MUTED, marker, ("branch", row)), *pager])
        chips = [(LINE, "    " if last else "\u2502   ", None)]
        n = len(branch.links)
        offset = tree.pos.column // 3 * 3 if tree.pos.row == row else 0
        page = branch.links[offset:offset + 3]
        more = (f" +{n - 3} more " if not offset else f" All {n} ") if n > 3 else ""
        space = max(1, (width - 4 - get_cwidth(more)) // len(page) - 6)
        for column, link in enumerate(page, offset):
            active = (row, column) == (tree.pos.row, tree.pos.column)
            exposure, _ = progress.exposure_status(link.word)
            action = ("open", row, column)
            style = STATUS_STYLES["new" if exposure == "new" else "explored"]
            chips.append((FOCUS if active else style, "\u203a " if active else "  ", action))
            chips.append((style, f"{clip(link.word, space)} ", action))
            chips.append(("", " ", None))
        if more:
            chips.append((LABEL, more, ("all" if offset else "more", row)))
        rows.append(chips)
        if roomy and row + 1 < end:
            rows.append([(LINE, "\u2502", None)])

    return rows


def tree_panel(tree, progress, columns, available, browsing):
    width = min(columns - 4, 76)
    inside = available - 2 if available >= 4 else available
    branches = body_rows(tree, width, inside, progress)
    result = panel(branches, width, available)
    if browsing and tree.has_more and available >= 4:
        label = "N Show rest" if columns < 72 else "N  Show remaining now"
        caption = f" {label}  ·  {len(tree.branches) - tree.visible_count} left "
        result[0] = [(PANEL, "╭──", None), (LABEL, caption, "reveal"),
                     (PANEL, "─" * (width - get_cwidth(caption)) + "╮", None)]
    return result
