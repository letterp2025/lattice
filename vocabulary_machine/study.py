"""Private, ungraded question evaluation. No profile registry or assessment writes."""

import hashlib
import json
import random
import shutil
from collections import Counter
from pathlib import Path

from filelock import FileLock

from . import contrasts, english, packs, profile, review, terminal


SLOTS = ("1", "2")
FIRST_TARGET = 20


def questions(pack):
    return ([dict(i, origin="generated") for i in pack["items"]] +
            [dict(i, origin="rejected") for i in pack["rejected_sample"]] + pack["controls"])


def meanings(item):
    return [item["meaning"], *item["distractors"]]


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def sentence(item):
    text = item["context"].strip()
    text = text[0].upper() + text[1:]
    return text if text[-1] in ".!?" else text + "."


def packet(pack, slot):
    """Only the blind worksheet goes to each reviewer. The order stays private."""
    rng = random.Random(f"{pack['seed']}-review-{slot}")
    order = questions(pack)
    rng.shuffle(order)
    rows = []
    for index, item in enumerate(order, 1):
        options = meanings(item)
        rng.shuffle(options)
        rows.append(dict(id=index, word=item["word"], pos=item["pos"], context=sentence(item),
                         options=dict(zip("abc", options)), defensible=None,
                         reasons=dict.fromkeys("abc", ""), concerns=None))
    return dict(batch=fingerprint(pack), slot=slot, source=pack["source"], questions=rows), order


def generate(folder, args):
    if folder.exists():
        raise ValueError("Choose a new folder to keep prior evidence intact.")
    if args.method in ("contrasts", "matched"):
        pack = contrasts.generate(args.seed, args.per_band or 12, not args.development,
                                  matched=args.method == "matched")
        if not pack["items"]:
            raise ValueError("No complete contrast groups fit. Try a larger band cap.")
    else:
        pack = english.generate(args.seed, args.per_band or 10, not args.development)
    authored = packs.load()[0]
    pack.update(controls=english.controls(authored), authored_version=authored["version"],
                authored_source=authored["source"])
    skipped = pack.pop("skipped")
    folder.mkdir(parents=True)
    shutil.copyfile(packs.dictionary_dir() / "WNDB_License.txt", folder / "WNDB_License.txt")
    profile.write(folder / "drafts.json", pack)
    profile.write(folder / "skips.json", dict(batch=fingerprint(pack), attempts=skipped))
    for slot in SLOTS:
        profile.write(folder / f"blind-{slot}.json", packet(pack, slot)[0])
    print(f"{len(pack['items'])} drafts, {len(skipped)} skipped. Scoring disabled.")


def read_batch(path, pack, *, expected=None):
    data = profile.read(path)
    if data.get("batch") != (expected or fingerprint(pack)):
        raise ValueError("Study data changed. Generate a new batch and repeat review.")
    return data


def blind_judgments(folder, pack, slot):
    data = read_batch(folder / f"blind-{slot}.json", pack)
    blank, order = packet(pack, slot)
    rows = []
    for row, item in zip(data["questions"], order, strict=True):
        selected = row.pop("defensible")
        reasons = row.pop("reasons")
        concerns = row.pop("concerns")
        if (not isinstance(selected, list) or not set(selected) <= set("abc")
                or len(selected) != len(set(selected)) or not isinstance(concerns, str)
                or not isinstance(reasons, dict) or set(reasons) != set("abc")
                or not all(isinstance(v, str) and v.strip() for v in reasons.values())):
            raise ValueError(f"Complete all blind judgments including reasons for question {row['id']}.")
        marked = sorted(meanings(item).index(row["options"][k]) for k in selected)
        rows.append(dict(id=item["id"], marked=marked, concerns=concerns.strip(),
                         reasons=reasons, options=row["options"]))
        row.update(defensible=None, reasons=dict.fromkeys("abc", ""), concerns=None)
    if data != blank:
        raise ValueError("Use the original blind prompts without editing any choices.")
    locked = dict(batch=data["batch"], slot=slot, judgments=rows)
    path = folder / f"locked-{slot}.json"
    if path.exists() and profile.read(path) != locked:
        raise ValueError("Initial judgments are locked.")
    return locked, order


