"""Command-line entry point."""

import argparse
import json
import os
import shutil
import sys
from collections import Counter

from . import automation, course_catalog, packs, profile, reports, session


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("Use a positive count.")
    return number


def parser():
    command = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    root = argparse.ArgumentParser(
        prog="vocab" if command == "vocab" else "lattice",
        description="Run lattice to choose a course. Use lattice english vocabulary --help "
                    "for Explore Graph and writing analysis.",
        epilog="For automation and contributor commands see DOCS/CLI_PROTOCOL.md and DOCS/OFFLINE/STUDY.md.")
    root.set_defaults(pack=None)
    root.add_argument("--plain", action="store_true", help="Use simple text prompts.")
    root.add_argument("--profile", help="Use this profile for one command, without switching.")
    root.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    commands = root.add_subparsers(dest="command", metavar="command", title="Courses and utilities")

    for key, course in course_catalog.installed().items():
        if not any(module.shortcuts for module in course.modules.values()):
            continue
        course_parser = commands.add_parser(key, help=course.spec["title"])
        module_parsers = course_parser.add_subparsers(dest="module", required=True)
        for sub, module in course.modules.items():
            if not module.shortcuts:
                continue
            subparser = module_parsers.add_parser(sub, help=module.spec["title"])
            actions = subparser.add_subparsers(dest="action", required=True)
            for name, activity in module.shortcuts.items():
                command = actions.add_parser(name, help=activity.spec["title"])
                command.set_defaults(shortcut=activity)
                if "input" in activity.spec:
                    command.add_argument("--root", action="append", metavar="PATH",
                                         help="Repeat for multiple folders. Overrides saved folders for this scan.")

    profiles = commands.add_parser("profile", help="Create, switch or locate your profile.")
    actions = profiles.add_subparsers(dest="action", required=True)
    for name in ("create", "open"):
        actions.add_parser(name).add_argument("path")
    actions.add_parser("show")

    results = commands.add_parser("results", help="List, review, export or remove a completed run.")
    actions = results.add_subparsers(dest="action", required=True)
    actions.add_parser("list")
    for name in ("show", "export", "remove"):
        command = actions.add_parser(name)
        command.add_argument("id")
        if name == "show":
            command.add_argument("--details", action="store_true", help="Include answers or the complete word table.")
        if name == "export":
            command.add_argument("destination")
        if name == "remove":
            command.add_argument("--yes", action="store_true", required=True,
                                 help="Permanently delete this run and rebuild affected learning progress.")

    lookup = commands.add_parser("lookup", help="Look up an English headword in OEWN.")
    lookup.add_argument("word")
    info = commands.add_parser("bands", help="Show item counts for each frequency band.")
    info.add_argument("--pack")

    drafts = commands.add_parser("drafts")
    actions = drafts.add_subparsers(dest="action", required=True)
    review = actions.add_parser("review", help="Work through one private blind or check worksheet.")
    review.add_argument("worksheet", help="Path to your blind-N.json or check-N.json.")
    review.add_argument("--count", type=positive, help="Stop after this many new judgments.")
    review.add_argument("--plain", action="store_true")
    for name in ("generate", "reveal", "pilot", "report"):
        action = actions.add_parser(name)
        action.add_argument("folder", help="Private study folder outside the repository.")
        if name == "generate":
            action.add_argument("--seed", type=int, default=42)
            action.add_argument("--method", choices=("siblings", "contrasts", "matched"), default="siblings",
                                help="Dictionary siblings, contrasts or contrasts with a shared sentence.")
            action.add_argument("--per-band", type=positive,
                                help="Band cap. Defaults to 10 for siblings and 12 otherwise.")
            action.add_argument("--development", action="store_true")
        if name == "reveal":
            action.add_argument("--slot", choices=("1", "2"), required=True)
        if name == "pilot":
            action.add_argument("--plain", action="store_true")
            action.add_argument("--participant", type=positive, required=True,
                                help="Reuse the same anonymous study number for repeat visits.")
            action.add_argument("--count", type=positive, default=10)

    test = commands.add_parser("test", description="JSON sessions only. For learning, open lattice.")
    test.add_argument("action", nargs="?", choices=("start", "submit", "rate"))
    test.add_argument("--mode", choices=("explain", "choose"))
    test.add_argument("--method", choices=("saved", "one-by-one"),
                      help="Use the saved question bank or the static OEWN question bank.")
    test.add_argument("--continue", dest="previous", metavar="RUN_ID",
                      help=argparse.SUPPRESS)
    test.add_argument("--interface", choices=("json",))
    test.add_argument("--respondent", choices=("ai", "human"))
    test.add_argument("--session", help="Original public question file for submit or rate.")
    test.add_argument("--answers", help="JSON answer or self-rating file.")
    test.add_argument("--output", help="Write a new public question file on start.")
    practice = commands.add_parser(
        "practice", help="Open Vocabulary settings for the matched meaning builder.",
        description=f"Moved to Vocabulary settings under {reports.SOURCES['generated']}.")
    practice.add_argument("--count", type=positive, default=5, help="Questions to practise, up to 20.")
    practice.add_argument("--seed", type=int, help="Repeat the same question selection.")
    practice.add_argument("--plain", action="store_true", help="Use simple text prompts.")
    learn = commands.add_parser("learn")
    learn.add_argument("action", choices=("today",))
    learn.add_argument("--dictionary", action="store_true", help="Include additional OEWN practice material.")
    for command in (learn, test):
        command.add_argument("--count", type=positive, help="Test length or daily new-word target.")
        command.add_argument("--band", choices=packs.BANDS, help="Limit test or new words to one group.")
        command.add_argument("--response-language", help="Language tag for typed explanations.")
        command.add_argument("--pack", help="Path to a language pack JSON file.")
        command.add_argument("--plain", action="store_true", default=argparse.SUPPRESS, help="Use simple text prompts.")
    return root


