"""Interactive and plain terminal views for the vocabulary tree."""

import asyncio
from contextlib import closing
from dataclasses import replace
from functools import partial
import shutil

from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import HSplit, Layout, Window
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.mouse_events import MouseEventType
from prompt_toolkit.utils import get_cwidth

from . import explore_progress, profile, terminal
from .session import RATINGS
from .word_tree import WordTree

LABEL = "bold #b3c4e3"
MUTED = "#a3abc0"
LINE = "#64869e"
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
STATUS_CODES = {
    "new": "N", "explored": "E", "missed": "M",
    "not_sure": "?", "partly": "P", "got_it": "G",
}


HEADER_ROWS = 4
FOOTER_ROWS = 8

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


def header_rows(tree, width, progress):
    pos = tree.pos
    title = "LATTICE  /  Explore Graph"
    crumbs = "  \u203a  ".join(p.word for p in tree.trail[-3:])
    explored, percentage = progress.coverage(len(tree.senses))
    info = tree.info
    state, entry = progress.status(pos.word, pos.sense)
    status = format_status(progress, pos.word, state, entry)
    word_style = STATUS_STYLES["explored" if entry else "new"]
    word = clip(pos.word, width - get_cwidth(info) - 25)
    remaining = width - get_cwidth(word) - get_cwidth(info) - 6
    while get_cwidth(status) > remaining and " · " in status:
        status = status.rsplit(" · ", 1)[0]
    return [[(LABEL, title, None), (MUTED, "   " + clip(crumbs, width - get_cwidth(title) - 3), None)],
            [(MUTED, f"Words explored  {explored:,} / {len(tree.senses):,}  \u00b7  {percentage:.4f}%", None)],
            [(word_style, word, None), (MUTED, "   " + info, "m"),
             (MUTED, "   " + clip(status, remaining), None)],
            [(TEXT, clip(tree.definition, width), "d")]]


def body_rows(tree, width, height, progress):
    """Build the scrollable branch rows between the fixed header and footer."""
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
    if has_navigation:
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
        title = heading(branch, width - 4 - get_cwidth(marker))
        rows.append([(LINE, "\u2570\u2500\u2500 " if last else "\u251c\u2500\u2500 ", None),
                     (GROUP, title, ("branch", row)), (MUTED, marker, ("branch", row))])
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


def footer_rows(tree, width):
    """Keep contextual status labels, selected-word detail and controls at the bottom."""
    legend_rows = [
        [(STATUS_STYLES[code], f"{STATUS_CODES[code]} {STATUS_LABELS[code]} ", None),
         (MUTED, context, None)]
        for code, context in STATUS_CONTEXT.items()
    ]

    if tree.visible_count:
        link = tree.branch.links[tree.pos.column]
        detail = link.example or tree.records[link.sense]["definition"][0]
        detail_row = [(MUTED, clip(f"{link.word}  \u00b7  {detail}", width), "d")]
    else:
        detail_row = [(MUTED, "No links here. Search or try Surprise me.", None)]

    row_one = [(MUTED, "\u2191", "up"), (MUTED, "\u2193 Branch   ", "down"),
               (MUTED, "\u2190", "left"), (MUTED, "\u2192 Word   ", "right"),
               (LABEL, "Enter Open", "enter"), (MUTED, "   ", None), (LABEL, "M Meaning", "m"),
               (MUTED, "   ", None), (LABEL, "D Details", "d")]
    surprise = "R Random" if width < 70 else "R Surprise me"
    row_two = [(LABEL, "T Test", "test"), (MUTED, "   ", None), (LABEL, "/ Search", "/"),
               (MUTED, "   ", None), (LABEL, surprise, "r"), (MUTED, "   ", None),
               (LABEL, "Esc Back", "escape"), (MUTED, "   ", None), (LABEL, "Q Close", "q"),
               (MUTED, "   ", None), (LABEL, "+ All", "all")]
    reveal = []
    if tree.has_more:
        left = len(tree.branches) - tree.visible_count
        label = "N Show rest" if width < 70 else "N  Show remaining now"
        reveal = [(LABEL, f"{label}  \u00b7  {left} left", "reveal")]
    return [reveal, *legend_rows, detail_row, row_one, row_two]