def reveal(folder, pack, slot):
    destination = folder / f"check-{slot}.json"
    if destination.exists():
        raise ValueError("This review has already been revealed.")
    # Validate both before writing either. Neither reviewer can learn the key
    # while the other still has an editable initial judgment.
    responses = {s: blind_judgments(folder, pack, s) for s in SLOTS}
    for s, (locked, _) in responses.items():
        path = folder / f"locked-{s}.json"
        if not path.exists():
            profile.write(path, locked)
    locked, order = responses[slot]
    profile.write(destination, check_sheet(locked, order, pack["source"]))
    print(f"Blind decisions saved. Complete check-{slot}.json separately.")


def check_sheet(locked, order, source):
    return dict(batch=locked["batch"], slot=locked["slot"], review=fingerprint(locked),
                source=source, checks=[
        dict(id=index, word=i["word"], meaning=i["meaning"], sense=i["sense"],
             hint=i["hint"], verdict=None) for index, i in enumerate(order, 1)])


def judgments(folder, pack, slot):
    path = folder / f"check-{slot}.json"
    if not path.exists():
        return {}
    locked = read_batch(folder / f"locked-{slot}.json", pack)
    sheet = read_batch(path, pack)
    wanted = check_sheet(locked, packet(pack, slot)[1], pack["source"])
    results = {}
    for row, check in zip(locked["judgments"], sheet["checks"], strict=True):
        verdict = check["verdict"]
        if verdict not in (None, "pass", "hold"):
            raise ValueError("Use pass or hold after reviewing the sense and hint.")
        if verdict:
            results[row["id"]] = (row["marked"], row["concerns"], verdict)
        check["verdict"] = None
    if sheet != wanted:
        raise ValueError("Review sheet or initial judgments changed.")
    return results


def decisions(folder, pack, counts=None):
    if counts is None:
        counts = tally(attempts(folder, pack))
    items = questions(pack)
    reviews = [judgments(folder, pack, s) for s in SLOTS]

    def votes(item):
        return [r.get(item["id"]) for r in reviews]

    missed = sum(v is not None and v[0] != [0, 1] for i in items
                 if i["origin"] == "flaw" for v in votes(i))
    complete = all(len(r) == len(items) for r in reviews)
    admitted, statuses = [], {}
    for item in items:
        a, b = votes(item)
        if not a or not b:
            status = "pending"
        elif a[0] != b[0] or a[2] != b[2] or bool(a[1]) != bool(b[1]):
            status = "disagreement"
        elif item["origin"] == "flaw":
            status = "detected" if a[0] == [0, 1] else "missed control"
        elif a[0] != [0] or b[0] != [0]:
            status = "ambiguous or wrong key"
        elif a[1] or b[1] or a[2] != "pass" or b[2] != "pass":
            status = "hold"
        elif counts.get(item["id"], {}).get("concerns") or counts.get(item["id"], {}).get("cue"):
            status = "learner concern"
        else:
            status = "review passed"
            if (complete and not missed and pack["partition"] in ("held-out", "evaluation")
                    and item["origin"] in ("generated", "authored")
                    and item["id"] not in english.HOLDS):
                admitted.append(item)
        statuses[item["id"]] = status
    # If any member is disputed, the remaining keys would no longer be balanced.
    sizes = Counter(i["family"] for i in admitted if "family" in i)
    for item in admitted:
        if "family" in item and sizes[item["family"]] != 3:
            statuses[item["id"]] = "group paused"
    admitted = [i for i in admitted if "family" not in i or sizes[i["family"]] == 3]
    return admitted, statuses, missed, complete