def show_data(args):
    pack, ranks = packs.load(getattr(args, "pack", None))
    if args.command == "bands":
        print(f"{pack['language']}  |  {pack['version']}  |  {pack['frequency']}")
        counts = Counter(q["band"] for q in pack["items"])
        for key, label in zip(packs.BANDS, ("1-1000", "1001-2000", "2001-3000", "3001-5000", "5001+", "no rank")):
            print(f"{key:>8}   {label:<11} {counts[key]} assessment items")
        return
    word = args.word.strip()
    rank = ranks.get(word.lower())
    print(f"{word}  |  rank {rank or '-'}  |  band {packs.band(rank)}  |  {pack['frequency']}")
    found = False
    for member, sense, entry in packs.lookup(word):
        found = True
        print(f"\n{member} ({packs.POS[sense[-1]]})  {sense}")
        print("  " + " / ".join(entry["definition"]))
        for example in entry.get("example", []):
            print("  " + (example if isinstance(example, str) else example["text"]))
    if not found:
        raise ValueError("No exact OEWN entry. Try the base form.")
    print("\nOpen English Wordnet 2026 and Princeton WordNet | CC BY 4.0 | https://en-word.net/")


def results(root, data, args):
    if args.action == "list":
        if not data["runs"]:
            print("No completed runs yet.")
        for r in reversed(data["runs"]):
            if r["kind"] == "analysis":
                print(r["id"], r["completed"][:10], r["respondent"], *profile.scope(r),
                      reports.analysis_label(r))
                continue
            print(r["id"], r["completed"][:10], r["respondent"], *profile.scope(r),
                  reports.source_label(r), reports.FORMATS.get(r["mode"], r["mode"]),
                  r["summary"]["total"], "word" if r["summary"]["total"] == 1 else "words")
        return
    if args.action == "remove" and args.id == "latest":
        raise ValueError("Removal requires the full run ID.")
    record = profile.load_result(root, data, args.id)
    if args.action == "show":
        reports.print_report(record, args.details)
    elif args.action == "export":
        automation.output(record, args.destination)
        print(f"Saved {args.destination}")
    else:
        profile.commit(root, record, delete=True)
        print(f"Removed {args.id}")