def screen(tree, progress):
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
            try:
                progress.show(tree.pos)
            except (OSError, ValueError) as error:
                app.exit(exception=error)
                return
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
    keys.add("t", eager=True)(lambda event: choose("test"))
    keys.add("T", eager=True)(lambda event: choose("test"))
    keys.add("+")(lambda event: choose("all"))
    keys.add("c-c")(lambda event: choose("q"))

    def content(region):
        height, columns = app.output.get_size()
        if columns < 60 or height < 16:
            return [(MUTED, "Resize to 60 \u00d7 16 or larger. Q closes.")] if region == "header" else []
        width = min(columns - 2, 76)
        body_height = height - HEADER_ROWS - FOOTER_ROWS
        if region == "header":
            rows = header_rows(tree, width, progress)
        elif region == "body":
            rows = body_rows(tree, width, body_height, progress)
        else:
            rows = footer_rows(tree, width)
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

    header = window("header", HEADER_ROWS)
    body = window("body", 0, weight=1)
    footer = window("footer", FOOTER_ROWS)
    app = Application(layout=Layout(HSplit([header, body, footer]), focused_element=body),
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
    options.update(test="Test this word (hide definition)", search="Search", meaning="Next meaning",
                   close="Close graph", back="Back")
    explored, percentage = progress.coverage(len(tree.senses))
    prompt = (f"Words explored  {explored:,} / {len(tree.senses):,}  ·  {percentage:.4f}%\n"
              f"{tree.pos.word}  {tree.info}  ·  "
              f"{status_line(progress, tree.pos.word, tree.pos.sense)}\n"
              f"{tree.definition}")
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
        return "test"
    if answer == "next":
        tree.pos = replace(tree.pos, row=start + 5 if start + 5 < tree.visible_count else 0, column=0)
    elif answer == "search":
        return "/"
    elif answer == "meaning":
        tree.next_meaning()
    elif not tree.back():
        return "q"


def recall_check(tree, progress, plain):
    word, sense = tree.pos.word, tree.pos.sense
    prompt = f"{word}  ({tree.info})\nExplain this meaning from memory."
    try:
        if plain:
            explanation, _ = terminal.plain("Test mode", prompt, {}, None, guided=True)
        else:
            explanation, _ = terminal.screen("Test mode", prompt, {}, guided=True, focus_word=word)
    except terminal.Back:
        return

    ready = {"show": "Show definition", "back": "Back without saving"}
    decision = terminal.menu(
        f"Recall check  ·  {word}  {tree.info}",
        f"Your explanation\n{explanation}\n\nReveal the definition when you are ready to compare.",
        ready, plain)
    if decision == "back":
        return

    feedback = (f"Your explanation\n{explanation}\n\nReference definition\n{tree.definition}\n\n"
                "How close was your explanation?")
    title = f"Test result  ·  {word}  {tree.info}"
    view = terminal.plain if plain or not terminal.fits(title, feedback, RATINGS) else terminal.screen
    try:
        rating, _ = view(title, feedback, RATINGS, None, guided=True)
    except terminal.Back:
        return
    progress.rate(word, sense, rating)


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
            elif action == "test":
                recall_check(tree, progress, use_text)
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
                details = [f"{tree.pos.word}  {tree.info}", tree.definition,
                           status_line(progress, tree.pos.word, tree.pos.sense)]
                if tree.branches:
                    link = tree.branch.links[tree.pos.column]
                    source = "Lattice topic" if tree.branch.is_topic else "Open English Wordnet"
                    details.extend(["", heading(tree.branch), f"{source}  ·  {tree.branch.label}",
                                    link.word, tree.records[link.sense]["definition"][0]])
                    if link.example:
                        details.append(link.example)
                terminal.menu("Explore Graph", "\n".join(details), {"back": "Back"}, use_text)
