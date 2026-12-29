"""English vocabulary in personal writing, shared by the menu and CLI."""

import sys
from uuid import uuid4

from . import english, profile, reports, terminal
from .writing_scan import TOKENIZERS, folder, observed_usage, scan


def _progress(message):
    print(message, file=sys.stderr, flush=True)


def _select(app, root, activity, profile_id, override):
    policy = activity.spec["input"]
    scope = policy["profile_key"], activity.course["id"], activity.module["id"]
    if override is not None:
        return folder(override, root)
    current = profile.data_directory(root, *scope)
    if app is None:
        if current is None:
            raise ValueError("No writing folder configured. Supply --root PATH.")
        return folder(current, root)
    title = activity.spec["title"]
    while True:
        if current is None:
            current = terminal.field(title, "Folder containing your own English writing", app.plain)
            current = current.strip().strip('"')
        try:
            current = folder(current, root)
        except ValueError as error:
            app.notice(title, str(error))
            current = None
            continue
        scope_text = "including subfolders" if policy["recursive"] else "this folder only"
        prompt = (f"{current}\n{', '.join(policy['extensions'])} files, {scope_text}.\n"
                  "Choose your own English writing. Lattice remembers this folder and saves "
                  "word counts locally. The list may include private names and topics.\n"
                  "Ctrl+C cancels during scanning.")
        choice = app.menu(title, prompt, {"start": "Analyze my writing", "change": "Change folder",
                                          "back": "Back"})
        if choice == "back":
            raise terminal.Back
        if choice == "start":
            return profile.save_data_directory(root, *scope, current, profile_id=profile_id)
        current = None


def _analyze(root, activity, override, app=None):
    with profile.lock(root):
        profile.recover(root)
        profile_id = profile.manifest(root)["profile_id"]
    selected = _select(app, root, activity, profile_id, override)
    spec = activity.spec
    started = profile.now()
    tokenizer = TOKENIZERS[spec["execution"]["tokenizer"]]
    _progress(f"Reading {', '.join(spec['input']['extensions'])} locally. "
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
    forms = record["forms"]
    size = 8
    index = 0
    query = ""
    while True:
        page = forms[index:index + size]
        table = reports.writing_table(page)
        shown = f"{index + 1}–{index + len(page)} of {len(forms):,}" if page else "No matches"
        if query:
            shown += f"  ·  {query}"
        choices = {}
        if index + size < len(forms):
            choices["next"] = "Next"
        if index:
            choices["previous"] = "Previous"
        choices["search"] = "Find a word"
        if query:
            choices["all"] = "Show all words"
        choices.update(summary="About this sample", back="Back")
        prompt = f"{reports.analysis_label(record)}\n{shown}\n{table}"
        if index == 0 and not query:
            prompt += "\n" + record["grading"]["interpretation"]
        action = app.menu(title, prompt, choices)
        if action == "back":
            return
        if action == "summary":
            app.notice(title, reports.summary(record))
        elif action in ("all", "search"):
            if action == "search":
                try:
                    text = terminal.field(title, "Enter a word or part of a word", app.plain)
                except terminal.Back:
                    continue
                query = english.normalize_writing(text.strip())
            else:
                query = ""
            forms = [row for row in record["forms"] if query in row["form"]]
            index = 0
        else:
            index += size if action == "next" else -size