def start_json(args, root, data):
    method = "oewn_predefined" if args.method == "one-by-one" else "predefined"
    if method == "oewn_predefined":
        if args.pack:
            raise ValueError("--method one-by-one uses the built-in OEWN dataset and cannot be combined with --pack.")
        pack, _ = packs.load_oewn_predefined()
    else:
        pack, _ = packs.load(args.pack)
    mode = args.mode or ("explain" if method == "oewn_predefined" else "choose")
    if mode == "choose" and args.response_language:
        raise ValueError("--response-language applies to explanations.")
    count = args.count or data["settings"]["test_count"]
    items = pack["items"]
    if mode == "choose" and method == "oewn_predefined":
        items = [item for item in items if "choose" in item.get("answer_formats", [])
                 and isinstance(item.get("distractors"), list)
                 and len(item["distractors"]) == 2]
    questions = packs.sample(items, count, args.band)
    if not questions or (args.count and len(questions) < count):
        raise ValueError(f"Only {len(questions)} items available for this selection.")
    run = session.create(pack, questions, mode, args.respondent or "ai", args.response_language)
    run["question_source"] = method
    if args.band:
        run["band_filter"] = args.band
    if args.pack:
        return automation.start(root, run, args.output)
    activity = course_catalog.installed()["english"].modules["vocabulary"].activities["test"]
    run.update(activity.metadata())
    return activity.handler(root, run, args.output)


def run(args, automated):
    size = shutil.get_terminal_size()
    plain = (getattr(args, "plain", False) or os.getenv("TERM") == "dumb"
             or size.columns < 60 or size.lines < 18)
    if args.command == "drafts":
        from . import study
        return study.run(args, plain or not (sys.stdin.isatty() and sys.stdout.isatty()))
    if args.command in ("lookup", "bands"):
        return show_data(args)
    if args.command == "profile" and args.action in ("create", "open"):
        print(profile.activate(args.path, args.action == "create"))
        return
    interactive = not automated and sys.stdin.isatty() and sys.stdout.isatty()
    shortcut = getattr(args, "shortcut", None)
    if shortcut and "input" in shortcut.spec and not interactive:
        return shortcut.launch(None, args=args)
    if args.command in (None, "learn") or shortcut:
        if not interactive:
            if shortcut:
                print(f"Open lattice {args.command} {args.module} {args.action} in an interactive terminal.")
            else:
                print("Open lattice in a terminal, then select English -> Vocabulary -> Learn today.")
            return
        if args.command == "learn" and args.dictionary and args.pack:
            raise ValueError("--dictionary requires the built-in English pack.")
        from .app import App
        return App(args, plain).run()
    if args.command == "practice" or (args.command == "test" and not automated):
        source_id = ("generated" if args.command == "practice" else
                     "oewn_predefined" if args.method == "one-by-one" else "predefined")
        source = reports.SOURCES[source_id]
        print("Open lattice and select English -> Vocabulary. "
              f"In Settings choose {source}, save, then select Learn today. "
              "Open History to plan fresh questions from a saved series.")
        return
    if automated:
        if args.previous:
            raise ValueError("Use History in Lattice to plan fresh questions.")
        if args.plain:
            raise ValueError("--plain is for interactive sessions.")
        if args.action == "start" and (args.answers or args.session):
            raise ValueError("Use --output for a new session.")
        if args.action in ("submit", "rate") and not (args.session and args.answers):
            raise ValueError("Supply --session and --answers.")
        if args.action in ("submit", "rate") and any((args.mode, args.method, args.respondent, args.pack,
                args.output, args.count, args.band, args.response_language)):
            raise ValueError("Choose session settings only on test start.")
    root = profile.select(args.profile)
    with profile.lock(root):
        profile.recover(root)
        data = profile.manifest(root)
        if args.command == "profile":
            print(root / "profile.json")
            return
        if args.command == "results":
            return results(root, data, args)
        if args.action == "start":
            return start_json(args, root, data)
        return automation.submit(root, args)


def main():
    automated = False
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        args = parser().parse_args()
        automated = args.command == "test" and args.action is not None
        run(args, automated)
    except (KeyboardInterrupt, EOFError):
        print("\nSession interrupted.", file=sys.stderr)
        return 130
    except (ValueError, OSError, KeyError, TypeError) as error:
        message = json.dumps({"error": str(error)}) if automated else f"Error: {error}"
        print(message, file=sys.stderr)
        return 2
    return 0
