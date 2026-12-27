"""Keyboard, mouse and plain text views of the same questions."""

from .session import RATINGS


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


def screen(title, prompt, options, hint):
    from prompt_toolkit import Application
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import HSplit, Layout, Window
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.mouse_events import MouseEventType
    from prompt_toolkit.widgets import TextArea

    keys = KeyBindings()
    editor = TextArea(multiline=False, prompt=" > ", height=1, style="bg:#203448 #ffffff")
    selected = None
    shown = used = False
    message = ""
    accent = "bold #60d9c7"
    active = "bold bg:#60d9c7 #102334"
    idle = "bg:#203448 #f2f5fa"

    def choose(key):
        nonlocal selected, message
        selected = key if key != selected else None
        message = ""

    def clear():
        choose(None)
        editor.text = ""

    def toggle():
        nonlocal shown, used
        shown = not shown
        used = True

    def submit():
        nonlocal message
        answer = selected if options else editor.text.strip()
        if answer:
            app.exit(result=(answer, used))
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
        return line(lambda: [(active if selected == key else idle,
                              f" {number}  {'[x]' if selected == key else '[ ]'}  {label} ",
                              click(action))], focus=True)

    def controls():
        buttons = [(idle, " F3  Clear ", click(clear)), ("", "  ")]
        if hint:
            buttons.extend([(active if shown else idle, " F2  Hide hint " if shown else " F2  Hint ",
                             click(toggle)), ("", "  ")])
        return buttons + [(active, " Enter  Submit ", click(submit))]

    bind("enter", submit)
    bind("f3", clear)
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
                 line(controls), line([("#a3abc0", " Ctrl+C  Quit without saving")])])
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
