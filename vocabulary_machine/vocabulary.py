"""The Vocabulary submodule. Only the displayed plan can start a round."""

import secrets
from dataclasses import asdict, dataclass, replace
from datetime import date
from zipfile import BadZipFile

from . import packs, profile, reports, session, terminal


@dataclass(frozen=True)
class Settings:
    source: str = "predefined"
    answer: str = "explain"
    schedule: bool = True
    daily: int = 3
    count: int = 10
    generated_count: int = 5
    seed: int | None = None
    band: str | None = None
    response_language: str | None = None

    @property
    def mode(self):
        return "explain" if self.source == "dictionary" else self.answer

    @property
    def scheduled(self):
        return self.source == "dictionary" or (
            self.source == "predefined" and self.mode == "explain" and self.schedule)

    @property
    def size_key(self):
        if self.source == "generated":
            return "generated_count"
        return "daily" if self.scheduled else "count"

    @property
    def size(self):
        return getattr(self, self.size_key)

    def for_series(self, record):
        source = record.get("question_source", "predefined")
        if source not in reports.SOURCES:
            source = "predefined"
        return replace(self, source=source, answer=record["mode"], schedule=False,
                       band=record.get("band_filter"), response_language=record["response_language"])


def preferences(data, language, args):
    stored = data["settings"]
    defaults = Settings(daily=stored["daily_new"], count=stored["test_count"])
    settings = replace(defaults, **stored.get("vocabulary", {}).get(language, {}))
    if args.pack and settings.source != "predefined":
        settings = replace(settings, source="predefined")
    if args.command == "learn" and any((args.dictionary, args.count, args.band, args.response_language)):
        # The legacy shortcut supplies daily overrides for this visit.
        settings = replace(settings, source="dictionary" if args.dictionary else "predefined",
                           answer="explain", schedule=True, daily=args.count or settings.daily,
                           band=args.band, response_language=args.response_language)
    return settings


def save_preferences(root, profile_id, language, settings):
    with profile.lock(root):
        profile.recover(root)
        data = profile.manifest(root)
        if data["profile_id"] != profile_id:
            raise ValueError("The profile changed. Reopen Vocabulary.")
        data["settings"].setdefault("vocabulary", {})[language] = asdict(settings)
        profile.write(root / "profile.json", data)


def describe(record):
    if record["kind"] == "analysis":
        return reports.analysis_label(record)
    return f"{reports.source_label(record)} / {record['mode'].title()} / {record['summary']['total']}"


def review(app, record, *, history=False):
    if record["kind"] == "analysis":
        from .writing import review_writing
        review_writing(app, record)
        return False
    remaining = None
    if record["kind"] == "test" and record["respondent"] == "human":
        try:
            if record.get("question_source") == "oewn_predefined":
                pack, _ = packs.load_oewn_predefined()
            else:
                pack, _ = packs.load(app.args.pack)
            with profile.lock(app.root):
                profile.recover(app.root)
                seen = profile.series_items(app.root, profile.manifest(app.root), record)
            remaining = len(session.remaining(pack, record, seen))
            if record.get("question_source") == "oewn_predefined" and record["mode"] == "choose":
                remaining = sum("choose" in item.get("answer_formats", [])
                                and isinstance(item.get("distractors"), list)
                                and len(item["distractors"]) == 2
                                for item in session.remaining(pack, record, seen))
        except (OSError, ValueError, KeyError):
            # Missing or changed packs must not prevent review of saved answers.
            pass
    return terminal.result_actions(record, app.plain, remaining, history=history)


def about_sources(app, built_in):
    explanation = ("Saved question bank\n"
                   "The selected language pack contains finished question items and answer choices. "
                   "The app samples those saved items.")
    if built_in:
        explanation += ("\n\nMatched meaning builder\n"
                        "The app takes a prepared group of related meanings, puts them into a shared "
                        "sentence pattern, then selects one target per topic. The word groups and "
                        "sentence patterns were authored ahead of time. The app assembles each round "
                        "offline.\n\nDictionary example cards\n"
                        "The app pairs an Open English Wordnet definition with one of its examples. "
                        "These cards add words to scheduled learning. They do not create reviewed "
                        "multiple-choice distractors.\n\nMETHOD-JUST-CREATE-IT-ONE-BY-ONE\n"
                        "A static bank with one Explain item for every OEWN 2026 word/POS record. "
                        "The existing 40 pilot items and one reviewed item have multiple-choice options. "
                        "No AI runs during a session.")
    app.notice("Question methods", explanation + "\n\nNo AI service runs during a session.")