def attempts(folder, pack):
    expected = fingerprint(pack)
    eligible = {i["id"]: i for i in questions(pack) if i["origin"] in ("generated", "authored")}
    assignments = {}
    for index, path in enumerate(sorted(folder.glob("trial-*.json")), 1):
        row = read_batch(path, pack, expected=expected)
        item = eligible.get(row.get("id"))
        person = row.get("participant")
        if (path.name != f"trial-{index:08}.json" or not item
                or type(person) is not int or person <= 0 or type(row.get("hint")) is not bool
                or type(row.get("choice")) is not int or row["choice"] not in range(4)
                or not isinstance(row.get("choices"), list)
                or sorted(row["choices"]) != sorted(meanings(item))
                or any(not isinstance(row.get(k), str) for k in ("reason", "other", "cue"))):
            raise ValueError(f"Invalid or out-of-sequence observation at {path.name}.")
        if "family" in item:
            key = person, item["family"]
            if assignments.setdefault(key, item["id"]) != item["id"]:
                raise ValueError(f"Multiple members of one group shown to one learner at {path.name}.")
        yield row


def pilot_sample(admitted, participant, previous, rng):
    """One member of each contrast group per person, even on later visits."""
    seen = {r["id"] for r in previous if r["participant"] == participant}
    counts = tally(previous)
    candidates = rng.sample(admitted, len(admitted))
    candidates.sort(key=lambda i: (i["id"] not in seen, counts.get(i["id"], Counter())["first"]))
    selected = {}
    for item in candidates:
        selected.setdefault(item.get("family", item["id"]), item)
    result = list(selected.values())
    rng.shuffle(result)
    result.sort(key=lambda i: (i["id"] in seen, counts.get(i["id"], Counter())["first"]))
    return result


def ask_item(item, rng, title, plain):
    choices = meanings(item)
    rng.shuffle(choices)
    options = dict(zip("abc", choices))
    options["not_sure"] = "Not sure"
    prompt = f"{item['word']} ({item['pos']})\n{sentence(item)}\n\nChoose the meaning."
    ask = terminal.plain if plain else terminal.screen
    choice, hint = ask(title, prompt, options, item["hint"])
    picked = 3 if choice == "not_sure" else meanings(item).index(options[choice])
    return choices, picked, hint


def preview(seed, count, plain):
    if seed is None:
        seed = random.SystemRandom().randrange(2**32)
    pack = contrasts.generate(seed, 12, matched=True)
    rng = random.Random(seed)
    sample = pilot_sample(pack["items"], 1, [], rng)
    if count > len(sample):
        raise ValueError(f"Choose at most {len(sample)} questions, one per group.")
    for index, item in enumerate(sample[:count], 1):
        title = f"Ungraded preview  {index}/{count}  Seed {seed}"
        _, picked, _ = ask_item(item, rng, title, plain)
        words = [item["word"], *(e["candidate"] for e in item["evidence"])]
        lines = [sentence(item), f"Focus  {item['axis']}", ""]
        for number, (word, meaning) in enumerate(zip(words, meanings(item), strict=True)):
            if number == 1:
                lines.append("\nOther words in this group")
            tag = "  [your choice]" if picked == number else ""
            lines.append(f"{word}  —  {meaning}{tag}")
        if picked == 3:
            lines.append("You chose Not sure.")
        lines.append("\nExperimental meanings. No score or saved answers.")
        feedback = "\n".join(lines)
        if plain:
            print(feedback)
        else:
            action = "Next question" if index < count else "Finish"
            terminal.screen(title, feedback, {"next": action}, menu=True)
    print(f"Preview finished. Seed {seed}. No results saved.")


