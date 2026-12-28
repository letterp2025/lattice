"""Review a single private worksheet without access to the coordinator's answer key."""

from filelock import FileLock

from . import profile, terminal


def concern(prompt):
    text = input(prompt + " Explain, or press Enter for no > ").strip()
    return "" if text.casefold().rstrip(".!") in ("n", "no", "none") else text


def mark(title, prompt, options, plain):
    prompt += "\n\nMark every meaning that fits the word here."
    if plain:
        print(f"\n{title}\n{prompt}")
        for k, label in options.items():
            print(f"  {k}. {label}")
        while True:
            answer = input("Letters such as ac, or - for none > ").strip().lower()
            if answer == "-":
                return []
            if answer and set(answer) <= set(options):
                return sorted(set(answer))
    selected = set()
    while True:
        menu = {k: ("[x] " if k in selected else "[ ] ") + label for k, label in options.items()}
        menu["done"] = "Confirm selection" if selected else "None fit"
        key, _ = terminal.screen(title, prompt, menu, menu=True, shortcuts="abcd")
        if key == "done":
            return sorted(selected)
        selected.symmetric_difference_update([key])


def blind(title, row, plain):
    options = row["options"]
    prompt = f"{row['word']} ({row['pos']})\n{row['context']}"
    selected = mark(title, prompt, options, plain)
    print(prompt)
    print("For each option, explain why it fits or what makes it tempting and wrong.")
    reasons = {}
    for k, text in options.items():
        print(f"{k}. {text}  [{'fits' if k in selected else 'does not fit'}]")
        while not reasons.get(k):
            reasons[k] = input("Reason > ").strip()
    concerns = concern("Ambiguity, giveaway or weak alternative?")
    row.update(defensible=selected, reasons=reasons, concerns=concerns)


def check(title, row, original, plain):
    prompt = [original["context"]]
    for k, label in original["options"].items():
        marker = "x" if k in original["defensible"] else " "
        prompt.append(f"[{marker}] {label}")
    prompt.extend([f"Intended  {row['meaning']} ({row['sense']})", f"Hint  {row['hint']}",
                   "Pass only for one clear key, two plausible errors and no clues."])
    choices = {"hold": "Hold for revision", "pass": "Pass"}
    ask = terminal.plain if plain else terminal.screen
    row["verdict"], _ = ask(f"{title}  {row['word']}", "\n".join(prompt), choices, None)


def run(path, count, plain):
    if not path.is_file():
        raise ValueError("Supply the path to your private worksheet.")
    with FileLock(str(path) + ".lock", timeout=1):
        data = profile.read(path)
        slot = data["slot"]
        if slot not in ("1", "2") or path.name not in (f"blind-{slot}.json", f"check-{slot}.json"):
            raise ValueError("Keep the original blind or check worksheet filename.")
        checking = path.name.startswith("check-")
        if checking:
            initial = profile.read(path.with_name(f"blind-{slot}.json"))
            if initial["batch"] != data["batch"] or initial["slot"] != slot:
                raise ValueError("Keep your matching blind worksheet beside the check worksheet.")
            rows = data["checks"]
            field = "verdict"
        else:
            rows = data["questions"]
            field = "defensible"
        print("Leave out personal details. Each completed judgment saves automatically.")
        saved = 0
        for index, row in enumerate(rows):
            if row[field] is not None:
                continue
            title = f"{'Check' if checking else 'Blind review'}  {index + 1}/{len(rows)}"
            if checking:
                original = initial["questions"][index]
                if original["word"] != row["word"] or original["defensible"] is None:
                    raise ValueError("Use your completed blind worksheet for this batch.")
                check(title, row, original, plain)
            else:
                blind(title, row, plain)
            profile.write(path, data)
            saved += 1
            if saved == count:
                break
        remaining = sum(row[field] is None for row in rows)
        print(f"Saved {saved}. Remaining {remaining}. " +
              ("Repeat this command to resume." if remaining else "Return the worksheet to the coordinator."))
