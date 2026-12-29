"""English vocabulary in personal writing, shared by the menu and CLI."""

import sys
from uuid import uuid4

from . import english, profile, reports, terminal
from .writing_scan import TOKENIZERS, folder, folders, observed_usage, scan


def latest_writing(root):
    """Load only the last completed English writing snapshot in this profile."""
    from .course_catalog import installed

    activity = installed()["english"].modules["vocabulary"].activities["writing"]
    scope = activity.course["profile_subject"], activity.module["id"]
    with profile.lock(root):
        profile.recover(root)
        data = profile.manifest(root)
        for entry in reversed(data["runs"]):
            if (entry.get("kind") == "analysis" and entry.get("mode") == activity.spec["id"]
                    and entry.get("respondent") == "human" and profile.scope(entry) == scope):
                return profile.load_result(root, data, entry["id"])


class WritingWords:
    """A reversible view of the saved table, shared by reports and Explore."""

    search_prompt = "Enter a word or part of a word"

    def __init__(self, record):
        self.all_forms = record["forms"]
        self.filtered = [row for row in self.all_forms if row["form"] not in english.WRITING_COMMON]
        self.hide_common = bool(self.filtered)
        self.find("")

    def find(self, text):
        self.query = english.normalize_writing(text.strip())
        if self.query:
            self.forms = [row for row in self.all_forms if self.query in row["form"]]
            self.forms.sort(key=lambda row: row["form"] != self.query)
        else:
            self.forms = self.filtered if self.hide_common else self.all_forms

    @property
    def action(self):
        if self.query:
            return "Clear search"
        return "Show all" if self.hide_common else "Hide common"

    def toggle(self):
        if not self.query:
            self.hide_common = not self.hide_common
        self.find("")

    @property
    def label(self):
        if self.query:
            return f"Matches for “{self.query}”"
        return "Common words hidden" if self.hide_common else "All words"


def _progress(message):
    print(message, file=sys.stderr, flush=True)


def _select(app, root, activity, profile_id, override):
    policy = activity.spec["input"]
    scope = policy["profile_key"], activity.course["id"], activity.module["id"]
    if override is not None:
        return folders(override, root)
    current = profile.data_directory(root, *scope, multiple=True)
    if app is None:
        return folders(current, root)
    title = activity.spec["title"]
    scope_text = "including subfolders" if policy["recursive"] else "selected folders only"
    saved = current.copy()
    while True:
        listing = "\n".join(f"{i}. {path}" for i, path in enumerate(current, 1))
        prompt = (f"{listing or 'No folders selected.'}\n{', '.join(policy['extensions'])} files, {scope_text}.\n"
                  "Analyze saves this folder list and combines the counts. Each path counts once.\n"
                  "The word list may include private names and topics. Ctrl+C cancels scanning.")
        choices = {"start": "Analyze my writing"} if current else {}
        choices["add"] = "Add folder"
        if current:
            choices["remove"] = "Remove folder"
        if current != saved:
            choices["save"] = "Save folders and go back"
        choices["back"] = "Discard changes" if current != saved else "Back"
        choice = app.menu(title, prompt, choices)
        if choice == "back":
            raise terminal.Back
        if choice == "remove":
            options = {f"folder-{i}": str(path) for i, path in enumerate(current)}
            try:
                key = app.menu(title, "Remove from this list only. Files stay on disk.", dict(options, back="Back"))
            except terminal.Back:
                continue
            if key != "back":
                current.pop(int(key.removeprefix("folder-")))
            continue
        try:
            if choice == "add":
                try:
                    text = terminal.field(title, "Folder containing your own English writing", app.plain)
                except terminal.Back:
                    continue
                path = folder(text.strip().strip('"'), root)
                if path in current:
                    app.notice(title, "This folder is already listed.")
                else:
                    current.append(path)
                continue
            selected = folders(current, root) if current else []
        except ValueError as error:
            app.notice(title, str(error))
            continue
        profile.save_data_directory(root, *scope, selected, profile_id=profile_id)
        if choice == "save":
            raise terminal.Back
        return selected


def _analyze(root, activity, override, app=None):
    with profile.lock(root):
        profile.recover(root)
        profile_id = profile.manifest(root)["profile_id"]
    selected = _select(app, root, activity, profile_id, override)
    spec = activity.spec
    started = profile.now()
    tokenizer = TOKENIZERS[spec["execution"]["tokenizer"]]
    _progress(f"Reading {', '.join(spec['input']['extensions'])} locally from {len(selected)} root folder(s). "
              "The saved word list can include private names and topics. Ctrl+C cancels.")
    result = observed_usage(*scan(selected, root, spec["input"], tokenizer, _progress))
    record = dict(schema=1, id=uuid4().hex, started=started, completed=profile.now(),
                  kind="analysis", mode=spec["id"], respondent="human", authorship="self-declared",
                  language=activity.course["language"], subject=activity.course["profile_subject"],
                  scan_policy=spec["input"], title=spec["title"], **activity.metadata(), **result)
    with profile.lock(root):
        profile.recover(root)
        if profile.manifest(root)["profile_id"] != profile_id:
            raise ValueError("Profile changed during the scan. No result saved.")
        profile.commit(root, record)
    return record


def open_writing(app, activity, *, args=None):
    if app is None:
        record = _analyze(profile.select(args.profile), activity, args.root)
        reports.print_report(record, details=True)
        return
    try:
        record = _analyze(app.ensure_profile(), activity, getattr(app.args, "root", None), app)
    except KeyboardInterrupt:
        app.notice(activity.spec["title"], "Scan canceled.")
        return
    review_writing(app, record)


def review_writing(app, record):
    title = record["title"]
    view = WritingWords(record)
    size = 8
    index = 0
    while True:
        forms = view.forms
        page = forms[index:index + size]
        table = reports.writing_table(page)
        shown = f"{index + 1:,}–{index + len(page):,} of {len(forms):,}" if page else "No matches"
        choices = {}
        if index + size < len(forms):
            choices["next"] = "Next"
        if index:
            choices["previous"] = "Previous"
        choices["search"] = "Find a word"
        choices["filter"] = view.action
        choices.update(summary="About this sample", back="Back")
        prompt = f"{reports.analysis_label(record)}\n{view.label} · {shown}\n{table}"
        if index == 0 and not view.query:
            prompt += "\n" + record["grading"]["interpretation"]
        action = app.menu(title, prompt, choices)
        if action == "back":
            return
        if action == "summary":
            app.notice(title, reports.summary(record))
        elif action in ("filter", "search"):
            if action == "search":
                try:
                    text = terminal.field(title, view.search_prompt, app.plain)
                except terminal.Back:
                    continue
                view.find(text)
            else:
                view.toggle()
            index = 0
        else:
            index += size if action == "next" else -size
