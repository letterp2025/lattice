"""Interactive and plain terminal views for the vocabulary tree."""

import asyncio
from contextlib import closing
from dataclasses import replace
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
from .definitions_panel import Definitions

from .graph_header import graph_header, header_rows, navigation_rows, stacked_navigation
from .graph_ui import (COMPARISON_ROWS, CONTROL_ROWS, FOCUS, GROUP, HEADER_ROWS, LABEL,
                       MUTED, NAVIGATION_ROWS, NODE, REVEAL_INTERVAL, STATUS_CONTEXT,
                       STATUS_LABELS, STATUS_STYLES, TEXT, TOPIC_MARK, clip, panel, wrap_entries)
from .history_panel import history_entries, history_rows
from .recall_panel import comparison_rows, control_rows
from .tree_panel import body_rows, heading, tree_panel
from .user_record_panel import UserRecordPanel
from .word_panel import graph_definition, header_height, status_line, word_panel, word_panel_height
from .writing_panel import WritingPanel


RECORD_PANELS = {"records": UserRecordPanel, "writing": WritingPanel}


def graph_rows(region, tree, progress, columns, height, controls_height, browsing=True,
               *, canvas=None, definitions=None):
    """Keep the title and progress outside the word and branch panels."""
    padding = 0 if columns < 62 else 1
    width = min(columns - 2 - padding * 2, 76)
    if definitions and definitions.expanded:
        browsing = False
    if region == "header":
        top = header_height(height)
        rows = graph_header(tree, width, progress, top, canvas=canvas,
                            shortcuts=browsing and not stacked_navigation(columns, height))
        title = [[("", " " * (1 + padding), None), *row] for row in rows]
        if browsing and stacked_navigation(columns, height):
            title.extend([("", " " * (1 + padding), None), *row] for row in navigation_rows(tree, canvas))
        return title + word_panel(tree, progress, width, height, padding, definitions)

    available = height - word_panel_height(height) - controls_height
    if definitions:
        available -= definitions.extra(tree, height, width)
    if browsing and stacked_navigation(columns, height):
        available -= NAVIGATION_ROWS
    if canvas:
        return canvas.render(tree, progress, min(columns, 80), available)
    return tree_panel(tree, progress, columns, available, browsing)


