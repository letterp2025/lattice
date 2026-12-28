"""Interactive and plain terminal views for the vocabulary tree."""

import asyncio
from dataclasses import replace
import shutil
from textwrap import wrap

from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.mouse_events import MouseEventType
from prompt_toolkit.utils import get_cwidth

from . import terminal
from .word_tree import WordTree

LABEL = "bold #b3c4e3"
MUTED = "#a3abc0"
LINE = "#64869e"
TEXT = "#edf2fa"
GROUP = "bold #60d9c7"
WORD = "bold #ffcc87"
FOCUS = "bold bg:#60d9c7 #102334"
NODE = "bg:#203448 #edf2fa"
TOPIC_MARK = "  · topic"
REVEAL_INTERVAL = 0.8


def clip(text, width):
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


def tree_rows(tree, width, height):
    """Build rows of (style, text, action) for the current viewport."""
    pos = tree.pos
    title = "LATTICE  /  Explore Graph"
    crumbs = "  ›  ".join(p.word for p in tree.trail[-3:])
    rows = [[(LABEL, title, None), (MUTED, "   " + clip(crumbs, width - len(title) - 3), None)],
            [],
            [(WORD, clip(pos.word, width - 23), None), (MUTED, "   " + tree.info, "m")]]
    lines = wrap(tree.definition, width) or [""]
    visible = min(len(lines), 2 if height >= 20 else 1)
    for i in range(visible):
        text = lines[i] if i < visible - 1 else " ".join(lines[i:])
        rows.append([(TEXT, clip(text, width), "d")])

    # Reveal one connection group at a time; users can still page through revealed groups.
    count = tree.visible_count
    total = len(tree.branches)
    available = height - len(rows) - (7 if tree.has_more else 6)
    limit = max(1, available // 2)
    start = max(0, min(pos.row - limit + 1, count - limit))
    end = min(start + limit, count)
    roomy = available >= 3 * count - 1
    if count > limit:
        rows.append([(MUTED, f"Branches {start + 1}–{end} of {count}   ", None),
                     (LABEL, "↑ Previous", "up"), (MUTED, "   ", None), (LABEL, "↓ Next", "down")])
    else:
        rows.append([(LINE, "│" if count else "", None)])

    for row in range(start, end):
        branch = tree.branches[row]
        last = row == count - 1
        marker = TOPIC_MARK if branch.is_topic else ""
        title = heading(branch, width - 4 - get_cwidth(marker))
        rows.append([(LINE, "╰── " if last else "├── ", None),
                     (GROUP, title, ("branch", row)), (MUTED, marker, ("branch", row))])
        chips = [(LINE, "    " if last else "│   ", None)]
        n = len(branch.links)
        offset = pos.column // 3 * 3 if pos.row == row else 0
        page = branch.links[offset:offset + 3]
        more = (f" +{n - 3} more " if not offset else f" All {n} ") if n > 3 else ""
        space = (width - 4 - len(more)) // len(page) - 4
        for column, link in enumerate(page, offset):
            active = (row, column) == (pos.row, pos.column)
            label = ("› " if active else "  ") + clip(link.word, space) + " "
            chips.extend([(FOCUS if active else NODE, label, ("open", row, column)), ("", " ", None)])
        if more:
            chips.append((LABEL, more, ("all" if offset else "more", row)))
        rows.append(chips)
        if roomy and row + 1 < end:
            rows.append([(LINE, "│", None)])

    footer_count = 3 if tree.has_more else 2
    if len(rows) + footer_count + 1 < height:
        rows.append([])
    if count:
        link = tree.branch.links[pos.column]
        detail = link.example or tree.records[link.sense]["definition"][0]
        rows.append([(MUTED, clip(f"{link.word}  ·  {detail}", width), "d")])
    else:
        rows.append([(MUTED, "No links here. Search or try Surprise me.", None)])
    if len(rows) + footer_count < height:
        rows.append([])
    rows.append([(MUTED, "↑", "up"), (MUTED, "↓ Branch   ", "down"),
                 (MUTED, "←", "left"), (MUTED, "→ Word   ", "right"), (LABEL, "Enter Open", "enter"),
                 (MUTED, "   ", None), (LABEL, "M Meaning", "m"), (MUTED, "   ", None),
                 (LABEL, "D Details", "d")])
    rows.append([(LABEL, "/ Search", "/"), (MUTED, "   ", None), (LABEL, "R Surprise me", "r"),
                 (MUTED, "   ", None), (LABEL, "Esc Back", "escape"), (MUTED, "   ", None),
                 (LABEL, "Q Close", "q"),
                 (MUTED, "   ", None), (LABEL, "+ All", "all")])
    if tree.has_more:
        rows.append([(LABEL, f"N  Show remaining now  ·  {total - count} left", "reveal")])
    return rows


def screen(tree):
    keys = KeyBindings()
    reveal_task = None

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

    def choose(action):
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
            start_auto_reveal()
        app.invalidate()

    def click(action):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                choose(action)
        return handle

    for key in ("up", "down", "left", "right", "tab", "enter", "escape", "m", "n", "r", "q", "/", "d"):
        keys.add(key, eager=True)(lambda event, k=key: choose(k))
        if len(key) == 1 and key.isalpha():
            keys.add(key.upper(), eager=True)(lambda event, k=key: choose(k))
    keys.add("+")(lambda event: choose("all"))
    keys.add("c-c")(lambda event: choose("q"))

    def content():
        height, columns = app.output.get_size()
        if columns < 60 or height < 16:
            return [(MUTED, "Resize to 60 × 16 or larger. Q closes.")]
        width = min(columns - 2, 76)
        rows = tree_rows(tree, width, height)
        margin = " " * ((columns - width) // 2)
        # Keep a stable top anchor while groups arrive; vertical centering makes
        # the entire tree shift upward on every reveal.
        top_padding = min(2, (height - 16) // 6)
        fragments = [("", "\n" * top_padding + margin)]
        for index, row in enumerate(rows):
            if index:
                fragments.append(("", "\n" + margin))
            for style, text, action in row:
                fragments.append((style, text, click(action)) if action else (style, text))
        return fragments

    control = FormattedTextControl(content, focusable=True, show_cursor=False)
    app = Application(layout=Layout(Window(control)), key_bindings=keys, mouse_support=True, full_screen=True)
    return app.run(pre_run=start_auto_reveal)


def pick(title, choices, plain, *, surprise=False, more=False):
    """Return the absolute index so later pages never need a scan from the start."""
    start = 3 if more else 0
    while True:
        page = choices[start:start + (3 if more and start == 0 else 5)]
        labels = {f"item-{i}": item.word + ("  ·  " + item.example if item.example else "")
                  for i, item in enumerate(page, start)}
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


def text_menu(tree):
    start = tree.pos.row // 5 * 5
    branches = tree.branches[start:min(start + 5, tree.visible_count)]
    options = {f"branch-{i}": f"{heading(b)}{TOPIC_MARK if b.is_topic else ''} ({len(b.links)})"
               for i, b in enumerate(branches, start)}
    if tree.visible_count > 5:
        options["next"] = "More branches" if start + 5 < tree.visible_count else "First branches"
    if tree.has_more:
        options["reveal"] = f"Show remaining groups now ({len(tree.branches) - tree.visible_count} left)"
    options.update(search="Search", meaning="Next meaning", close="Close graph", back="Back")
    answer = terminal.menu("Explore Graph", f"{tree.pos.word}  {tree.info}\n{tree.definition}", options, True)
    if answer == "close":
        return "q"
    if answer.startswith("branch-"):
        tree.pos = replace(tree.pos, row=int(answer.removeprefix("branch-")), column=0)
        return "all"
    if answer == "reveal":
        tree.reveal_remaining()
        return None
    if answer == "next":
        tree.pos = replace(tree.pos, row=start + 5 if start + 5 < tree.visible_count else 0, column=0)
    elif answer == "search":
        return "/"
    elif answer == "meaning":
        tree.next_meaning()
    elif not tree.back():
        return "q"


def explore(plain=False, start="forest"):
    tree = WordTree(start)
    while True:
        w, h = shutil.get_terminal_size()
        use_text = plain or w < 60 or h < 16
        action = text_menu(tree) if use_text else screen(tree)
        if action == "q":
            return
        if action == "/":
            try:
                query = terminal.field("Search", "Enter a word or the start of one.", use_text)
            except terminal.Back:
                continue
            matches = tree.matches(query)
            index = 0 if matches and matches[0].word == query else pick("Search", matches, use_text)
            if index is not None:
                tree.open(matches[index])
        elif (isinstance(action, tuple) or action == "all") and tree.branches:
            mode, row = action if isinstance(action, tuple) else ("all", tree.pos.row)
            branch = tree.branches[row]
            marker = TOPIC_MARK if branch.is_topic else ""
            title = heading(branch, max(24, min(w - 4, 96) - 10 - get_cwidth(marker))) + marker
            index = pick(title, branch.links, use_text, surprise=True, more=mode == "more")
            if index == "random":
                tree.pos = replace(tree.pos, row=row, column=0)
                tree.surprise()
            elif index is not None:
                tree.pos = replace(tree.pos, row=row, column=index)
                tree.open(branch.links[index])
        elif action == "d":
            details = [f"{tree.pos.word}  {tree.info}", tree.definition]
            if tree.branches:
                link = tree.branch.links[tree.pos.column]
                source = "Lattice topic" if tree.branch.is_topic else "Open English Wordnet"
                details.extend(["", heading(tree.branch), f"{source}  ·  {tree.branch.label}",
                                link.word, tree.records[link.sense]["definition"][0]])
                if link.example:
                    details.append(link.example)
            terminal.menu("Explore Graph", "\n".join(details), {"back": "Back"}, use_text)
