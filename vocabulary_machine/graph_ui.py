"""Shared graph styles and cell layout helpers."""

from prompt_toolkit.utils import get_cwidth

from .session import RATINGS


LABEL = "bold #b3c4e3"
MUTED = "#a3abc0"
LINE = "#64869e"
PANEL = "#496579"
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
HEADER_ROWS = 9
NAVIGATION_ROWS = 2
CONTROL_ROWS = 4
COMPARISON_ROWS = 8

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


def panel(rows, width, height, padding=1, *, top=(), bottom=()):
    """Frame a fixed viewport, preserving the mouse actions on its contents."""
    # The shortest terminals have room for just the branch and its choices.
    borders = height >= 4
    inside = height - 2 if borders else height

    def border(left, right, caption):
        span = width + padding * 2
        if not caption:
            return [(PANEL, left + "─" * span + right, None)]
        used = sum(get_cwidth(text) for _, text, _ in caption)
        return [(PANEL, left + "──", None), *caption,
                (PANEL, "─" * (span - used - 2) + right, None)]

    result = [border("╭", "╮", top)] if borders else []
    for index in range(inside):
        row = rows[index] if index < len(rows) else []
        used = sum(get_cwidth(text) for _, text, _ in row)
        result.append([(PANEL, "│" + " " * padding, None), *row,
                       (PANEL, " " * (width - used + padding) + "│", None)])
    if borders:
        result.append(border("╰", "╯", bottom))
    return result


def wrap_entries(entries, width):
    lines = []
    for label, value in entries:
        line = f"{label}  " if label else ""
        for part in value.split():
            if get_cwidth(line + part) > width:
                lines.append(line.rstrip())
                line = ""
            for char in part:
                if get_cwidth(line + char) > width:
                    lines.append(line)
                    line = ""
                line += char
            line += " "
        lines.append(line.rstrip())
    return lines
