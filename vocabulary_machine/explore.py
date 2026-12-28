"""Interactive and plain terminal views for the vocabulary tree."""

import asyncio
from contextlib import closing
from dataclasses import replace
from datetime import datetime
from functools import partial
import shutil

from prompt_toolkit import Application
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import ConditionalContainer, HSplit, Layout, VSplit, Window
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.mouse_events import MouseEventType
from prompt_toolkit.utils import get_cwidth
from prompt_toolkit.widgets import TextArea

from . import explore_progress, profile, terminal
from .session import RATINGS
from .word_tree import WordTree

LABEL = "bold #b3c4e3"
MUTED = "#a3abc0"
LINE = "#64869e"
PANEL = "#496579"
TEXT = "#edf2fa"
GROUP = "bold #60d9c7"
FOCUS = "bold bg:#60d9c7 #102334"
NODE = "bg:#203448 #edf2fa"
TOPIC_MARK = "  · topic"
REVEAL_INTERVAL = 0.8
STATUS_STYLES = {
    "new": NODE,
    "explored": "bg:#35506b #edf2fa",
    "missed": "bg:#783f46 #fff3f3",
    "not_sure": "bg:#574e70 #f4f1ff",
    "partly": "bg:#84632f #fff4d8",
    "got_it": "bg:#286859 #eafff7",
}
STATUS_LABELS = {"new": "New", "explored": "Seen", **RATINGS}
HEADER_ROWS = 9
NAVIGATION_ROWS = 2
CONTROL_ROWS = 4
COMPARISON_ROWS = 8

STATUS_CONTEXT = {
    "missed": "I could not explain this meaning correctly",
    "not_sure": "Unsure if my explanation matched this meaning",
    "partly": "My explanation captured only part of it",
    "got_it": "My explanation captured the meaning accurately",
}


def clip(text, width):
    if width <= 0:
        return ""
    if get_cwidth(text) <= width:
        return text
    text = text[:width - 1]
    while get_cwidth(text) >= width:
        text = text[:-1]
    return text + "…"


def heading(branch, width=None):
    text = branch.conversational_label
    if width is not None and get_cwidth(text) > width:
        return clip(branch.short_label, width)
    return text


def status_line(progress, word, sense):
    status, entry = progress.status(word, sense)
    return format_status(progress, word, status, entry)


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


def header_rows(tree, width, progress, height=HEADER_ROWS, *, shortcuts=False):
    pos = tree.pos
    title = "LATTICE  /  Explore Graph" + ("  /  Test" if tree.testing else "")
    crumbs = "  \u203a  ".join(p.word for p in tree.trail[-3:])
    explored, percentage = progress.coverage(len(tree.senses))
    info = tree.info
    state, entry = progress.status(pos.word, pos.sense)
    status = format_status(progress, pos.word, state, entry)
    word_style = STATUS_STYLES["explored" if entry else "new"]
    coverage = f"{explored:,} / {len(tree.senses):,}  ·  {percentage:.4f}%"
    if shortcuts:
        nav = navigation_rows(tree)
        split = width - max(sum(get_cwidth(text) for _, text, _ in row) for row in nav)
        path = clip(title + ("   " + crumbs if crumbs else ""), split - 2)
        count = f"{explored:,}/{len(tree.senses):,} · {percentage:.4f}%"
        label = "Words explored " if len(count) + 15 <= split - 2 else "Explored "
        rows = [[(LABEL, path, None), ("", " " * (split - get_cwidth(path)), None), *nav[0]],
                [(MUTED, (label + count).ljust(split), None), *nav[1]]]
    elif height == 6:
        title = "LATTICE  /  Test" if tree.testing else title
        rows = [[(LABEL, title, None), (MUTED, "  " + coverage.replace("  ·  ", " · "), None)]]
    else:
        rows = [[(LABEL, title, None), (MUTED, "   " + clip(crumbs, width - get_cwidth(title) - 3), None)],
                [(MUTED, "Words explored  " + coverage, None)]]
    rows.append([])
    if height == HEADER_ROWS:
        rows.extend(word_rows(pos.word, info, status, word_style, width))
    else:
        word = " " + clip(pos.word, width - get_cwidth(info) - 27) + " "
        remaining = width - get_cwidth(word) - get_cwidth(info) - 6
        while get_cwidth(status) > remaining and " · " in status:
            status = status.rsplit(" · ", 1)[0]
        rows.append([("bold " + word_style, word, None), (MUTED, "   " + info, "m"),
                     (MUTED, "   " + clip(status, remaining), None)])
    definition = [] if tree.testing else [(TEXT, clip(tree.definition, width), "d")]
    return [*rows, [], definition, []]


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


