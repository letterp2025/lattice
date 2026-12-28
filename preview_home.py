"""Capture the actual Home renderer in an isolated terminal, without opening a profile."""

import argparse
from html import escape
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from prompt_toolkit import Application
from prompt_toolkit.application import create_app_session
from prompt_toolkit.data_structures import Size
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from vocabulary_machine.app import App, Subject


def capture(folder, sizes, extended=False):
    output = DummyOutput()
    output.get_size = lambda: sizes[0]
    home = App(SimpleNamespace(pack=None), False)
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
        if phase == 1:
            pipe.send_text("\x1b[B" * (len(home.subjects)))
        elif len(sizes) > 1:
            sizes.pop(0)
            app.invalidate()
        else:
            app.exit(result=("exit", False))

    def run(app):
        app.after_render += render
        return original(app)

    with create_pipe_input() as pipe, create_app_session(input=pipe, output=output), \
            patch.object(Application, "run", run), patch("vocabulary_machine.terminal.shutil.get_terminal_size",
                                                        return_value=(sizes[0].columns, sizes[0].rows)):
        home.run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    folder.mkdir(parents=True, exist_ok=True)
    for size in (Size(44, 160), Size(24, 80), Size(16, 60)):
        capture(folder, [size])
    capture(folder, [Size(44, 160), Size(24, 80), Size(16, 60)], extended=True)