def edit(app, settings, pack, previous):
    title = "Vocabulary  /  Settings"
    built_in = not app.args.pack
    while True:
        generated = settings.source == "generated"
        size_label = "New words per day" if settings.scheduled else "Questions this round"
        options = {"source": f"Question method   {reports.SOURCES[settings.source]}"}
        notes = []
        if settings.source in ("predefined", "generated", "oewn_predefined"):
            options["answer"] = f"Answer   {reports.FORMATS[settings.mode]}"
            if settings.source == "predefined":
                notes.append(f"{len(pack['items'])} saved items. The app samples this fixed question bank.")
            elif settings.source == "generated":
                notes.append("The app assembles questions from prepared meaning groups and sentence patterns.")
                notes.append("One word per topic, up to 20. It can repeat words in a later round.")
                notes.append("This method does not update review dates.")
            else:
                notes.append("136,018 static Explain items: one for each OEWN 2026 word/POS record.")
                notes.append("Multiple choice currently has 41 prepared items; Explain covers all words.")
        else:
            notes.append("Add Open English Wordnet definition and example cards to daily learning.")
            notes.append("Explain with scheduled reviews. The cards do not use multiple-choice distractors.")
        if settings.mode == "explain":
            if settings.source == "predefined":
                options["schedule"] = "Scheduled reviews   " + ("On" if settings.schedule else "Off")
            options["language"] = "Explanation language   " + (settings.response_language or pack["language"])
        elif settings.source == "predefined":
            notes.append("Choose leaves review dates unchanged. Use Explain to schedule reviews.")
        elif settings.source == "oewn_predefined":
            notes.append("Multiple choice uses only the entries with prepared answer choices.")
        options["size"] = f"{size_label}   {settings.size}"
        if generated:
            seed = "Random" if settings.seed is None else settings.seed
            options["seed"] = f"Question selection seed   {seed}"
        else:
            options["band"] = "Frequency   " + (f"Band {settings.band}" if settings.band else "All bands")
        if previous:
            notes.append("Saving settings starts a new selection. The series stays in Session history.")
        options.update(save="Save settings", back="Back without saving", home="Home")
        action = app.menu(title, "\n".join(notes), options)
        try:
            if action == "back":
                return None
            if action == "save":
                return settings
            if action == "source":
                options = {"predefined": "Saved question bank  /  Finished items sampled by Lattice",
                           "generated": "Matched meaning builder  /  Prepared groups and sentence patterns"}
                if built_in:
                    options.update(dictionary="Dictionary example cards  /  OEWN definitions and examples")
                    options.update(oewn_predefined=(
                        "METHOD-JUST-CREATE-IT-ONE-BY-ONE  /  OEWN data for all words"))
                options.update(info="Explain these methods", back="Back")
                selected = app.menu(title, "Choose a method for today's vocabulary session.", options)
                if selected == "info":
                    about_sources(app, built_in)
                elif selected != "back":
                    settings = replace(settings, source=selected)
            if action == "answer":
                selected = app.menu(title, "How would you like to answer?", {**reports.FORMATS, "back": "Back"})
                if selected != "back":
                    settings = replace(settings, answer=selected)
            if action == "schedule":
                settings = replace(settings, schedule=not settings.schedule)
            if action == "size":
                value = terminal.field(title, size_label, app.plain)
                if not value.isdecimal() or int(value) < 1 or (generated and int(value) > 20):
                    raise ValueError("Choose 1 to 20 questions." if generated else "Enter a positive whole number.")
                settings = replace(settings, **{settings.size_key: int(value)})
            if action == "seed":
                value = terminal.field(title, "Use a whole number to repeat a set. Leave blank for random.",
                                       app.plain, "random")
                settings = replace(settings, seed=None if value.lower() == "random" else int(value))
            if action == "language":
                value = terminal.field(title, "Language tag for your explanations, such as en or es.\n"
                                       "This records your choice without translating the words.", app.plain)
                settings = replace(settings, response_language=packs.language_id(value))
            if action == "band":
                bands = dict(zip(packs.BANDS, ("1 to 1,000", "1,001 to 2,000", "2,001 to 3,000",
                                               "3,001 to 5,000", "5,001 and above", "No rank")))
                choices = {"all": "All bands"}
                choices.update({b: f"Band {b}   {ranks}" for b, ranks in bands.items()})
                choices["back"] = "Back"
                selected = app.menu(title, "Band 1 is most common. Due reviews span all bands.", choices)
                if selected != "back":
                    settings = replace(settings, band=None if selected == "all" else selected)
        except terminal.Back:
            continue
        except ValueError as error:
            app.notice(title, str(error))


