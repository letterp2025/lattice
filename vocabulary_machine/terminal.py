"""Keyboard, mouse and plain text views of the same questions."""

import shutil

from .session import RATINGS


def fits(title, prompt, options, hint=None):
    from prompt_toolkit.utils import get_cwidth

    width, height = shutil.get_terminal_size()
    lines = [f" LATTICE     {title}", *prompt.splitlines(), *(" " * 8 + v for v in options.values())]
    if hint:
        lines.extend(hint.splitlines())
    # Reserve room for the editor, help text, actions and spacing.
    return sum(max(1, (get_cwidth(line) + width - 1) // width) for line in lines) + 7 <= height


class Back(Exception):
    """Return to the previous view without submitting input."""


class Home(Exception):
    """Return to the subject picker."""


def _home_size(prompt, options):
    from prompt_toolkit.utils import get_cwidth

    return max(36, get_cwidth(prompt), max(map(get_cwidth, options.values())) + 8), len(options) + 5


def menu(title, prompt, options, use_plain):
    home = title == "Home" and "history" in options
    if home and not use_plain:
        width, height = shutil.get_terminal_size()
        minimum, lines = _home_size(prompt, options)
        use_plain = width < minimum or height < lines or len(options) > 9
    if not use_plain and (home or fits(title, prompt, options)):
        return screen(title, prompt, options, menu=True)[0]
    print(f"\nLATTICE   {title}\n{prompt}")
    for index, label in enumerate(options.values(), 1):
        if home and list(options)[index - 1] == "history":
            print("\nYour activity")
        print(f"  {index}. {label}")
    while True:
        value = input("Number [1] > ").strip().lower() or "1"
        if value in map(str, range(1, len(options) + 1)):
            return list(options)[int(value) - 1]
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


def plain(title, prompt, options, hint, *, guided=False):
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


def screen(title, prompt, options, hint=None, *, menu=False, shortcuts="", path_action=None, default="", guided=False):
    from prompt_toolkit import Application
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import HSplit, Layout, Window
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.mouse_events import MouseEventType
    from prompt_toolkit.widgets import TextArea

    keys = KeyBindings()
    editor = TextArea(multiline=False, prompt=" > ", height=1, style="bg:#203448 #ffffff")
    selected = next(iter(options)) if menu else None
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
        if menu:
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
        if menu:
            if shortcuts:
                letter = shortcuts[number - 1]
                bind(letter, action)
                bind(letter.upper(), action)
            return line(lambda: [(active if selected == key else idle,
                                  f" {'>' if selected == key else ' '} {number}. {label.ljust(28)} ",
                                  click(action))], focus=True)
        return line(lambda: [(active if selected == key else idle,
                              f" {number}  {'[x]' if selected == key else '[ ]'}  {label} ",
                              click(action))], focus=True)

    def controls():
        if menu:
            return [("#a3abc0", " Click a row, press its number, or use Up/Down and Enter.")]
        buttons = [(idle, " F3  Clear ", click(clear)), ("", "  ")]
        if hint:
            buttons.extend([(active if shown else idle, " F2  Hide hint " if shown else " F2  Hint ",
                             click(toggle)), ("", "  ")])
        return buttons + [(active, f" Enter  {path_action or 'Submit'} ", click(submit))]

    bind("enter", submit)
    if guided or path_action or (menu and ("back" in options or "exit" in options)):
        bind("escape", back)
    if menu and "home" in options:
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
        if guided or path_action:
            label = " Esc  Leave without saving " if guided else " Esc  Back "
            return [(idle, label, click(back))]
        return [("#a3abc0", " Esc  Back" if "back" in options else " Ctrl+C  Quit")]

    if menu and title == "Home" and "history" in options:
        from prompt_toolkit.utils import get_cwidth

        width, minimum = _home_size(prompt, options)

        def home_content():
            height, columns = app.output.get_size()
            if columns < width or height < minimum:
                return [("", "Enlarge window or press Esc to exit")]
            left = " " * ((columns - width) // 2)
            muted = "#a3abc0"
            lines = []

            def row(style, text, handler=None):
                lines.append([("", left), (style, text, handler)] if handler else [("", left), (style, text)])

            def gap(extra):
                if height >= minimum + extra:
                    lines.append([])

            row("bold #b3c4e3", "LATTICE" + "Home".rjust(width - 7))
            gap(3)
            row(accent, prompt)
            for number, (key, label) in enumerate(options.items(), 1):
                if key == "history":
                    gap(1)
                    row(accent, "Your activity")
                if key == "exit":
                    gap(4)
                prefix = " > " if key == selected else "   "
                text = f"{prefix}{number}. {label}"
                row(active if key == selected else idle, text + " " * (width - get_cwidth(text)),
                    click(lambda key=key: choose(key)))
            gap(2)
            row(muted, f"Click or press 1–{len(options)}  ·  ↑ ↓ and Enter")
            row(muted, "Ctrl+C to quit")
            content = [("", "\n" * ((height - len(lines)) // 2))]
            for index, fragments in enumerate(lines):
                if index:
                    content.append(("", "\n"))
                content.extend(fragments)
            return content

        for number, key in enumerate(options, 1):
            bind(str(number), lambda key=key: choose(key))
        app = Application(layout=Layout(Window(FormattedTextControl(
            home_content, focusable=True, show_cursor=False))), key_bindings=keys,
            mouse_support=True, full_screen=True)
        return app.run()

    rows = [line([("bold #b3c4e3", " LATTICE     " + title)]),
            line([(accent, "\n" + prompt + "\n")])]
    if options:
        rows.extend(option(i, k, v) for i, (k, v) in enumerate(options.items(), 1))
    else:
        rows.append(editor)
    rows.extend([line(lambda: [("#ffcc87", "\n" + (hint if shown else message))]),
                 line(controls), line(footer)])
    app = Application(layout=Layout(HSplit(rows)), key_bindings=keys,
                      mouse_support=True, full_screen=True)
    return app.run()


def collect(session, use_plain):
    from .reports import source_label

    def ask(title, prompt, options, hint):
        title = f"{source_label(session)}  |  {title}"
        view = plain if use_plain or not fits(title, prompt, options, hint) else screen
        return view(title, prompt, options, hint, guided=True)

    answers, ratings, hints = {}, {}, set()
    questions = session["questions"]
    learning = session["kind"] == "learn"

    def rate(q, counter):
        context = f"\n{q['context']}" if q.get("context") else ""
        prompt = (f"{q['word']}  ({q['pos']}){context}\n\n"
                  f"Your explanation  {answers[q['id']]}\nReference  {q['meaning']}\n"
                  "How close was your explanation?")
        ratings[q["id"]], _ = ask(f"Self-rating  {counter}", prompt, RATINGS, None)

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
        answer, used = ask(f"{title}  {counter}", prompt, q.get("choices", {}), q["hint"])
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
    destination = "History" if history else "Vocabulary"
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
    from prompt_toolkit.layout import HSplit, Layout, Window
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.mouse_events import MouseEventType
    from prompt_toolkit.widgets import TextArea

    items = reports.review_order(record)
    index = None
    keys = KeyBindings()
    viewer = TextArea(text=body, read_only=True, scrollbar=True, wrap_lines=True)
    accent = "bold bg:#60d9c7 #102334"
    idle = "bg:#203448 #f2f5fa"

    def show(position):
        nonlocal index
        index = position
        viewer.text = body if index is None else reports.detail(*items[index])
        viewer.buffer.cursor_position = 0

    def title():
        heading = ("HISTORY" if history else "RESULT SAVED") if index is None else f"REVIEW   {index + 1} / {len(items)}"
        return [("bold #60d9c7", f" LATTICE     {heading}")]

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
        for key, label, _ in actions():
            shortcut = {"left": "<", "right": ">", "x": "Enter" if index is None else "X"}.get(key, key.upper())
            style = accent if key == ("x" if index is None else "b") else idle
            fragments.extend([(style, f" {shortcut} {label} ", click(key)), ("", " ")])
        return fragments

    for key in ("c", "r", "b", "x", "left", "right"):
        keys.add(key, eager=True)(lambda event, shortcut=key: invoke(shortcut))
    keys.add("c-c", eager=True)(lambda event: app.exit(result=False))
    for key in ("escape", "enter"):
        keys.add(key, eager=True)(lambda event: invoke("x" if index is None else "b"))
    layout = HSplit([
        Window(FormattedTextControl(title), height=1),
        viewer,
        Window(FormattedTextControl(controls), height=1),
    ])
    app = Application(layout=Layout(layout, focused_element=viewer), key_bindings=keys,
                      mouse_support=True, full_screen=True)
    return app.run()
