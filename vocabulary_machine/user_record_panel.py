"""Opened spellings in the active profile's Explore history."""

from datetime import datetime

from .explore_progress import duration
from .record_panel import RecordPanel


def _date(stamp):
    return datetime.fromisoformat(stamp).astimezone().date().isoformat()


class UserRecordPanel(RecordPanel):
    panel_name = "User Record"
    title = "Recently opened"
    empty = "No words opened yet."

    def __init__(self, progress, previous=None):
        super().__init__(progress, previous)
        self.total = progress.word_count()

    def word_at(self, index):
        rows = self.progress.word_records(index, 1)
        return rows[0]["spelling"] if rows else None

    def page(self, tree, width):
        show_first = width >= 70
        columns = [("Opens", 7), ("Time", 13), ("Checks", 8)]
        if show_first:
            columns.append(("First seen", 12))
        columns.append(("Last seen", 12))
        rows = []
        for record in self.progress.word_records(self.offset, self.size):
            values = [record["open_count"], duration(record["seconds_viewed"]), record["word_checks"]]
            if show_first:
                values.append(_date(record["first_opened"]))
            values.append(_date(record["last_opened"]))
            rows.append((record["spelling"], values))
        return columns, rows