def plan_round(session_pack, items, settings, previous, fresh):
    """Create one non-scheduled round after the source has filtered eligible items."""
    if previous:
        available = len(fresh)
        run = session.follow_up(session_pack, previous, fresh, settings.count) if fresh else None
        note = f"Fresh questions from the series saved {previous['completed'][:10]}."
    else:
        selection = [item for item in items if not settings.band or item["band"] == settings.band]
        available = len(selection)
        questions = packs.sample(selection, settings.count, None)
        run = (session.create(session_pack, questions, settings.mode, "human",
                              settings.response_language if settings.mode == "explain" else None)
               if questions else None)
        note = None
    amount = f"{min(available, settings.count)} questions  /  {available} available"
    return run, amount, note, available


def prepare(pack, settings, state, extra, previous, fresh, prepared):
    """Build the preview and its exact questions from the same profile snapshot."""
    today = date.today().isoformat()
    language = pack["language"]
    items = list(pack["items"])
    session_pack = pack
    due = sum(v["due"] <= today for v in state.values())
    run = None
    introduced = 0
    notes = []
    if settings.source == "generated":
        from . import contrasts
        seed = settings.seed if settings.seed is not None else secrets.randbelow(2**32)
        generated, questions = contrasts.practice(seed, settings.size, prepared=prepared)
        run = session.create(generated, questions, settings.mode, "human",
                             settings.response_language if settings.mode == "explain" else None)
        run.update(kind="practice", practice_seed=seed)
        amount = f"{len(questions)} questions  /  One per topic"
        if settings.seed is not None:
            notes.append(f"Fixed selection seed {seed}")
    elif settings.source == "oewn_predefined":
        if not isinstance(prepared, tuple) or len(prepared) != 2:
            raise ValueError("The saved OEWN question bank is not loaded.")
        session_pack, _ = prepared
        items = list(session_pack["items"])
        if settings.mode == "choose":
            items = [item for item in items if "choose" in item.get("answer_formats", [])
                     and isinstance(item.get("distractors"), list)
                     and len(item["distractors"]) == 2]
            notes.append(f"Multiple-choice-ready words: {len(items):,}.")
        else:
            notes.append("The saved OEWN Explain bank covers all OEWN word/POS records.")
        run, amount, note, available = plan_round(session_pack, items, settings, previous, fresh)
        if note:
            notes.append(note)
        if not available and settings.mode == "choose":
            notes.append("This band has no prepared multiple-choice items yet. Choose Explain to reach its words.")
    elif settings.scheduled:
        if settings.source == "dictionary":
            items.extend(extra)
        ids = {item["id"] for item in items}
        if not pack.get("custom"):
            items.extend(v["card"] for key, v in state.items() if key not in ids and "card" in v)
            ids.update(i["id"] for i in items)
        questions = session.daily(items, state, settings.daily, settings.band, today)
        reviews = sum(q["id"] in state for q in questions)
        amount = f"{reviews} due for review  /  {len(questions) - reviews} new"
        available = sum(i["id"] not in state and (not settings.band or i["band"] == settings.band)
                        for i in items)
        introduced = sum(v["introduced"] == today for key, v in state.items() if key in ids)
        notes.append(f"Daily goal   {introduced}/{settings.daily} introduced  /  {available} unseen")
        if not questions and introduced >= settings.daily:
            notes.append("Daily goal reached. Raise the target in Settings for more words." if available
                         else "Daily goal reached. Change the selection in Settings for more words.")
        if due > reviews:
            notes.append(f"{due - reviews} other reviews need their original pack.")
        if any(q.get("dictionary_card") and q["id"] in state for q in questions):
            notes.append("Includes dictionary reviews.")
        if questions:
            run = session.create(pack, questions, "explain", "human", settings.response_language, state)
        else:
            upcoming = [v["due"] for v in state.values() if v["due"] > today]
            if upcoming:
                notes.append(f"Next review   {min(upcoming)}")
    else:
        run, amount, note, _ = plan_round(session_pack, items, settings, previous, fresh)
        if note:
            notes.append(note)
    if run:
        run["question_source"] = settings.source
        if settings.source != "generated" and settings.band:
            run["band_filter"] = settings.band
    source = reports.SOURCES[settings.source]
    answer = reports.FORMATS[settings.mode]
    if settings.mode == "explain":
        answer += f" ({settings.response_language or language})"
    feedback = "Score and answers at the end"
    if settings.mode == "explain":
        feedback = "Compare and rate " + ("after each word" if settings.scheduled else "at the end")
    scheduling = "On  /  Your ratings set the dates" if settings.scheduled else "Off"
    if due and not settings.scheduled:
        scheduling += f"  /  {due} still due today"
    lines = [f"Today      {amount}", f"Source     {source}", f"Answer     {answer}",
             f"Feedback   {feedback}", f"Reviews    {scheduling}"]
    if settings.source != "generated" and settings.band:
        label = "New words" if settings.scheduled else "Selection"
        lines.append(f"{label}   Band {settings.band}")
    if not run and (not settings.scheduled or introduced < settings.daily):
        notes.append("No words left in this selection. Change the band or source in Settings.")
    return run, "\n".join(lines + notes)