def panel(rows, width, height, padding=1):
    """Frame a fixed viewport, preserving the mouse actions on its contents."""
    # The shortest terminals have room for just the branch and its choices.
    borders = height >= 4
    inside = height - 2 if borders else height
    rule = "─" * (width + padding * 2)
    result = [[(PANEL, "╭" + rule + "╮", None)]] if borders else []
    for index in range(inside):
        row = rows[index] if index < len(rows) else []
        used = sum(get_cwidth(text) for _, text, _ in row)
        result.append([(PANEL, "│" + " " * padding, None), *row,
                       (PANEL, " " * (width - used + padding) + "│", None)])
    if borders:
        result.append([(PANEL, "╰" + rule + "╯", None)])
    return result


def word_panel_height(height):
    return header_height(height) + (2 if height >= 36 else 0)


def stacked_navigation(columns, height):
    return columns < 80 or height == 16


def graph_rows(region, tree, progress, columns, height, controls_height, browsing=True):
    """Keep the title and progress outside the word and branch panels."""
    width = min(columns - 4, 76)
    if region == "header":
        top = header_height(height)
        padding = 0 if columns < 62 else 1
        width = min(columns - 2 - padding * 2, 76)
        rows = header_rows(tree, width, progress, top,
                           shortcuts=browsing and not stacked_navigation(columns, height))
        start = 1 if top == 6 else 2
        title = [[("", " " * (1 + padding), None), *row] for row in rows[:start]]
        if browsing and stacked_navigation(columns, height):
            title.extend([("", " " * (1 + padding), None), *row] for row in navigation_rows(tree))
        word = rows[start + 1:-1]
        if height >= 36:
            word = [[], *word, []]
        return title + panel(word, width, len(word) + 2, padding)

    available = height - word_panel_height(height) - controls_height
    if browsing and stacked_navigation(columns, height):
        available -= NAVIGATION_ROWS
    inside = available - 2 if available >= 4 else available
    branches = body_rows(tree, width, inside, progress)
    result = panel(branches, width, available)
    if browsing and tree.has_more and available >= 4:
        label = "N Show rest" if columns < 72 else "N  Show remaining now"
        caption = f" {label}  ·  {len(tree.branches) - tree.visible_count} left "
        result[0] = [(PANEL, "╭──", None), (LABEL, caption, "reveal"),
                     (PANEL, "─" * (width - get_cwidth(caption)) + "╮", None)]
    return result


def navigation_rows(tree):
    """Keep graph shortcuts in the top area, away from the answer field."""
    row_one = [(MUTED, "\u2191", "up"), (MUTED, "\u2193 Branch   ", "down"),
               (MUTED, "\u2190", "left"), (MUTED, "\u2192 Word   ", "right"),
               (LABEL, "Enter Open", "enter")]
    gap = (MUTED, "  ", None)
    row_two = [(LABEL, "/ Search", "/"), gap, (LABEL, "R Random", "r"), gap,
               (LABEL, "Esc Back", "escape"), gap, (LABEL, "Q Close", "q")]
    if not tree.visible_count:
        row_one = [(MUTED, "No links. Try Search or Random.", None)]
    return [row_one, row_two]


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


def wrap_entries(entries, width):
    lines = []
    for label, value in entries:
        line = f"{label}  " if label else ""
        for part in value.split():
            if get_cwidth(line + part) > width:
                lines.append(line.rstrip())
                line = ""
            for char in part:
                if get_cwidth(line + char) > width:
                    lines.append(line)
                    line = ""
                line += char
            line += " "
        lines.append(line.rstrip())
    return lines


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