def pilot(folder, pack, participant, count, plain):
    previous = list(attempts(folder, pack))
    admitted, *_ = decisions(folder, pack, tally(previous))
    if not admitted:
        raise ValueError("Pilot blocked. Check both reviews, ambiguous controls and learner concerns.")
    rng = random.SystemRandom()
    sample = pilot_sample(admitted, participant, previous, rng)
    print("Ungraded research pilot. Please leave names and personal details out of replies.")
    for index, item in enumerate(sample[:count], 1):
        title = f"Ungraded pilot  {index}/{min(count, len(sample))}"
        choices, picked, hint = ask_item(item, rng, title, plain)
        if not plain:
            print(sentence(item))
            for text in choices:
                print("  " + text)
            print("Your choice  " + (meanings(item) + ["Not sure"])[picked])
        reason = input("Why did you choose it? ").strip()
        other = review.concern("Did another answer fit?")
        cue = review.concern("Did grammar or length give it away?")
        row = dict(batch=fingerprint(pack), id=item["id"], participant=participant,
                   choices=choices, choice=picked, hint=hint, reason=reason, other=other, cue=cue)
        path = folder / f"trial-{len(previous) + 1:08}.json"
        if path.exists():
            raise ValueError("Trial sequence conflict. Check the study folder.")
        profile.write(path, row)
        previous.append(row)
    print("Saved private observations. No score or profile result was created.")


def tally(records):
    counts, seen = {}, set()
    for row in records:
        total = counts.setdefault(row["id"], Counter())
        key = (row["participant"], row["id"])
        if row["other"]:
            total["concerns"] += 1
        if row["cue"]:
            total["cue"] += 1
        if key in seen:
            total["repeats"] += 1
        elif row["hint"]:
            total["hinted_first"] += 1
        else:
            total[row["choice"]] += 1
            total["first"] += 1
            if row["reason"]:
                total[f"reason{row['choice']}"] += 1
        seen.add(key)
    return counts


def length_check(items):
    distinct, middle = 0, 0
    for item in items:
        sizes = list(map(len, meanings(item)))
        if len(set(sizes)) == 3:
            distinct += 1
            middle += sizes[0] == sorted(sizes)[1]
    return middle, distinct


