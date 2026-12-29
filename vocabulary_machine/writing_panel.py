"""Explore the active profile's latest writing snapshot without scanning files."""

from . import reports, writing
from .graph_ui import LABEL
from .record_panel import RecordPanel


class WritingPanel(RecordPanel):
    panel_name = "My Writing"

    def __init__(self, progress, previous=None):
        super().__init__(progress, previous)
        self.sample = "Writing"
        self.empty = "Run English → Vocabulary → Vocabulary in my writing."
        try:
            record = writing.latest_writing(progress.root)
            if record:
                self.view = writing.WritingWords(record)
                self.summary = reports.analysis_label(record)
                prefix = "Partial · " if record["summary"]["skipped_by_reason"] else ""
                self.sample = prefix + record["completed"][:10]
                self.empty = "No matches. Press F to reset the list."
        except (OSError, ValueError, KeyError, TypeError):
            self.view = None
            self.empty = "Cannot read the saved scan. Check Session history."

    @property
    def title(self):
        return f"{self.sample} · {self.view.label}" if self.view else self.sample

    @property
    def total(self):
        return len(self.view.forms) if self.view else 0

    def shortcuts(self):
        if not self.view:
            return super().shortcuts()
        return [(LABEL, f"F {self.view.action}  ", "f"), (LABEL, "/ Find  ", "/"),
                (LABEL, "Esc Word  ", "escape"), (LABEL, "Q Close", "q")]

    def word_at(self, index):
        return self.view.forms[index]["form"]

    def page(self, tree, width):
        columns = (*reports.WRITING_COLUMNS, ("Graph", 12))
        rows = []
        for row in self.view.forms[self.offset:self.offset + self.size]:
            word = row["form"]
            entry = "Open" if tree.senses.get(word) else "No entry"
            rows.append((word, (*reports.writing_counts(row), entry)))
        return columns, rows
