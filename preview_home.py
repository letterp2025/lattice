"""Preview Lattice in an isolated terminal with temporary learner data."""

import argparse
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from prompt_toolkit import Application
from prompt_toolkit.application import create_app_session
from prompt_toolkit.data_structures import Size
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from vocabulary_machine import profile
from vocabulary_machine.app import App, Subject


class PreviewComplete(Exception):
    """Stop after rendering the requested screen without answering it."""


def tour():
    """Keys for a one-word session, including a return through history."""
    return iter([
        ("home", "1"), ("english", "click:Vocabulary"), ("vocabulary", "3"),
        ("settings", "1"), ("methods", "6"), ("settings-back", "8"),
        ("plan", "d"), ("details", "1"), ("resume", "1"), ("explain", "A sample explanation.\r"),
        ("rating", "1\r"), ("result", "r"), ("review", "b"), ("summary", "\r"),
        ("updated", "4"), ("history", "1"), ("saved", "\r"),
        ("history-back", "2"), ("plan-back", "1"), ("answer-format", "1"), ("choice-plan", "1"),
        ("multiple-choice", "1\r"), ("choice-result", "\r"), ("return-home", "click:Home"),
        ("profile-menu", "3"),
        ("profile", "1"), ("finish", "4"),
    ])


def question_preview():
    """Navigate to one real multiple-choice prompt and stop before answering."""
    yield from [
        ("home", "1"),
        ("english", "click:Vocabulary"),
        ("vocabulary", "2"),
        ("answer-format", "1"),
        ("plan", "1"),
        ("multiple-choice", "finish"),
    ]


def capture(folder, sizes, extended=False, steps=None):
    output = DummyOutput()
    output.get_size = lambda: sizes[0]
    home = App(SimpleNamespace(pack=None, profile=None, command=None), False)
    if extended:
        for name in ("German", "Mathematics", "Music"):
            home.subjects[name] = Subject(name, {})
    original = Application.run
    phase = 0

    def render(app):
        nonlocal phase
        screen = app.renderer.last_rendered_screen
        if screen is None or app.is_done:
            return
        h, w = sizes[0]
        name = f"{w}x{h}" + ("-extended" if extended else "") + f"-{phase}"
        if steps:
            try:
                page, keys = next(steps)
            except StopIteration:
                app.exit(result=("exit", False))
                return
            name = f"{w}x{h}-{page}"
        lines, html = [], []
        for y in range(h):
            row = screen.data_buffer[y]
            line, spans = "", []
            for x in range(w):
                cell = row[x]
                line += cell.char
                attrs = app.renderer.style.get_attrs_for_style_str(cell.style)
                css = "".join(f"{key}:#{value};" for key, value in
                              (("color", attrs.color), ("background", attrs.bgcolor))
                              if value and len(value) == 6)
                if attrs.bold:
                    css += "font-weight:bold"
                if not spans or spans[-1][0] != css:
                    spans.append([css, ""])
                spans[-1][1] += escape(cell.char)
            lines.append(line)
            html.append("".join(f'<span style="{s}">{v}</span>' for s, v in spans))
        (folder / (name + ".txt")).write_text("\n".join(lines), encoding="utf8")
        (folder / (name + ".html")).write_text(
            '<meta charset="utf-8"><body style="background:#0c0c0c;color:white;margin:0">'
            '<pre style="margin:0;font:16px/1.25 monospace">' + "\n".join(html) + "</pre>", encoding="utf8")
        print(name, flush=True)
        phase += 1
        if steps:
            if keys == "finish":
                app.exit(exception=PreviewComplete())
                return
            if keys == "wait":
                return
            if keys.startswith("click:"):
                target = keys.removeprefix("click:")
                y, x = next((i, row.index(target) + 1) for i, row in enumerate(lines, 1) if target in row)
                keys = f"\x1b[<0;{x};{y}M\x1b[<0;{x};{y}m"
            pipe.send_text(keys)
        elif phase == 1:
            pipe.send_text("\x1b[B" * (len(home.subjects)))
        elif len(sizes) > 1:
            sizes.pop(0)
            app.invalidate()
        else:
            app.exit(result=("exit", False))

    def run(app, *args, **kwargs):
        app.after_render += render
        return original(app, *args, **kwargs)

    try:
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=output), \
                patch.object(Application, "run", run), patch("vocabulary_machine.terminal.shutil.get_terminal_size",
                                                            return_value=(sizes[0].columns, sizes[0].rows)):
            if steps:
                with TemporaryDirectory() as temp, patch.object(profile, "registry", return_value=Path(temp) / "registry.json"):
                    home.root = profile.activate(Path(temp) / "preview", create=True)
                    data = profile.manifest(home.root)
                    data["settings"].update(daily_new=1, test_count=1)
                    profile.write(home.root / "profile.json", data)
                    home.run()
            else:
                home.run()
    except PreviewComplete:
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--tour", action="store_true", help="Include a sample learning session")
    parser.add_argument("--vocabulary-only", action="store_true",
                        help="Preview the Vocabulary plan, then exit")
    parser.add_argument("--question-preview", action="store_true",
                        help="Preview a multiple-choice question, then exit")
    args = parser.parse_args()
    folder = args.folder
    folder.mkdir(parents=True, exist_ok=True)
    if args.question_preview:
        capture(folder, [Size(44, 160)], steps=question_preview())
        raise SystemExit(0)
    if args.vocabulary_only:
        capture(folder, [Size(44, 160)], steps=iter([
            ("home", "1"), ("english", "click:Vocabulary"),
            ("vocabulary", "click:Home")]))
        raise SystemExit(0)
    for size in (Size(44, 160), Size(24, 80), Size(16, 60)):
        capture(folder, [size])
        if args.tour and size.rows == 16:
            capture(folder, [size], steps=iter([("home", "1"), ("english", "1"), ("vocabulary", "click:Home"),
                                                ("finish", "4")]))
        elif args.tour:
            capture(folder, [size], steps=tour())
    capture(folder, [Size(44, 160), Size(24, 80), Size(16, 60)], extended=True)