def screen(tree, progress, canvas=None):
    keys = KeyBindings()
    records = None
    definitions = Definitions()
    reveal_task = None
    phase = "browse"
    history = []
    page = 0
    message = ""
    editor = TextArea(multiline=False, prompt=" > ", height=1, style=NODE, wrap_lines=False)
    editing = Condition(lambda: phase in ("edit", "find"))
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
        if not canvas and tree.has_more:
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
            if canvas:
                canvas.remember(tree)
        except (OSError, ValueError) as error:
            app.exit(exception=error)
        app.invalidate()

    def dispatch(action):
        nonlocal phase, page, message, history, records
        if action == "q":
            app.exit(result="q")
            return
        if isinstance(action, tuple) and action[0] == "record" and (not records or phase != "browse"):
            return
        leave_records = records and action == "escape" and not definitions.expanded
        if canvas and phase == "browse" and (action == "u" or leave_records):
            panels = list(RECORD_PANELS.values())
            index = panels.index(type(records)) + 1 if records else 0
            if leave_records or index == len(panels):
                records.close(tree)
                records = None
            else:
                records = panels[index](progress, records)
            return
        if phase == "find":
            if action == "clear":
                editor.text = ""
            elif action in ("compare", "cancel"):
                if action == "compare":
                    records.find(editor.text)
                editor.text = ""
                phase = "browse"
                app.layout.focus(body)
            return
        if phase == "browse" and action in ("meanings", "m") and not tree.testing:
            stop_auto_reveal()
            definitions.toggle(tree)
            return
        if definitions.expanded:
            if action in ("up", "down", "pageup", "pagedown", "home", "end"):
                definitions.move(action)
                return
            if action in ("escape", "m"):
                definitions.expanded = False
                return
            if action == "enter":
                action = ("sense", definitions.cursor)
            definitions.expanded = False
        if isinstance(action, tuple) and action[0] == "sense":
            if phase == "browse" and not tree.testing:
                stop_auto_reveal()
                definitions.select(tree, action[1])
                if not records:
                    progress.show(tree.pos)
                start_auto_reveal()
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
            if not records:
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
        if records:
            if action == "/" and records.view:
                phase, message = "find", ""
                app.layout.focus(editor)
            elif records.act(action, tree, canvas):
                records = None
            return
        previous = (tree.pos.word, tree.pos.sense)
        stop_auto_reveal()
        if canvas and action in ("+", "all", "n"):
            return
        opening = canvas and canvas.opens_node(action)
        if canvas and canvas.act(action, tree, on_page=progress.pause):
            if opening or previous != (tree.pos.word, tree.pos.sense):
                progress.show(tree.pos)
            return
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
            if (definitions.expanded or records and phase == "browse") and event.event_type in (
                    MouseEventType.SCROLL_UP, MouseEventType.SCROLL_DOWN):
                direction = "up" if event.event_type == MouseEventType.SCROLL_UP else "down"
                choose(direction if definitions.expanded else "wheel-" + direction)
            elif action and event.event_type == MouseEventType.MOUSE_UP:
                choose(action)
        return handle

    def bind(key, action, active):
        keys.add(key, eager=True, filter=active)(lambda event: choose(action))
        if len(key) == 1 and key.isalpha():
            keys.add(key.upper(), eager=True, filter=active)(lambda event: choose(action))

    for key in ("up", "down", "left", "right", "tab", "enter", "escape", "m", "n", "r", "q", "/", "d"):
        bind(key, key, browsing)
    if canvas:
        for key in ("u", "s-tab", *getattr(canvas.source, "extra_keys", ())):
            bind(key, key, browsing)
        bind("f", "f", browsing & Condition(lambda: records is not None and records.view is not None))
    for key in ("pageup", "pagedown", "home", "end"):
        bind(key, key, browsing & Condition(lambda: definitions.expanded or records is not None))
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
            rows = graph_rows(region, tree, progress, columns, height, controls_height(), browsing(),
                              canvas=records or canvas, definitions=definitions)
        elif region == "prompt":
            prompt = records.view.search_prompt if phase == "find" else f"Explain {tree.pos.word} in your own words"
            rows = [[(GROUP, clip(prompt, width), None)]]
        elif region == "actions":
            submit = "Find" if phase == "find" else "Show definition"
            rows = [[(FOCUS, f" Enter  {submit} ", "compare"),
                     (LABEL, "   F3 Clear", "clear"), (LABEL, "   Esc Cancel", "cancel")],
                    [(GROUP, message, None)]]
        elif phase == "compare":
            rows, page = comparison_rows(editor.text, graph_definition(tree), width, page)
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
                mouse = action or definitions.expanded or (records and region == "body")
                fragments.append((style, text, click(action)) if mouse else (style, text))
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
        stacked = browsing() and not definitions.expanded and stacked_navigation(columns, height)
        width = min(max(columns, 60) - (2 if columns < 62 else 4), 76)
        return (word_panel_height(max(16, height)) + (NAVIGATION_ROWS if stacked else 0)
                + definitions.extra(tree, max(16, height), width))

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


