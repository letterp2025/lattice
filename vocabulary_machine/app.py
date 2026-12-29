"""Subject navigation and shared profile utilities for the interactive app."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from . import course_catalog, profile, terminal


@dataclass(frozen=True)
class Module:
    name: str
    open: Callable
    describe: Callable
    review: Callable
    definition: course_catalog.Submodule


@dataclass(frozen=True)
class Subject:
    name: str
    modules: dict


def catalog(args):
    from . import vocabulary

    owners = {"vocabulary": (vocabulary.open_module, vocabulary.describe, vocabulary.review)}
    courses = course_catalog.installed()
    if args.pack:
        language = profile.read(args.pack)["language"]
        course = courses["english"]
        spec = course.modules["vocabulary"].spec
        module = Module(spec["title"], *owners["vocabulary"], course_catalog.Submodule(spec, {}))
        name = course.spec["title"] if language == course.spec["language"] else language
        return {language: Subject(name, {"vocabulary": module})}
    subjects = {}
    for course in courses.values():
        available = {}
        for key, module in course.modules.items():
            if key not in owners:
                raise ValueError(f"Unsupported submodule: {key}")
            available[key] = Module(module.spec["title"], *owners[key], module)
        subjects[course.spec["profile_subject"]] = Subject(course.spec["title"], available)
    return subjects


class App:
    def __init__(self, args, plain):
        self.args = args
        self.plain = plain
        self.subjects = catalog(args)
        self.root = None
        self.prompt = partial(terminal.profile_prompt, use_plain=plain)

    def menu(self, title, prompt, options, *, summary=None):
        action = terminal.menu(title, prompt, options, self.plain, summary=summary)
        if action == "home":
            raise terminal.Home
        return action

    def notice(self, title, message):
        self.menu(title, message, {"back": "Back"})

    def ensure_profile(self):
        if self.root is None:
            self.root = profile.select(self.args.profile, self.prompt)
        return self.root

    def profiles(self):
        root = self.ensure_profile()
        options = {"back": "Back"}
        if not self.args.profile:
            options["switch"] = "Open or create another profile"
        if self.menu("Profile", f"Active profile\n{root / 'profile.json'}", options) == "switch":
            self.root = profile.select(None, self.prompt, switch=True)

    def history(self, scope=None):
        root = self.ensure_profile()
        page = 0
        while True:
            with profile.lock(root):
                profile.recover(root)
                data = profile.manifest(root)
            rows = [r for r in reversed(data["runs"]) if not scope or profile.scope(r) == scope]
            page = min(page, max(0, (len(rows) - 1) // 5))
            entries = {}
            for row in rows[page * 5:page * 5 + 5]:
                subject_id, module_id = profile.scope(row)
                subject = self.subjects.get(subject_id)
                module = subject.modules.get(module_id) if subject else None
                name = subject.name if subject else subject_id
                label = module.name if module else module_id
                if module:
                    # Older manifests may only have source evidence in the full record.
                    try:
                        indexed = "question_source" in row or row["kind"] == "analysis"
                        record = row if indexed else profile.load_result(root, data, row["id"])
                        label += " / " + module.describe(record)
                    except (OSError, ValueError, KeyError):
                        label += " / Record unavailable"
                timestamp = row["completed"][:16].replace("T", " ")
                entries[row["id"]] = f"{timestamp} UTC  {name} / {label}  ({row['respondent']})"
            if (page + 1) * 5 < len(rows):
                entries["older"] = "Older results"
            if page:
                entries["newer"] = "Newer results"
            entries.update(back="Back", home="Home")
            heading = f"Saved sessions   /   Page {page + 1}" if rows else "No completed sessions yet."
            selected = self.menu("Session history", heading, entries)
            if selected == "back":
                return None
            if selected in ("older", "newer"):
                page += 1 if selected == "older" else -1
                continue
            try:
                record = profile.load_result(root, data, selected)
                subject_id, module_id = profile.scope(record)
                subject = self.subjects.get(subject_id)
                if not subject or module_id not in subject.modules:
                    self.notice("Session history", "Open the original subject pack to view this result.")
                    continue
                if subject.modules[module_id].review(self, record, history=True):
                    return record
            except (ValueError, OSError, KeyError) as error:
                self.notice("Session history", str(error))

    def subject(self, key):
        subject = self.subjects[key]
        while True:
            options = {k: v.name for k, v in subject.modules.items()}
            options["back"] = "Back to Home"
            choice = self.menu(subject.name, "What would you like to work on?", options)
            if choice == "back":
                return
            try:
                self.ensure_profile()
                subject.modules[choice].open(self, key)
            except terminal.Back:
                continue
            except (ValueError, OSError, KeyError) as error:
                self.notice(subject.name, str(error))

    def run(self):
        shortcut = getattr(self.args, "shortcut", None)
        if shortcut:
            try:
                return shortcut.launch(self)
            except (terminal.Back, terminal.Home):
                return
        while True:
            try:
                options = {k: v.name for k, v in self.subjects.items()}
                options.update(history="Session history", profile="Profile", exit="Exit")
                choice = self.menu("Home", "What would you like to learn?", options)
                if choice == "exit":
                    return
                if choice == "profile":
                    self.profiles()
                elif choice == "history":
                    record = self.history()
                    if record:
                        key, module = profile.scope(record)
                        self.subjects[key].modules[module].open(self, key, record)
                else:
                    self.subject(choice)
            except (terminal.Back, terminal.Home):
                continue
            except (ValueError, OSError, KeyError) as error:
                self.notice("Home", str(error))