def plan_summary(run, settings, previous, state, day):
    if not run:
        if settings.scheduled:
            today = day.isoformat()
            introduced = sum(item["introduced"] == today for item in state.values())
            if introduced >= settings.daily:
                upcoming = min((item["due"] for item in state.values() if item["due"] > today), default=None)
                return "Daily goal reached" + (f"  \u00b7  Next review {upcoming}" if upcoming else "")
        return "No questions available. Try another selection in Settings."

    count = len(run["questions"])
    if settings.scheduled:
        reviews = sum(q["previous"] is not None for q in run["questions"])
        parts = []
        if reviews:
            parts.append(f"{reviews} due")
        if count > reviews:
            parts.append(f"{count - reviews} new")
        amount = ", ".join(parts)
    else:
        amount = f"{count} question" + ("s" if count != 1 else "")
    parts = [amount, reports.SOURCES[settings.source]]
    if previous:
        parts.append(reports.FORMATS[settings.mode])
    if run.get("band_filter"):
        parts.append(f"Band {run['band_filter']}")
    return "  \u00b7  ".join(parts)


def save_round(root, data, record):
    with profile.lock(root):
        profile.recover(root)
        current = profile.manifest(root)
        if current["profile_id"] != data["profile_id"]:
            raise ValueError("The profile changed during this round. Reopen Vocabulary.")
        if record["kind"] == "learn":
            def learning_ids(manifest):
                return [r["id"] for r in manifest["runs"] if r["kind"] == "learn"
                        and profile.scope(r) == profile.scope(record)]

            if learning_ids(current) != learning_ids(data):
                raise ValueError("Another window updated your reviews. Reopen today's plan.")
        if record.get("parent_id"):
            if not any(r["id"] == record["parent_id"] for r in current["runs"]):
                raise ValueError("This series changed in another window. Open Session history to select it again.")
            seen = profile.series_items(root, current, record)
            if seen.intersection(q["item_id"] for q in record["questions"]):
                raise ValueError("Another window completed these questions. Reopen the series in Session history.")
        profile.commit(root, record)


def lookup(app, ranks):
    word = terminal.field("Vocabulary  /  Look up a word", "Enter an English headword.", app.plain)
    print("Reading Open English Wordnet...", flush=True)
    senses = list(packs.lookup(word))
    if not senses:
        app.notice("Look up a word", "No exact dictionary entry. Try the base form.")
        return
    index = 0
    while True:
        member, sense, entry = senses[index]
        rank = ranks.get(word.lower())
        lines = [f"{member} ({packs.POS[sense[-1]]})   Rank {rank or '-'}   Band {packs.band(rank)}",
                 *entry["definition"]]
        for example in entry.get("example", []):
            lines.append(example if isinstance(example, str) else example["text"])
        lines.append("Open English Wordnet 2026 and Princeton WordNet | CC BY 4.0 | https://en-word.net/")
        options = {}
        if index + 1 < len(senses):
            options["next"] = "Next meaning"
        if index:
            options["previous"] = "Previous meaning"
        options.update(back="Back", home="Home")
        action = app.menu(f"Meaning {index + 1} / {len(senses)}", "\n\n".join(lines), options)
        if action == "back":
            return
        index += 1 if action == "next" else -1


def open_graph(app, activity):
    """Open English vocabulary exploration from the menu or the CLI shortcut."""
    from .canvas_panel import CanvasPanel
    from .explore import explore
    from .relationship_neighbors import RelationshipNeighbors

    root = app.ensure_profile()
    explore(app.plain, root=root, canvas=CanvasPanel(RelationshipNeighbors(root=root)))


def learn_round(app, data, run):
    run["started"] = profile.now()
    record = session.finish(run, *terminal.collect(run, app.plain))
    save_round(app.root, data, record)
    return record if review(app, record) else None


