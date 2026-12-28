"""Command-line entry point."""

import argparse
import json
import os
import shutil
import secrets
import sys
from collections import Counter
from datetime import date
from functools import partial

from . import automation, packs, profile, reports, session, terminal


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("Use a positive count.")
    return number


def parser():
    command = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    root = argparse.ArgumentParser(prog="vocab" if command == "vocab" else "lattice",
                                   description="Lattice • Explore and practise word meanings locally.")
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
        if name == "show":
            command.add_argument("--details", action="store_true", help="Include all answers and references.")
        if name == "export":
            command.add_argument("destination")
        if name == "remove":
            command.add_argument("--yes", action="store_true", required=True,
                                 help="Permanently delete this run and rebuild affected learning progress.")

    lookup = commands.add_parser("lookup", help="Look up an English headword in OEWN.")
    lookup.add_argument("word")
    info = commands.add_parser("bands", help="Show item counts for each frequency band.")
    info.add_argument("--pack")

    drafts = commands.add_parser("drafts", help="Generate and evaluate ungraded questions offline.")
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

    test = commands.add_parser("test", help="Take a test or exchange a JSON test session.")
    test.add_argument("action", nargs="?", choices=("start", "submit", "rate"))
    test.add_argument("--mode", choices=("explain", "choose"))
    test.add_argument("--continue", dest="previous", metavar="RUN_ID",
                      help="Continue a saved human test by ID or use latest.")
    test.add_argument("--interface", choices=("json",))
    test.add_argument("--respondent", choices=("ai", "human"))
    test.add_argument("--session", help="Original public question file for submit or rate.")
    test.add_argument("--answers", help="JSON answer or self-rating file.")
    test.add_argument("--output", help="Write a new public question file on start.")
    practice = commands.add_parser("practice", help="Practise generated English meaning questions and save the result.")
    practice.add_argument("--count", type=positive, default=5, help="Questions to practise, up to 20.")
    practice.add_argument("--seed", type=int, help="Repeat the same question selection.")
    practice.add_argument("--plain", action="store_true", help="Use simple text prompts.")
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


def prepare(args, root, data, automated, pack, ranks):
    settings = data["settings"]
    learning = args.command == "learn"
    practicing = args.command == "practice"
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
    elif practicing:
        if args.count > 20:
            raise ValueError("Choose at most 20 practice questions, one per topic.")
        from . import contrasts
        seed = args.seed if args.seed is not None else secrets.randbelow(2**32)
        generated, questions = contrasts.practice(seed, args.count)
        mode = "choose"
        respondent = "human"
        run = session.create(pack, questions, mode, respondent, None)
        run["kind"] = "practice"
        run["data"].update(version=generated["version"], dictionary=generated["dictionary"],
                           frequency=generated["frequency"])
        run["practice_seed"] = seed
        return run
    else:
        if args.previous:
            previous = profile.load_result(root, data, args.previous)
            seen = profile.series_items(root, data, previous)
            fresh = session.remaining(pack, previous, seen)
            return session.follow_up(pack, previous, fresh, args.count or settings["test_count"])
        mode = args.mode or "choose"
        if mode == "choose" and args.response_language:
            raise ValueError("--response-language applies to explanations.")
        count = args.count or settings["test_count"]
        questions = packs.sample(items, count, args.band)
        if not questions or (args.count and len(questions) < count):
            raise ValueError(f"Only {len(questions)} items available for this selection.")
    respondent = (args.respondent or "ai") if automated else "human"
    run = session.create(pack, questions, mode, respondent, args.response_language, state)
    if not learning and args.band:
        run["band_filter"] = args.band
    return run


def play(root, data, pack, run_data, plain, count):
    while True:
        record = session.finish(run_data, *terminal.collect(run_data, plain))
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
                fresh = None
            elif record["kind"] == "test":
                seen = profile.series_items(root, current, record)
                this_round = {q["item_id"] for q in record["questions"]}
                if seen & this_round:
                    raise ValueError("Another window completed these questions. Continue the latest round.")
                fresh = session.remaining(pack, record, seen | this_round)
            else:
                fresh = None
            profile.commit(root, record)
        # Saving precedes review. No profile lock is held while waiting for input.
        more = terminal.result_actions(record, plain, None if fresh is None else len(fresh))
        print(f"Run ID  {record['id']}")
        print(f"Saved   {profile.result_path(root, record['id'])}")
        if not more:
            return
        run_data = session.follow_up(pack, record, fresh, count)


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
    if args.command == "test":
        if args.previous and (automated or args.mode or args.band or args.response_language):
            raise ValueError("--continue inherits the human test's mode, band and response language.")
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
    prompt = partial(terminal.profile_prompt, use_plain=plain) if interactive else None
    root = profile.select(args.profile, prompt)
    if interactive and args.command == "test" and not args.mode and not args.previous:
        args.mode = terminal.test_mode(plain)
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
            if args.command == "practice":
                raise ValueError("Run practice in an interactive terminal.")
            raise ValueError("Use an interactive terminal or vocab test start --interface json.")
        pack, ranks = packs.load(getattr(args, "pack", None))
        session_data = prepare(args, root, data, automated, pack, ranks)
        if not session_data:
            return
        if automated:
            return automation.start(root, session_data, args.output)
    play(root, data, pack, session_data, plain, args.count or data["settings"]["test_count"])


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
