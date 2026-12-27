"""Command-line entry point."""

import argparse
import json
import os
import shutil
import sys
from collections import Counter
from datetime import date

from . import automation, packs, profile, session, terminal


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("Use a positive count.")
    return number


def parser():
    root = argparse.ArgumentParser(prog="vocab", description="Explore and practise word meanings locally.")
    root.add_argument("--profile", help="Use this profile for one command, without switching.")
    root.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    commands = root.add_subparsers(dest="command", required=True)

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
        if name == "export":
            command.add_argument("destination")
        if name == "remove":
            command.add_argument("--yes", action="store_true", required=True,
                                 help="Permanently delete this run and rebuild affected learning progress.")

    lookup = commands.add_parser("lookup", help="Look up an English headword in OEWN.")
    lookup.add_argument("word")
    info = commands.add_parser("bands", help="Show item counts for each frequency band.")
    info.add_argument("--pack")

    test = commands.add_parser("test", help="Take a test or exchange a JSON test session.")
    test.add_argument("action", nargs="?", choices=("start", "submit", "rate"))
    test.add_argument("--mode", choices=("explain", "choose"))
    test.add_argument("--interface", choices=("json",))
    test.add_argument("--respondent", choices=("ai", "human"))
    test.add_argument("--session", help="Original public question file for submit or rate.")
    test.add_argument("--answers", help="JSON answer or self-rating file.")
    test.add_argument("--output", help="Write a new public question file on start.")
    learn = commands.add_parser("learn", help="Review due words and learn new ones.")
    learn.add_argument("action", choices=("today",))
    learn.add_argument("--dictionary", action="store_true", help="Include additional OEWN practice material.")
    for command in (learn, test):
        command.add_argument("--count", type=positive, help="Test length or daily new-word target.")
        command.add_argument("--band", choices=packs.BANDS, help="Limit test or new words to one group.")
        command.add_argument("--response-language", help="Language tag for typed explanations.")
        command.add_argument("--pack", help="Path to a language pack JSON file.")
        command.add_argument("--plain", action="store_true", help="Use simple text prompts.")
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
            print(r["id"], r["completed"][:10], r["respondent"], r["language"], r["kind"],
                  r["mode"], r["summary"]["total"], "words")
        return
    if not any(r["id"] == args.id for r in data["runs"]):
        raise ValueError("Unknown run ID. See vocab results list.")
    record = profile.read(profile.result_path(root, args.id))
    if args.action == "show":
        terminal.report(record)
    elif args.action == "export":
        automation.output(record, args.destination)
        print(f"Saved {args.destination}")
    else:
        profile.commit(root, record, delete=True)
        print(f"Removed {args.id}")


def prepare(args, root, settings, automated):
    learning = args.command == "learn"
    pack, ranks = packs.load(args.pack)
    items = list(pack["items"])
    state = None
    if learning:
        mode = "explain"
        state = profile.progress(root, pack["language"])
        if args.dictionary:
            if args.pack:
                raise ValueError("--dictionary requires the built-in English pack.")
            items.extend(packs.extra_practice(pack, ranks))
        elif not args.pack:
            # Previously introduced dictionary words still come due in ordinary sessions.
            items.extend(v["card"] for v in state.values() if "card" in v)
        count = args.count or settings["daily_new"]
        questions = session.daily(items, state, count, args.band, date.today().isoformat())
        if not questions:
            print("No reviews or new words available for this selection today.")
            if not args.pack and not args.dictionary:
                print("For more words after the pilot bank, use learn today --dictionary.")
            return None
    else:
        mode = args.mode
        if not mode and not automated:
            while mode not in ("choose", "explain"):
                value = input("[1] Explain in your own words  [2] Choose a meaning > ").strip().lower()
                mode = {"1": "explain", "2": "choose"}.get(value, value)
        mode = mode or "choose"
        if mode == "choose" and args.response_language:
            raise ValueError("--response-language applies to explanations.")
        count = args.count or settings["test_count"]
        questions = packs.sample(items, count, args.band)
        if not questions or (args.count and len(questions) < count):
            raise ValueError(f"Only {len(questions)} items available for this selection.")
    respondent = (args.respondent or "ai") if automated else "human"
    return session.create(pack, questions, mode, respondent, args.response_language, state)


def run(args, automated):
    if args.command in ("lookup", "bands"):
        return show_data(args)
    if args.command == "profile" and args.action in ("create", "open"):
        print(profile.activate(args.path, args.action == "create"))
        return
    interactive = not automated and sys.stdin.isatty() and sys.stdout.isatty()
    if args.command == "test":
        if not automated and any((args.interface, args.respondent, args.session, args.answers, args.output)):
            raise ValueError("For JSON use test start, test submit or test rate.")
        if automated and args.plain:
            raise ValueError("--plain is for interactive sessions.")
        if args.action == "start" and (args.answers or args.session):
            raise ValueError("Use --output for a new session.")
        if args.action in ("submit", "rate") and not (args.session and args.answers):
            raise ValueError("Supply --session and --answers.")
        if args.action in ("submit", "rate") and any((args.mode, args.respondent, args.pack,
                args.output, args.count, args.band, args.response_language)):
            raise ValueError("Choose session settings only on test start.")
    root = profile.select(args.profile, interactive)
    with profile.lock(root):
        profile.recover(root)
        data = profile.manifest(root)
        if args.command == "profile":
            print(root / "profile.json")
            return
        if args.command == "results":
            return results(root, data, args)
        if automated and args.action != "start":
            return automation.submit(root, args)
        if not automated and not interactive:
            raise ValueError("Use an interactive terminal or vocab test start --interface json.")
        session_data = prepare(args, root, data["settings"], automated)
        if not session_data:
            return
        if automated:
            return automation.start(root, session_data, args.output)
    size = shutil.get_terminal_size()
    plain = args.plain or os.getenv("TERM") == "dumb" or size.columns < 60 or size.lines < 18
    record = session.finish(session_data, *terminal.collect(session_data, plain))
    with profile.lock(root):
        profile.recover(root)
        current = profile.manifest(root)
        if current["profile_id"] != data["profile_id"]:
            raise ValueError("The profile at this location changed during the session.")
        if record["kind"] == "learn":
            before, after = ([r["id"] for r in m["runs"] if r["kind"] == "learn"
                              and r["language"] == record["language"]] for m in (data, current))
            if before != after:
                raise ValueError("Learning progress changed in another window. Restart today's session.")
        profile.commit(root, record)
    terminal.report(record)
    print(f"Saved  {profile.result_path(root, record['id'])}")


def main():
    args = parser().parse_args()
    automated = args.command == "test" and args.action is not None
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        run(args, automated)
    except (KeyboardInterrupt, EOFError):
        print("\nSession interrupted.", file=sys.stderr)
        return 130
    except (ValueError, OSError, KeyError, TypeError) as error:
        message = json.dumps({"error": str(error)}) if automated else f"Error: {error}"
        print(message, file=sys.stderr)
        return 2
    return 0