def open_module(app, language, previous=None):
    root = app.root
    pack, ranks = packs.load(app.args.pack)
    pack["custom"] = bool(app.args.pack)
    subject = app.subjects[language]
    module = subject.modules["vocabulary"]
    title = subject.name + "  /  " + module.name
    direct = module.definition.shortcuts
    learn = module.definition.activities.get("learn")
    with profile.lock(root):
        profile.recover(root)
        initial = profile.manifest(root)
    settings = preferences(initial, language, app.args)
    extra = prepared = oewn_bank = None
    while True:
        active = settings.for_series(previous) if previous else settings
        if active.source == "oewn_predefined" and oewn_bank is None:
            print("Loading the saved OEWN question bank...", flush=True)
            oewn_bank = packs.load_oewn_predefined()
        session_pack = oewn_bank[0] if active.source == "oewn_predefined" else pack
        day = date.today()
        with profile.lock(root):
            profile.recover(root)
            data = profile.manifest(root)
            if data["profile_id"] != initial["profile_id"]:
                raise ValueError("Your active profile changed. Reopen Vocabulary.")
            state = profile.progress(root, language)
            fresh = None
            if previous:
                seen = profile.series_items(root, data, previous)
                fresh = session.remaining(session_pack, previous, seen)
                if previous.get("question_source") == "oewn_predefined" and previous["mode"] == "choose":
                    fresh = [item for item in fresh if "choose" in item.get("answer_formats", [])
                             and isinstance(item.get("distractors"), list)
                             and len(item["distractors"]) == 2]
        try:
            if active.source == "dictionary" and extra is None:
                print("Preparing local dictionary cards...", flush=True)
                extra = list(packs.extra_practice(pack, ranks))
            if active.source == "generated" and prepared is None:
                from . import contrasts
                print("Preparing related meanings from the local dictionary...", flush=True)
                prepared = contrasts.catalog(dict(packs.synsets()), ranks, True, matched=True)
            method_data = oewn_bank if active.source == "oewn_predefined" else prepared
            run, preview = prepare(pack, active, state, extra, previous, fresh, method_data)
            summary = plan_summary(run, active, previous, state, day)
        except (OSError, ValueError, BadZipFile, KeyError) as error:
            run = None
            summary = f"{reports.SOURCES[active.source]} unavailable. See Details."
            preview = f"{reports.SOURCES[active.source]} unavailable.\n{error}\nChoose a source in Settings."
        options = {}
        if "explore" in direct:
            options["explore"] = direct["explore"].spec["title"]
        if run and (learn or app.args.pack):
            options["learn"] = learn.spec["title"] if learn else "Learn today"
        if not previous and active.source in ("predefined", "generated", "oewn_predefined"):
            options["answer"] = f"Answer format   {reports.FORMATS[active.mode]}"
        elif active.source == "dictionary":
            options["answer"] = "Answer format   Explain (required for dictionary cards)"
        if not app.args.pack:
            options["lookup"] = "Look up a word"
        options.update(settings="Settings", history="Session history")
        # Keep the established number shortcuts for the plan and settings.
        for key, activity in direct.items():
            options.setdefault(key, activity.spec["title"])
        if not run:
            preview = "Learn today  /  No session available\n" + preview
        if previous:
            options["reset"] = "Clear series selection"
        options.update(back="Back", home="Home")
        action = app.menu(title, preview, options, summary=summary)
        try:
            if action == "back":
                return
            if action in direct:
                direct[action].launch(app)
            elif action == "settings":
                updated = edit(app, active, pack, previous)
                if updated:
                    save_preferences(root, data["profile_id"], language, updated)
                    settings, previous = updated, None
            elif action == "answer":
                if active.source == "dictionary":
                    app.notice(title, "Dictionary example cards currently support Explain. "
                               "Choose another question method to use Multiple choice.")
                    continue
                selected = app.menu(title, "Choose how you want to answer today's questions.",
                                    {**reports.FORMATS, "back": "Back"})
                if selected != "back":
                    settings = replace(settings, answer=selected)
                    save_preferences(root, data["profile_id"], language, settings)
            elif action == "reset":
                previous = None
            elif action == "lookup":
                lookup(app, ranks)
            elif action == "history":
                previous = app.history((language, "vocabulary")) or previous
            elif action == "learn":
                if active.scheduled and day != date.today():
                    app.notice(title, "A new day has started. Check the updated plan.")
                    continue
                if learn:
                    run.update(learn.metadata())
                    previous = learn.handler(app, data, run)
                else:
                    previous = learn_round(app, data, run)
        except terminal.Back:
            continue
        except (OSError, ValueError, BadZipFile) as error:
            app.notice(title, str(error))