def screen(tree, progress):
    keys = KeyBindings()
    reveal_task = None
    phase = "browse"
    history = []
    page = 0
    message = ""
    editor = TextArea(multiline=False, prompt=" > ", height=1, style=NODE, wrap_lines=False)
    editing = Condition(lambda: phase == "edit")
    browsing = Condition(lambda: phase == "browse")
    comparing = Condition(lambda: phase == "compare")

    def stop_auto_reveal():
        nonlocal reveal_task
        if reveal_task and not reveal_task.done():
            reveal_task.cancel()
        reveal_task = None

    async def auto_reveal():
        try:
            while tree.has_more:
                await asyncio.sleep(REVEAL_INTERVAL)
                if tree.reveal_next():
                    app.invalidate()
        except asyncio.CancelledError:
            pass

    def start_auto_reveal():
        nonlocal reveal_task
        stop_auto_reveal()
        if tree.has_more:
            reveal_task = app.create_background_task(auto_reveal())

    async def tick():
        while True:
            await asyncio.sleep(1)
            try:
                progress.checkpoint()
            except (OSError, ValueError) as error:
                app.exit(exception=error)
                return
            # During the reveal the tree already redraws every 0.8 seconds.
            if reveal_task is None or reveal_task.done():
                app.invalidate()

    def start():
        start_auto_reveal()
        app.create_background_task(tick())

    def choose(action):
        try:
            dispatch(action)
        except (OSError, ValueError) as error:
            app.exit(exception=error)
        app.invalidate()

    def dispatch(action):
        nonlocal phase, page, message, history
        if action == "q":
            app.exit(result="q")
            return
        if phase != "browse":
            if action == "clear":
                editor.text = ""
                message = ""
                return
            if action == "compare":
                if not editor.text.strip():
                    message = "Type an explanation first."
                    return
                phase, page = "compare", 0
                app.layout.focus(body)
                return
            if phase in ("compare", "history") and action in ("up", "down"):
                page += 1 if action == "down" else -1
                return
            navigate = isinstance(action, tuple) or action == "m"
            if phase == "compare" and action in RATINGS:
                progress.rate(tree.pos.word, tree.pos.sense, action, editor.text)
            elif action != "cancel" and not navigate:
                return
            phase = "browse"
            history = []
            editor.text = ""
            app.layout.focus(body)
            progress.show(tree.pos)
            if not navigate:
                return
        if action == "test":
            tree.testing = not tree.testing
            return
        if action == "history":
            history = history_entries(tree, progress)
            if history:
                stop_auto_reveal()
                progress.pause()
                phase, page = "history", 0
            return
        if action == "explain":
            stop_auto_reveal()
            progress.pause()
            phase, message = "edit", ""
            app.layout.focus(editor)
            return
        previous = (tree.pos.word, tree.pos.sense)
        stop_auto_reveal()
        if isinstance(action, tuple):
            kind, row, *column = action
            if kind in ("all", "more"):
                app.exit(result=(kind, row))
                return
            tree.pos = replace(tree.pos, row=row, column=column[0] if column else 0)
            if kind == "open":
                action = "enter"
        if action in ("up", "down", "left", "right", "tab"):
            tree.move(-1 if action in ("up", "left") else 1, vertical=action in ("up", "down", "tab"))
        elif action == "enter":
            if tree.branches:
                tree.open(tree.branch.links[tree.pos.column])
        elif action == "escape":
            if not tree.back():
                app.exit(result="q")
                return
        elif action == "m":
            tree.next_meaning()
        elif action in ("n", "reveal"):
            tree.reveal_remaining()
        elif action == "r":
            tree.surprise()
        elif isinstance(action, str):
            app.exit(result=action)
            return
        if previous != (tree.pos.word, tree.pos.sense):
            progress.show(tree.pos)
            start_auto_reveal()

    def click(action):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                choose(action)
        return handle

    def bind(key, action, active):
        keys.add(key, eager=True, filter=active)(lambda event: choose(action))
        if len(key) == 1 and key.isalpha():
            keys.add(key.upper(), eager=True, filter=active)(lambda event: choose(action))

    for key in ("up", "down", "left", "right", "tab", "enter", "escape", "m", "n", "r", "q", "/", "d"):
        bind(key, key, browsing)
    bind("t", "test", browsing)
    bind("h", "history", browsing)
    bind("+", "all", browsing)
    bind("e", "explain", browsing & Condition(lambda: tree.testing))
    bind("escape", "cancel", ~browsing)
    bind("f3", "clear", editing)
    bind("enter", "compare", editing)
    for key in ("up", "down"):
        bind(key, key, ~browsing & ~editing)
    for number, code in enumerate(STATUS_CONTEXT, 1):
        bind(str(number), code, comparing)
    keys.add("c-c")(lambda event: choose("q"))

    def controls_height():
        if comparing():
            return COMPARISON_ROWS
        if browsing():
            return 2 if tree.testing else 1
        return CONTROL_ROWS

    def content(region):
        nonlocal page
        height, columns = app.output.get_size()
        if columns < 60 or height < 16:
            return [(MUTED, "Resize to 60 × 16 or larger. Ctrl+C closes.")] if region == "header" else []
        width = min(columns - 2, 76)
        if region in ("header", "body"):
            width = min(columns, 80)
            rows = graph_rows(region, tree, progress, columns, height, controls_height(), browsing())
        elif region == "prompt":
            rows = [[(GROUP, clip(f"Explain {tree.pos.word} in your own words", width), None)]]
        elif region == "actions":
            rows = [[(FOCUS, " Enter  Show definition ", "compare"),
                     (LABEL, "   F3 Clear", "clear"), (LABEL, "   Esc Cancel", "cancel")],
                    [(GROUP, message, None)]]
        elif phase == "compare":
            rows, page = comparison_rows(editor.text, tree.definition, width, page)
        elif phase == "history":
            rows, page = history_rows(history, width, page)
        else:
            _, record = progress.status(tree.pos.word, tree.pos.sense)
            rows = control_rows(tree, width, record)
        margin = " " * ((columns - width) // 2)
        fragments = [("", margin)]
        for index, row in enumerate(rows):
            if index:
                fragments.append(("", "\n" + margin))
            for style, text, action in row:
                fragments.append((style, text, click(action)) if action else (style, text))
        return fragments

    def window(region, rows, weight=0):
        control = FormattedTextControl(lambda: content(region), focusable=True, show_cursor=False)
        height = Dimension(preferred=rows, max=rows) if not weight else Dimension(weight=weight)
        return Window(control, height=height, wrap_lines=False, dont_extend_height=not weight)

    def margin():
        columns = app.output.get_size().columns
        return max(1, (columns - 76) // 2)

    def top_height():
        height, columns = app.output.get_size()
        extra = NAVIGATION_ROWS if browsing() and stacked_navigation(columns, height) else 0
        return word_panel_height(max(16, height)) + extra

    header = Window(FormattedTextControl(lambda: content("header"), show_cursor=False),
                    height=top_height, wrap_lines=False)
    body = window("body", 0, weight=1)
    form = HSplit([window("prompt", 1),
                   VSplit([Window(width=margin), editor, Window(width=margin)], height=1),
                   window("actions", CONTROL_ROWS - 2)], height=CONTROL_ROWS)
    controls = HSplit([ConditionalContainer(window("controls", COMPARISON_ROWS), ~editing),
                       ConditionalContainer(form, editing)], height=controls_height)
    app = Application(layout=Layout(HSplit([header, controls, body]), focused_element=body),
                      key_bindings=keys, mouse_support=True, full_screen=True)
    return app.run(pre_run=start)


def pick(title, choices, plain, *, progress, surprise=False, more=False):
    """Return the absolute index so later pages never need a scan from the start."""
    start = 3 if more else 0
    while True:
        page = choices[start:start + (3 if more and start == 0 else 5)]
        labels = {}
        for i, item in enumerate(page, start):
            state, _ = progress.status(item.word, item.sense)
            labels[f"item-{i}"] = (f"{item.word}  ·  {STATUS_LABELS[state]}"
                                    + ("  ·  " + item.example if item.example else ""))
        if surprise and choices:
            labels["random"] = "Surprise me"
        if start:
            labels["previous"] = "Previous"
        if start + len(page) < len(choices):
            labels["next"] = "Next"
        labels["back"] = "Back"
        info = f"{start + 1}–{start + len(page)} of {len(choices)}" if page else "No matches."
        key = terminal.menu(title, info, labels, plain)
        if key == "back":
            return None
        if key == "random":
            return key
        if key in ("previous", "next"):
            start = start + len(page) if key == "next" else max(0, start - 5)
        else:
            return int(key.removeprefix("item-"))


def text_menu(tree, progress):
    start = tree.pos.row // 5 * 5
    branches = tree.branches[start:min(start + 5, tree.visible_count)]
    options = {f"branch-{i}": f"{heading(b)}{TOPIC_MARK if b.is_topic else ''} ({len(b.links)})"
               for i, b in enumerate(branches, start)}
    if tree.visible_count > 5:
        options["next"] = "More branches" if start + 5 < tree.visible_count else "First branches"
    if tree.has_more:
        options["reveal"] = f"Show remaining groups now ({len(tree.branches) - tree.visible_count} left)"
    _, record = progress.status(tree.pos.word, tree.pos.sense)
    if tree.testing:
        options["explain"] = "Try again" if record["test_count"] else "Explain this meaning"
    if record["word_checks"]:
        options["history"] = "Answer history"
    options.update(test="Switch to Explore" if tree.testing else "Switch to Test", search="Search", meaning="Next meaning",
                   close="Close graph", back="Back")
    explored, percentage = progress.coverage(len(tree.senses))
    prompt = (f"Words explored  {explored:,} / {len(tree.senses):,}  ·  {percentage:.4f}%\n"
              f"{tree.pos.word}  {tree.info}  ·  "
              f"{status_line(progress, tree.pos.word, tree.pos.sense)}\n"
              f"{'Test mode' if tree.testing else tree.definition}")
    answer = terminal.menu("Explore Graph", prompt, options, True)
    if answer == "close":
        return "q"
    if answer.startswith("branch-"):
        tree.pos = replace(tree.pos, row=int(answer.removeprefix("branch-")), column=0)
        return "all"
    if answer == "reveal":
        tree.reveal_remaining()
        return None
    if answer == "test":
        tree.testing = not tree.testing
        return None
    if answer in ("explain", "history"):
        return answer
    if answer == "next":
        tree.pos = replace(tree.pos, row=start + 5 if start + 5 < tree.visible_count else 0, column=0)
    elif answer == "search":
        return "/"
    elif answer == "meaning":
        tree.next_meaning()
    elif not tree.back():
        return "q"


def plain_recall(tree, progress):
    word, sense = tree.pos.word, tree.pos.sense
    prompt = f"{word}  ({tree.info})\nExplain this meaning from memory."
    try:
        explanation, _ = terminal.plain("Test mode", prompt, {}, None, guided=True)
    except terminal.Back:
        return

    ready = {"show": "Show definition", "back": "Back without saving"}
    decision = terminal.menu(
        f"Recall check  ·  {word}  {tree.info}",
        f"Your explanation\n{explanation}\n\nReveal the definition when you are ready to compare.",
        ready, True)
    if decision == "back":
        return

    feedback = (f"Your explanation\n{explanation}\n\nReference definition\n{tree.definition}\n\n"
                "How close was your explanation?")
    title = f"Test result  ·  {word}  {tree.info}"
    try:
        options = {code: RATINGS[code] for code in STATUS_CONTEXT}
        rating, _ = terminal.plain(title, feedback, options, None, guided=True)
    except terminal.Back:
        return
    progress.rate(word, sense, rating, explanation)


def explore(plain=False, start="forest", root=None):
    if root is None:
        root = profile.select(None, partial(terminal.profile_prompt, use_plain=plain))
    tree = WordTree(start)
    with closing(explore_progress.Store(root)) as progress:
        while True:
            w, h = shutil.get_terminal_size()
            use_text = plain or w < 60 or h < 16
            progress.show(tree.pos)
            try:
                action = text_menu(tree, progress) if use_text else screen(tree, progress)
            finally:
                progress.pause()
            if action == "q":
                return
            if action == "/":
                try:
                    query = terminal.field("Search", "Enter a word or the start of one.", use_text)
                except terminal.Back:
                    continue
                matches = tree.matches(query)
                index = 0 if matches and matches[0].word == query else pick(
                    "Search", matches, use_text, progress=progress)
                if index is not None:
                    tree.open(matches[index])
            elif action == "explain":
                plain_recall(tree, progress)
            elif action == "history":
                lines = wrap_entries(history_entries(tree, progress), max(30, w - 2))
                terminal.menu("Answer history", "\n".join(lines), {"back": "Back"}, True)
            elif (isinstance(action, tuple) or action == "all") and tree.branches:
                mode, row = action if isinstance(action, tuple) else ("all", tree.pos.row)
                branch = tree.branches[row]
                marker = TOPIC_MARK if branch.is_topic else ""
                title = heading(branch, max(24, min(w - 4, 96) - 10 - get_cwidth(marker))) + marker
                index = pick(title, branch.links, use_text, surprise=True, more=mode == "more",
                             progress=progress)
                if index == "random":
                    tree.pos = replace(tree.pos, row=row, column=0)
                    tree.surprise()
                elif index is not None:
                    tree.pos = replace(tree.pos, row=row, column=index)
                    tree.open(branch.links[index])
            elif action == "d":
                details = [f"{tree.pos.word}  {tree.info}"]
                if not tree.testing:
                    details.append(tree.definition)
                details.append(status_line(progress, tree.pos.word, tree.pos.sense))
                if tree.branches:
                    link = tree.branch.links[tree.pos.column]
                    source = "Lattice topic" if tree.branch.is_topic else "Open English Wordnet"
                    details.extend(["", heading(tree.branch), f"{source}  ·  {tree.branch.label}", link.word])
                    if not tree.testing:
                        details.append(tree.records[link.sense]["definition"][0])
                    if link.example:
                        details.append(link.example)
                terminal.menu("Explore Graph", "\n".join(details), {"back": "Back"}, use_text)