def text_canvas_menu(tree, progress, canvas):
    """Keep the JSON-backed neighbor flow when a terminal uses text prompts."""
    from .relationship_neighbors import METHODS
    from .navigation_map import DIRECTIONS

    source = canvas.source
    while True:
        canvas.sync(tree)
        canvas.remember(tree)
        route = canvas.route
        links = ([link for _, link in sorted(route.page.nodes.items())]
                 if route else source.links(tree))
        options = {}
        for index, link in enumerate(links):
            label = canvas.link_label(tree, link)
            state, _ = progress.status(link.word, link.sense)
            options[f"neighbor-{index}"] = f"{label}  ·  {STATUS_LABELS[state]}"

        options.update((key, panel.panel_name) for key, panel in RECORD_PANELS.items())
        options["input"] = f"Input method  {METHODS[source.method]}"
        if source.method != "dictionary" and links:
            options["shuffle"] = "Restore ranked order" if source.shuffle else "Shuffle placement"
        if source.method != "dictionary":
            options["list"] = "Stored candidates" if route else "Continuous map"
        if route:
            options.update((direction, f"Page {direction}") for direction in DIRECTIONS)
            options["i"] = "Hide map details" if source.inspect_map else "Show map details"
            if source.inspect_map:
                for _, label, key in canvas.map_details(tree)[0]:
                    if key != "i":
                        options[key] = label.strip()
        if source.has_probes:
            options["probe"] = "Next prepared meaning"
        _, record = progress.status(tree.pos.word, tree.pos.sense)
        if tree.testing:
            options["explain"] = "Try again" if record["test_count"] else "Explain this meaning"
        if record["word_checks"]:
            options["history"] = "Answer history"
        options.update(d="Selected meaning details",
                       test="Switch to Explore" if tree.testing else "Switch to Test",
                       random="Random meaning", search="Search", close="Close graph", back="Back")

        explored, percentage = progress.coverage(len(tree.senses))
        definition = "Definition hidden (Test mode)." if tree.testing else tree.definition
        location = str(canvas.page) if route else f"{len(links)} stored candidates"
        prompt = (f"Words explored  {explored:,} / {len(tree.senses):,}  ·  {percentage:.4f}%\n"
                  f"{tree.pos.word}  {tree.info}  ·  {status_line(progress, tree.pos.word, tree.pos.sense)}\n"
                  f"{definition}\n{location}  ·  {canvas.title}")
        hint = route.page.notice if route else source.empty_hint(tree)
        if route and source.inspect_map:
            for row in canvas.map_details(tree)[1:]:
                prompt += "\n" + "".join(text for _, text, _ in row)
        if hint and (route or not links):
            prompt += "\n" + hint
        action = terminal.menu("Explore Graph", prompt, options, True)
        if action in RECORD_PANELS:
            RECORD_PANELS[action](progress).plain(tree, canvas)
            continue
        if action.startswith("neighbor-"):
            return "neighbor", links[int(action.removeprefix("neighbor-"))]
        controls = {"input": "x", "shuffle": "v", "probe": "p", "list": "l", "random": "r"}
        key = "escape" if action == "back" else action
        if action in DIRECTIONS:
            key = ("page", action)
        if route and canvas.is_page_action(key):
            canvas.act(key, tree, on_page=progress.pause)
        elif route and action in ("i", "g", "b", "z"):
            canvas.act(action, tree)
        elif action in controls:
            canvas.act(controls[action], tree)
            if action in ("probe", "random"):
                progress.show(tree.pos)
        elif action == "test":
            tree.testing = not tree.testing
        elif action == "search":
            return "/"
        elif action in ("explain", "history"):
            return action
        elif action == "d":
            return action
        elif action == "close":
            return "q"
        elif action == "back":
            return None if tree.back() else "q"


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


def explore(plain=False, start="forest", root=None, *, canvas=None):
    if root is None:
        root = profile.select(None, partial(terminal.profile_prompt, use_plain=plain))
    tree = WordTree(start)
    with closing(explore_progress.Store(root)) as progress:
        if canvas:
            canvas.resume(tree, progress)
        while True:
            w, h = shutil.get_terminal_size()
            use_text = plain or w < 60 or h < 16
            if canvas:
                canvas.remember(tree)
            progress.show(tree.pos)
            try:
                if use_text and canvas is not None and hasattr(canvas.source, "links"):
                    action = text_canvas_menu(tree, progress, canvas)
                else:
                    action = text_menu(tree, progress) if use_text else screen(tree, progress, canvas)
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
            elif isinstance(action, tuple) and action[0] == "neighbor":
                if canvas:
                    canvas.open_link(tree, action[1])
                else:
                    tree.open(action[1])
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
                if canvas:
                    link = canvas.selected_link(tree)
                    details = [f"{canvas.link_label(tree, link)}  ·  {link.sense}",
                               status_line(progress, link.word, link.sense)]
                    if not tree.testing:
                        details.append(" ".join(tree.records[link.sense]["definition"]))
                        examples = tree.records[link.sense].get("example", [])
                        if examples:
                            example = examples[0]
                            details.append(example if isinstance(example, str) else example.get("text", ""))
                    if canvas.route:
                        relation = canvas.map_details(tree)[2]
                        details.extend(["", "".join(text for _, text, _ in relation)])
                else:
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
