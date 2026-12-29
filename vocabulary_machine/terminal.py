"""Keyboard, mouse and plain text views of the same questions."""

import re
import shutil

from .session import RATINGS


def _width(columns, title, prompt, options, hint=None):
    from prompt_toolkit.utils import get_cwidth

    available = max(36, columns - 4)
    longest = max((get_cwidth(line) for line in (prompt, hint or "")
                   for line in line.splitlines()), default=0)
    widest_row = max(map(get_cwidth, options.values()), default=0) + 10
    preferred = max(48 if hint or not options else 36, get_cwidth(title) + 10, longest, widest_row)
    return min(columns, available, 96, preferred)


def _option_text(prefix, label, width):
    from textwrap import fill
    from prompt_toolkit.utils import get_cwidth

    if get_cwidth(prefix + label) <= width or width <= len(prefix):
        return prefix + label
    return fill(label, width, initial_indent=prefix, subsequent_indent=" " * len(prefix),
                break_on_hyphens=False)


def _highlight_target(text, target, base_style):
    """Highlight exact occurrences of the current vocabulary target."""
    if not target:
        return [(base_style, text)]
    pattern = re.compile(r"(?<!\w)" + re.escape(target) + r"(?!\w)", re.IGNORECASE)
    fragments = []
    start = 0
    for match in pattern.finditer(text):
        if match.start() > start:
            fragments.append((base_style, text[start:match.start()]))
        fragments.append(("bold bg:#ffcc87 #102334", match.group()))
        start = match.end()
    if start < len(text) or not fragments:
        fragments.append((base_style, text[start:]))
    return fragments


