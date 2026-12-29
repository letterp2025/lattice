"""Compare on-demand Explore pages without recording learner activity."""

import argparse
from dataclasses import replace
from functools import partial

from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.mouse_events import MouseEventType

from vocabulary_machine.canvas_panel import CanvasPanel
from vocabulary_machine.graph_ui import GROUP, LABEL, MUTED, TEXT, clip
from vocabulary_machine.navigation_map import DIRECTIONS, MapSettings, build_map
from vocabulary_machine.relationship_neighbors import METHODS, RelationshipNeighbors
from vocabulary_machine.relationship_pack import INPUT_METHODS
from vocabulary_machine.word_tree import WordTree


class DashboardSource(RelationshipNeighbors):
    def toolbar(self, tree):
        return []  # The dashboard owns the settings row.


class Preview:
    def exposure_status(self, spelling):
        return "new", None


def dashboard(tree, source, settings):
    panel = CanvasPanel(source, map_factory=partial(build_map, settings=settings))
    panel.sync(tree)
    keys = KeyBindings()
    preview = Preview()

    def choose(action):
        nonlocal settings
        if action == "q":
            app.exit()
            return
        if action in ("g", "b", "x", "r"):
            steps = panel.route.trail if action != "r" else ()
            if action == "g":
                settings = replace(settings, overlap=settings.overlap % 3 + 1)
            elif action == "b":
                settings = replace(settings, batch=settings.batch % 8 + 1)
            elif action == "x":
                index = INPUT_METHODS.index(source.method)
                source.method = INPUT_METHODS[(index + 1) % len(INPUT_METHODS)]
            panel.map_factory = partial(build_map, settings=settings)
            panel.sync(tree, reset=True)
            for direction in steps:
                panel.act(direction, tree)
        elif action == "escape" and not panel.route.trail:
            tree.back()
        elif isinstance(action, tuple) and action[1] != panel.selected:
            panel.selected = action[1]
        else:
            panel.act(action, tree)
        panel.sync(tree)
        app.invalidate()

    def click(action):
        def handle(event):
            if event.event_type == MouseEventType.MOUSE_UP:
                choose(action)
        return handle

    def content():
        rows, columns = app.output.get_size()
        if rows < 16 or columns < 60:
            return [(MUTED, "Resize to 60 × 16 or larger. Q closes.")]
        width = min(100, columns)
        left = max(0, (columns - width) // 2)
        route = panel.route
        page = route.page
        node = page.nodes[panel.selected]
        if panel.selected in page.sources:
            parent, rank = page.sources[panel.selected]
            if panel.selected in page.incoming:
                detail = f"Incoming · {node.word} #{rank} → {parent.word}"
            else:
                detail = f"{parent.word} #{rank} → {node.word}"
        elif panel.selected == page.resumed:
            detail = f"Resumed · {node.word}"
        elif panel.selected in page.shared:
            detail = f"Shared · {node.word}"
        else:
            detail = f"{'Start' if route.point == (0, 0) else 'Inventory'} · {node.word}"
        mode = "Both directions" if route.incoming else "Outgoing only"
        status = f"{mode} · {len(route.shown):,} senses on map"
        if page.resumed is not None:
            status = f"Resumed from {page.nodes[page.resumed].word} · {mode}"
        elif page.notice:
            status = page.notice
        lines = [
            [(GROUP, "LATTICE  /  Navigation dashboard", None),
             (MUTED, f"   {len(route.pages)} pages · {len(route.trail)} steps", None)],
            [(LABEL, f"G Shared {settings.overlap}   ", "g"),
             (LABEL, f"B Batch {settings.batch}   ", "b"),
             (LABEL, f"X {METHODS[source.method]}   ", "x"), (LABEL, "R Reset", "r")],
            [(TEXT, clip(f"Open · {tree.pos.word}  {tree.pos.sense}  {tree.definition}", width), None)],
            [(MUTED, "↑↓←→ Page   Tab Select   Enter Open   Esc Back   Q Quit", None)],
        ]
        lines.extend(panel.render(tree, preview, width, rows - 7))
        lines.extend([
            [(GROUP, clip(f"{node.sense}  {detail}", width), None)],
            [(TEXT, clip(" ".join(tree.records[node.sense]["definition"]), width), None)],
            [(MUTED, clip(status, width), None)],
        ])
        result = []
        for i, line in enumerate(lines):
            if i:
                result.append(("", "\n"))
            if left:
                result.append(("", " " * left))
            for style, text, action in line:
                result.append((style, text, click(action)) if action else (style, text))
        return result

    for key in (*DIRECTIONS, "tab", "s-tab", "enter", "escape", "g", "b", "x", "r", "q"):
        keys.add(key)(lambda event, key=key: choose(key))
        if len(key) == 1:
            keys.add(key.upper())(lambda event, key=key: choose(key))
    keys.add("c-c")(lambda event: event.app.exit())
    control = FormattedTextControl(content, focusable=True, show_cursor=False)
    app = Application(layout=Layout(Window(control, wrap_lines=False)), key_bindings=keys,
                      full_screen=True, mouse_support=True)
    app.run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", default="forest")
    parser.add_argument("--method", choices=INPUT_METHODS, default="headword")
    parser.add_argument("--overlap", type=int, choices=range(1, 4), default=2)
    parser.add_argument("--batch", type=int, choices=range(1, 9), default=1)
    args = parser.parse_args()
    reader = DashboardSource()
    reader.method = args.method
    try:
        dashboard(WordTree(args.word), reader, MapSettings(args.overlap, args.batch))
    except (OSError, ValueError) as error:
        parser.error(str(error))