def evidence_summary(pack, admitted, statuses, counts):
    """Summarize progress without disclosing reasons, notes or participant IDs."""
    available = {i["id"] for i in admitted}
    print("\n## Generated questions by review stage\n")
    print("Revised counts words carried over from the first contrast library. "
          f"Ready for inspection requires {FIRST_TARGET} unhinted first attempts. "
          "Each alternative needs a written explanation and fewer selections than the key. "
          "A person still needs to assess the explanations.\n")
    print("| Band | Part | Revised | New | Review concerns | Paused with group | "
          "Pilot eligible | Ready for inspection | Released |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    totals = {}
    for item in pack["items"]:
        row = totals.setdefault((item["band"], item["pos"]), Counter())
        key = item["id"]
        row["revised" if item["revised"] else "new"] += 1
        if statuses[key] == "group paused":
            row["paused"] += 1
        elif statuses[key] not in ("pending", "review passed"):
            row["concerns"] += 1
        if key in available:
            row["eligible"] += 1
            n = counts.get(key, Counter())
            if n["first"] >= FIRST_TARGET and all(n[f"reason{k}"] and n[k] < n[0] for k in (1, 2)):
                row["inspect"] += 1
    for group, row in sorted(totals.items()):
        fields = [*group, row["revised"], row["new"], row["concerns"], row["paused"],
                  row["eligible"], row["inspect"], 0]
        print("| " + " | ".join(map(str, fields)) + " |")


def report(folder, pack):
    counts = tally(attempts(folder, pack))
    admitted, statuses, missed, complete = decisions(folder, pack, counts)
    print(f"# {pack['version']} review record\n")
    print("Both reviews complete." if complete else "Human review pending.")
    print(f"Missed control judgments recorded so far — {missed}.")
    print(f"Eligible for ungraded pilot — {len(admitted)}. Released — 0.\n")
    middle, distinct = length_check(pack["items"])
    print(f"The middle choice by character count was the key on {middle} of {distinct} "
          "drafts with three different lengths.\n")
    if pack["rules"] in (contrasts.RULES, contrasts.MATCHED):
        print("This study uses complete groups of three. The table counts selected drafts. "
              "Preselection holds and sampling omissions count as skips.\n")
        print("Excluded groups of three by reason\n")
        for reason, number in sorted(pack["rejected"].items()):
            print(f"- {number} — {reason}")
        print()
    skips = read_batch(folder / "skips.json", pack)["attempts"]
    skipped = Counter((b, pos) for b, pos, *_ in skips)
    groups = set(skipped) | {(i["band"], i["pos"]) for i in pack["items"]}
    print("| Band | Part | Attempts | Skipped | Drafts | Both reviewed | Disputes | Editorial holds | Pilot eligible |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for group in sorted(groups):
        items = [i for i in pack["items"] if (i["band"], i["pos"]) == group]
        reviewed = sum(statuses[i["id"]] != "pending" for i in items)
        disputes = sum(statuses[i["id"]] == "disagreement" for i in items)
        holds = sum(i["id"] in english.HOLDS for i in items)
        eligible = sum((i["band"], i["pos"]) == group and i["origin"] == "generated" for i in admitted)
        fields = [*group, len(items) + skipped[group], skipped[group], len(items), reviewed,
                  disputes, holds, eligible]
        print("| " + " | ".join(map(str, fields)) + " |")
    print("\nThe First column counts unhinted first attempts. Wrong 1 and Wrong 2 follow draft order.\n")
    print("| Source | Band | Part | Word | Review | First | Key | Wrong 1 | Wrong 2 | Unsure | Hinted first | Repeats | Follow-up |")
    print("|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for i in questions(pack):
        n = counts.get(i["id"], Counter())
        flags = []
        if i["origin"] == "generated" and i["id"] in english.HOLDS:
            flags.append(english.HOLDS[i["id"]])
        if n["concerns"]:
            flags.append("alternative defended")
        if n["cue"]:
            flags.append("grammar or length cue")
        if n["first"] < FIRST_TARGET:
            flags.append("insufficient data")
        for k in (1, 2):
            if n["first"] and not n[k]:
                flags.append(f"unused {k}")
            elif n[k] and not n[f"reason{k}"]:
                flags.append(f"missing rationale {k}")
            if n[k] and n[k] >= n[0]:
                flags.append(f"check popular alternative {k}")
        fields = [i["origin"], i.get("band", "-"), i["pos"], i["word"], statuses[i["id"]],
                  n["first"], n[0], n[1], n[2], n[3], n["hinted_first"], n["repeats"], ", ".join(flags)]
        print("| " + " | ".join(map(str, fields)) + " |")
    if pack["rules"] == contrasts.MATCHED:
        evidence_summary(pack, admitted, statuses, counts)


def run(args, plain=False):
    if args.action == "preview":
        return preview(args.seed, args.count, plain)
    folder = Path(args.worksheet if args.action == "review" else args.folder).expanduser().resolve()
    if any((p / ".git").exists() for p in (folder, *folder.parents)):
        raise ValueError("Use a private study folder outside Git repositories.")
    if args.action == "review":
        return review.run(folder, args.count, plain)
    if args.action == "generate":
        return generate(folder, args)
    pack = profile.read(folder / "drafts.json")
    if pack.get("status") != "draft" or pack.get("rules") not in (
            english.RULES, contrasts.RULES, contrasts.MATCHED):
        raise ValueError("Use a matching draft batch.")
    with FileLock(str(folder / "study.lock"), timeout=1):
        if args.action == "reveal":
            return reveal(folder, pack, args.slot)
        if args.action == "report":
            return report(folder, pack)
        pilot(folder, pack, args.participant, args.count, plain)
