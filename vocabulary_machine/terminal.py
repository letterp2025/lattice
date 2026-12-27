"""Keyboard, mouse and plain text views of the same questions."""

from .session import RATINGS


def test_mode(use_plain):
    modes = {"explain": "Explain in your own words", "choose": "Choose a meaning"}
    if not use_plain:
        return screen("Test", "How would you like to answer?", modes, menu=True)[0]
    while True:
        value = input("[1] Explain in your own words  [2] Choose a meaning > ").strip().lower()
        mode = {"1": "explain", "2": "choose"}.get(value, value)
        if mode in modes:
            return mode


def profile_prompt(message, default, use_plain):
    if use_plain:
        print(message)
        while True:
            action = input("[O]pen a profile or [C]reate one? ").strip().lower()
            if action in ("o", "open", "c", "create"):
                break
        create = action.startswith("c")
        prompt = f"New folder [{default}] " if create else "Profile folder or profile.json > "
        value = input(prompt).strip().strip('"')
    else:
        options = {"open": "Open an existing profile", "create": "Create a new profile"}
        action, _ = screen("Profile", message, options, menu=True, shortcuts="oc")
        create = action == "create"
        prompt = (f"Enter a new or empty folder.\nLeave blank to use {default}"
                  if create else "Enter a profile folder or the path to profile.json.")
        value, _ = screen("Profile", prompt, {}, path_action=action.title(),
                          default=str(default) if create else "")
        value = value.strip('"')
    return create, value or (default if create else None)


def plain(title, prompt, options, hint):
    print(f"\n{title}\n{prompt}")
    for index, label in enumerate(options.values(), 1):
        print(f"  {index}. {label}")
    if hint:
        print("Type /hint to see a hint.")
    used = False
    while True:
        value = input("Number > " if options else "Your explanation > ").strip()
        if value == "/hint" and hint:
            used = True
            print(hint)
        elif options and value in map(str, range(1, len(options) + 1)):
            return list(options)[int(value) - 1], used
        elif value and not options:
            return value, used
        else:
            print("Choose a number above." if options else "Enter an explanation or type 'not sure'.")


def screen(title, prompt, options, hint=None, *, menu=False, shortcuts="", path_action=None, default=""):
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
            message = "Enter the path to your profile."
        else:
            message = "Choose an answer first." if options else "Type an explanation or 'not sure'."

    def cancel():
        app.exit(exception=KeyboardInterrupt())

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
    if not menu:
        bind("f3", clear)
    if options:
        bind("up", lambda: move(-1))
        bind("down", lambda: move(1))
    bind("c-c", cancel)
    if hint:
        bind("f2", toggle)
    rows = [line([("bold #b3c4e3", " VOCABULARY MACHINE     " + title)]),
            line([(accent, "\n" + prompt + "\n")])]
    if options:
        rows.extend(option(i, k, v) for i, (k, v) in enumerate(options.items(), 1))
    else:
        rows.append(editor)
    rows.extend([line(lambda: [("#ffcc87", "\n" + (hint if shown else message))]),
                 line(controls), line([("#a3abc0", " Ctrl+C  Quit")])])
    app = Application(layout=Layout(HSplit(rows)), key_bindings=keys,
                      mouse_support=True, full_screen=True)
    return app.run()


def collect(session, use_plain):
    ask = plain if use_plain else screen
    answers, ratings, hints = {}, {}, set()
    questions = session["questions"]
    learning = session["kind"] == "learn"

    def rate(q, counter):
        prompt = (f"{q['word']}  ({q['pos']})\n{q['context']}\n\n"
                  f"Your explanation  {answers[q['id']]}\nReference  {q['meaning']}\n"
                  "How close was your explanation?")
        ratings[q["id"]], _ = ask(f"Self-rating  {counter}", prompt, RATINGS, None)

    for i, q in enumerate(questions, 1):
        counter = f"{i} / {len(questions)}"
        title = session["mode"].title()
        if learning:
            title = "Review" if q["previous"] else "New word"
        instruction = "Choose the meaning." if "choices" in q else "Explain the meaning in your own words."
        prompt = f"{q['word']}  ({q['pos']})\n{q['context']}\n\n{instruction}"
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


def result_actions(record, use_plain, remaining):
    """The record is already committed. Return True only for an explicit continuation."""
    from . import reports

    body = reports.summary(record)
    if remaining == 0:
        body += "\nNo fresh questions left in this selection."
    elif remaining:
        body += f"\n{remaining} fresh questions available in this series."
    if use_plain:
        print("\n" + body)
        while True:
            more = "[C]ontinue assessment   " if remaining else ""
            action = input(more + "[R]eview   [Enter] Exit > ").strip().lower()
            if action in ("c", "continue") and remaining:
                return True
            if action in ("r", "review"):
                reports.print_details(record)
            elif action in ("", "x", "exit", "q"):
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

    def title():
        heading = "RESULT SAVED" if index is None else f"REVIEW   {index + 1} / {len(items)}"
        return [("bold #60d9c7", f" VOCABULARY MACHINE     {heading}")]

    def actions():
        if index is not None:
            if index > 0:
                yield "left", "Prev", lambda: show(index - 1)
            if index + 1 < len(items):
                yield "right", "Next", lambda: show(index + 1)
            yield "b", "Back", lambda: show(None)
        else:
            if remaining:
                yield "c", "Continue assessment", lambda: app.exit(result=True)
            yield "r", "Review", lambda: show(0)
        yield "x", "Exit", lambda: app.exit(result=False)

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
            shortcut = {"left": "<", "right": ">"}.get(key, key.upper())
            style = accent if key in ("c", "b") else idle
            fragments.extend([(style, f" {shortcut} {label} ", click(key)), ("", " ")])
        return fragments

    for key in ("c", "r", "b", "x", "left", "right"):
        keys.add(key, eager=True)(lambda event, shortcut=key: invoke(shortcut))
    keys.add("c-c", eager=True)(lambda event: app.exit(result=False))
    keys.add("enter", eager=True)(lambda event: invoke("x" if index is None else "b"))
    layout = HSplit([
        Window(FormattedTextControl(title), height=1),
        viewer,
        Window(FormattedTextControl(controls), height=1),
    ])
    app = Application(layout=Layout(layout, focused_element=viewer), key_bindings=keys,
                      mouse_support=True, full_screen=True)
    follow_up = app.run()
    print("\n" + body)
    return follow_up
