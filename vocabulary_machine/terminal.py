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


def report(record):
    summary = record["summary"]
    print(f"\n{record['language']} | {record['respondent']} | {record['kind']} | "
          f"{record['mode']} | {summary['total']} words | {summary['assisted']} with hints")
    if "outcomes" in summary:
        def counts(row):
            return f"{row['correct']} correct, {row['incorrect']} incorrect, {row['not_sure']} not sure"
        print(counts(summary["outcomes"]))
        for group, row in summary["bands"].items():
            print(f"  Band {group} ({row['total']})  {counts(row)}  •  {row['assisted']} with hints")
    else:
        print("Self-ratings   " + "   ".join(f"{RATINGS[k]} {v}" for k, v in summary["self_ratings"].items()))
    if record["kind"] == "learn":
        print(f"{summary['new']} new words, {summary['reviewed']} reviews")
    else:
        print("This result describes only the sampled meanings.")
    for q, r in zip(record["questions"], record["responses"]):
        label = r["outcome"].replace("_", " ") if "choice" in r else RATINGS[r["rating"]]
        answer = q["choices"][r["choice"]] if "choice" in r else r["explanation"]
        print(f"\n{q['word']}  |  {label}" + ("  |  hint used" if r["hint_used"] else ""))
        print(f"  You answered  {answer}\n  Reference     {q['meaning']}")
        if "progress" in r:
            print(f"  Next review   {r['progress']['due']}")
    print(f"\nRun ID  {record['id']}")