def fits(title, prompt, options, hint=None, *, menu=False):
    from prompt_toolkit.utils import get_cwidth

    columns, height = shutil.get_terminal_size()
    width = _width(columns, title, prompt, options, hint)
    if width < 36 or len(options) > 9:
        return False
    lines = ["LATTICE   " + title, *prompt.split("\n")]
    for label in options.values():
        lines.extend(_option_text(" " * (6 if menu else 9), label, width).splitlines())
    if hint:
        lines.extend(hint.splitlines())
    # Include controls, the input field and space for validation feedback.
    extra = 2 if menu else 3 + int(not options) + int(width < 48)
    if menu and title == "Home" and "history" in options:
        extra += 1
    return sum(max(1, (get_cwidth(line) + width - 1) // width) for line in lines) + extra <= height


def _gap():
    from prompt_toolkit.layout import Dimension, Window

    # Spend spare rows on spacing only after the content fits.
    return Window(height=Dimension(preferred=0, max=1))


def _panel(title, width, rows):
    """Center the live widgets so their mouse targets move with the content."""
    from prompt_toolkit.layout import HSplit, VSplit, Window
    from prompt_toolkit.layout.containers import HorizontalAlign, VerticalAlign
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.utils import get_cwidth

    def heading():
        label = title()
        space = max(3, width() - 7 - get_cwidth(label))
        return [("bold #b3c4e3", "LATTICE" + " " * space + label)]

    header = Window(FormattedTextControl(heading), wrap_lines=True, dont_extend_height=True)
    panel = HSplit([header, _gap(), *rows], width=width, align=VerticalAlign.CENTER)
    return VSplit([panel], align=HorizontalAlign.CENTER)


class Back(Exception):
    """Return to the previous view without submitting input."""


class Home(Exception):
    """Return to the subject picker."""


def menu(title, prompt, options, use_plain, *, summary=None):
    if summary is not None and not use_plain:
        actions = {k: v for k, v in options.items() if k not in ("back", "home")}
        if fits(title, summary, actions, menu=True):
            while True:
                result, _ = screen(title, summary, actions, menu=True, plan=True)
                if result != "details":
                    return result
                # Keep the current selection while the learner inspects the plan.
                menu("Session details", prompt, {"back": "Back"}, False)

    home = title == "Home" and "history" in options
    if not use_plain and fits(title, prompt, options, menu=True):
        return screen(title, prompt, options, menu=True)[0]
    print(f"\nLATTICE   {title}\n{prompt}")
    first = 0 if "explore" in options else 1
    for index, label in enumerate(options.values(), first):
        if home and list(options)[index - 1] == "history":
            print("\nYour activity")
        print(f"  {index}. {label}")
    while True:
        default = "0" if first == 0 and "learn" not in options else "1"
        value = input(f"Number [{default}] > ").strip().lower() or default
        if value in map(str, range(first, first + len(options))):
            return list(options)[int(value) - first]
        if value in options:
            return value
        if value == "/back":
            return "back" if "back" in options else "exit"
        print("Choose a number above.")


def field(title, prompt, use_plain, default=""):
    if not use_plain:
        return screen(title, prompt, {}, path_action="Apply", default=default)[0]
    print(f"\n{title}\n{prompt}")
    while True:
        answer = input("Value or /back > ").strip() or default
        if answer == "/back":
            raise Back
        if answer:
            return answer


def profile_prompt(message, default, use_plain):
    if use_plain:
        print(message)
        while True:
            action = input("[O]pen a profile, [C]reate one or [B]ack? ").strip().lower()
            if action in ("b", "back"):
                raise Back
            if action in ("o", "open", "c", "create"):
                break
        create = action.startswith("c")
        prompt = f"New folder [{default}] " if create else "Profile folder or profile.json > "
        value = input(prompt).strip().strip('"')
    else:
        options = {"open": "Open an existing profile", "create": "Create a new profile", "back": "Back"}
        action, _ = screen("Profile", message, options, menu=True, shortcuts="ocb")
        if action == "back":
            raise Back
        create = action == "create"
        prompt = (f"Enter a new or empty folder.\nLeave blank to use {default}"
                  if create else "Enter a profile folder or the path to profile.json.")
        value, _ = screen("Profile", prompt, {}, path_action=action.title(),
                          default=str(default) if create else "")
        value = value.strip('"')
    if value == "/back":
        raise Back
    return create, value or (default if create else None)


def plain(title, prompt, options, hint, *, guided=False, focus_word=None):
    print(f"\n{title}\n{prompt}")
    for index, label in enumerate(options.values(), 1):
        print(f"  {index}. {label}")
    if hint:
        print("Type /hint to see a hint.")
    if guided:
        print("Enter submits. Use /clear to reset or /back to leave without saving.")
    used = False
    while True:
        value = input("Number > " if options else "Your explanation > ").strip()
        if guided and value == "/back":
            raise Back
        if guided and value == "/clear":
            continue
        if value == "/hint" and hint:
            used = True
            print(hint)
        elif options and value in map(str, range(1, len(options) + 1)):
            return list(options)[int(value) - 1], used
        elif value and not options:
            return value, used
        else:
            print("Choose a number above." if options else "Enter an explanation or type 'not sure'.")


def screen(title, prompt, options, hint=None, *, menu=False, shortcuts="", path_action=None,
           default="", guided=False, plan=False, focus_word=None):
    from prompt_toolkit import Application
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import Layout, Window
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.mouse_events import MouseEventType
    from prompt_toolkit.utils import get_cwidth
    from prompt_toolkit.widgets import TextArea

    home = menu and title == "Home" and "history" in options

    def width():
        return _width(app.output.get_size().columns, title, prompt, options, hint)

    keys = KeyBindings()
    editor = TextArea(multiline=False, prompt=" > ", height=1, style="bg:#203448 #ffffff")
    selected = next(iter(options)) if menu else None
    first = 0 if menu and "explore" in options else 1
    if first == 0 and "learn" in options:
        selected = "learn"
    shown = used = False
    message = ""
    accent = "bold #60d9c7"
    active = "bold bg:#60d9c7 #102334"
    idle = "bg:#203448 #f2f5fa"

    def choose(key):
        nonlocal selected, message
        if menu:
            app.exit(result=(key, False))
            return
        selected = key if key != selected else None
        message = ""

    def move(step):
        nonlocal selected
        values = list(options)
        index = values.index(selected) if selected else (-1 if step > 0 else 0)
        selected = values[(index + step) % len(values)]

    def clear():
        choose(None)
        editor.text = ""

    def toggle():
        nonlocal shown, used
        shown = not shown
        used = True

    def submit():
        nonlocal message
        answer = selected if options else editor.text.strip() or default
        if answer:
            app.exit(result=(answer, used))
        elif path_action:
            message = "Enter a value first."
        else:
            message = "Choose an answer first." if options else "Type an explanation or 'not sure'."

    def cancel():
        app.exit(exception=KeyboardInterrupt())

    def back():
        if plan:
            choose("back")
        elif menu:
            choose("back" if "back" in options else "exit")
        else:
            app.exit(exception=Back())

    def bind(key, action):
        keys.add(key, eager=True)(lambda event: action())

    def click(action):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                action()
        return handle

    def line(content, focus=False):
        return Window(FormattedTextControl(content, focusable=focus, show_cursor=False),
                      wrap_lines=True, dont_extend_height=True)

    def option(number, key, label):
        action = lambda: choose(key)
        bind(str(number), action)
        if menu and shortcuts:
            letter = shortcuts[number - 1]
            bind(letter, action)
            bind(letter.upper(), action)

        def content():
            if menu:
                prefix = f" {'>' if selected == key else ' '} {number}. "
            else:
                prefix = f" {number}  {'[x]' if selected == key else '[ ]'}  "
            columns = width()
            text = _option_text(prefix, label, columns)
            padded = "\n".join(row + " " * max(0, columns - get_cwidth(row)) for row in text.split("\n"))
            return [(active if selected == key else idle, padded, click(action))]

        return line(content, focus=True)

    def controls():
        if menu and len(options) == 1 and "back" in options:
            return [("#a3abc0", "Enter or Esc to go back")]
        if menu:
            numbers = f"{first}\u2013{first + len(options) - 1}" if len(options) > 1 else str(first)
            return [("#a3abc0", f"Click or press {numbers}  \u00b7  \u2191 \u2193 and Enter")]
        buttons = [(idle, " F3  Clear ", click(clear)), ("", "  ")]
        if hint:
            buttons.extend([(active if shown else idle, " F2  Hide hint " if shown else " F2  Hint ",
                             click(toggle)), ("", "  ")])
        return buttons + [(active, f" Enter  {path_action or 'Submit'} ", click(submit))]

    bind("enter", submit)
    if plan or guided or path_action or (menu and ("back" in options or "exit" in options)):
        bind("escape", back)
    if plan:
        bind("d", lambda: choose("details"))
        bind("D", lambda: choose("details"))
    if plan or (menu and "home" in options):
        bind("home", lambda: choose("home"))
    if not menu:
        bind("f3", clear)
    if options:
        bind("up", lambda: move(-1))
        bind("down", lambda: move(1))
    bind("c-c", cancel)
    if hint:
        bind("f2", toggle)

    def footer():
        if plan:
            muted = "#a3abc0"
            return [(muted, "Esc Back", click(back)), ("", "    "),
                    (muted, "Home", click(lambda: choose("home"))), ("", "    "),
                    (muted, "D Details", click(lambda: choose("details")))]
        if guided or path_action:
            label = " Esc  Leave without saving " if guided else " Esc  Back "
            return [(idle, label, click(back))]
        return [("#a3abc0", "Esc to go back" if "back" in options else "Ctrl+C to quit")]

    rows = [line(lambda: _highlight_target(prompt, focus_word, accent))]
    if not home:
        rows.append(_gap())
    for number, (key, label) in enumerate(options.items(), first):
        if plan and key == "settings" and number > 1:
            rows.append(_gap())
        if home and key == "history":
            rows.extend([_gap(), line([(accent, "Your activity")])])
        if home and key == "exit":
            rows.append(_gap())
        rows.append(option(number, key, label))
    if not options:
        rows.append(editor)
    if not menu:
        rows.append(line(lambda: [("#ffcc87", hint if shown else message)]))
    rows.append(_gap())
    if not plan:
        rows.append(line(controls))
    if not (menu and len(options) == 1 and "back" in options):
        rows.append(line(footer))
    layout = Layout(_panel(lambda: title, width, rows))
    app = Application(layout=layout, key_bindings=keys, mouse_support=True, full_screen=True)
    return app.run()


def collect(session, use_plain):
    from .reports import source_label

    def ask(title, prompt, options, hint, focus_word=None):
        title = f"{source_label(session)}  |  {title}"
        view = plain if use_plain or not fits(title, prompt, options, hint) else screen
        return view(title, prompt, options, hint, guided=True, focus_word=focus_word)

    answers, ratings, hints = {}, {}, set()
    questions = session["questions"]
    learning = session["kind"] == "learn"

    def rate(q, counter):
        context = f"\n{q['context']}" if q.get("context") else ""
        prompt = (f"{q['word']}  ({q['pos']}){context}\n\n"
                  f"Your explanation  {answers[q['id']]}\nReference  {q['meaning']}\n"
                  "How close was your explanation?")
        ratings[q["id"]], _ = ask(f"Self-rating  {counter}", prompt, RATINGS, None,
                                  focus_word=q["word"])

    for i, q in enumerate(questions, 1):
        counter = f"{i} / {len(questions)}"
        title = session["mode"].title()
        if learning:
            title = "Review" if q["previous"] else "New word"
            if q.get("dictionary_card"):
                title += " / Dictionary"
        instruction = ("Choose the meaning." if "choices" in q else
                       q.get("prompt", "Explain the meaning in your own words."))
        context = f"\n{q['context']}" if q.get("context") else ""
        prompt = f"{q['word']}  ({q['pos']}){context}\n\n{instruction}"
        answer, used = ask(f"{title}  {counter}", prompt, q.get("choices", {}), q["hint"],
                           focus_word=q["word"])
        answers[q["id"]] = answer
        if used:
            hints.add(q["id"])
        if learning:
            rate(q, counter)
    if session["mode"] == "explain" and not learning:
        for i, q in enumerate(questions, 1):
            rate(q, f"{i} / {len(questions)}")
    return answers, ratings, hints


def result_actions(record, use_plain, remaining, *, history=False):
    """Return True to put a fresh selection on the plan, without starting it."""
    from . import reports

    body = reports.summary(record) + f"\nRun ID          {record['id']}"
    destination = "Session history" if history else "Vocabulary"
    if remaining == 0:
        body += "\nNo fresh questions left in this selection."
    elif remaining:
        body += f"\n{remaining} fresh questions available in this series."
    if use_plain:
        print("\n" + body)
        while True:
            more = "[C] Use fresh questions in next plan   " if remaining else ""
            action = input(more + f"[R]eview   [Enter] {destination} > ").strip().lower()
            if action in ("c", "continue") and remaining:
                return True
            if action in ("r", "review"):
                reports.print_details(record)
            elif action in ("", "x", "exit", "q", "back", "/back"):
                return False

    from prompt_toolkit import Application
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import Layout, Window
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.mouse_events import MouseEventType
    from prompt_toolkit.filters import to_filter
    from prompt_toolkit.widgets import TextArea

    items = reports.review_order(record)
    index = None
    keys = KeyBindings()
    viewer = TextArea(text=body, read_only=True, scrollbar=True, wrap_lines=True)
    viewer.window.dont_extend_height = to_filter(True)
    accent = "bold bg:#60d9c7 #102334"
    idle = "bg:#203448 #f2f5fa"

    def show(position):
        nonlocal index
        index = position
        viewer.text = body if index is None else reports.detail(*items[index])
        viewer.buffer.cursor_position = 0

    def title():
        if index is None:
            return "Session history" if history else "Result saved"
        return f"Review   {index + 1} / {len(items)}"

    def actions():
        if index is not None:
            if index > 0:
                yield "left", "Prev", lambda: show(index - 1)
            if index + 1 < len(items):
                yield "right", "Next", lambda: show(index + 1)
            yield "b", "Back", lambda: show(None)
        else:
            if remaining:
                yield "c", "Plan fresh questions", lambda: app.exit(result=True)
            yield "r", "Review", lambda: show(0)
        yield "x", destination, lambda: app.exit(result=False)

    def invoke(key):
        for shortcut, _, action in actions():
            if shortcut == key:
                action()
                return

    def click(key):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                invoke(key)
        return handle

    def controls():
        fragments = []
        used = 0
        for key, label, _ in actions():
            shortcut = {"left": "<", "right": ">", "x": "Enter" if index is None else "X"}.get(key, key.upper())
            style = accent if key == ("x" if index is None else "b") else idle
            button = f" {shortcut} {label} "
            if used + len(button) > width():
                fragments.append(("", "\n"))
                used = 0
            fragments.append((style, button, click(key)))
            used += len(button) + 1
            if used < width():
                fragments.append(("", " "))
        return fragments

    for key in ("c", "r", "b", "x", "left", "right"):
        keys.add(key, eager=True)(lambda event, shortcut=key: invoke(shortcut))
    keys.add("c-c", eager=True)(lambda event: app.exit(result=False))
    for key in ("escape", "enter"):
        keys.add(key, eager=True)(lambda event: invoke("x" if index is None else "b"))
    def width():
        columns = app.output.get_size().columns
        return min(76, columns, max(36, columns - 4))

    toolbar = Window(FormattedTextControl(controls), wrap_lines=True, dont_extend_height=True)
    layout = _panel(title, width, [viewer, _gap(), toolbar])
    app = Application(layout=Layout(layout, focused_element=viewer), key_bindings=keys,
                      mouse_support=True, full_screen=True)
    return app.run()
