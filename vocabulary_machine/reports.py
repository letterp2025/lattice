"""Human-readable views of both current and older saved records."""

from collections import Counter

from .session import RATINGS


def pairs(record):
    responses = {row["id"]: row for row in record["responses"]}
    return [(q, responses[q["id"]]) for q in record["questions"]]


def revisit(response):
    if "outcome" in response:
        return response["outcome"] != "correct"
    return response["rating"] != "got_it"


def review_order(record):
    return sorted(pairs(record), key=lambda pair: not revisit(pair[1]))


def detail(question, response):
    choice = "choice" in response
    label = response["outcome"].replace("_", " ").capitalize() if choice else RATINGS[response["rating"]]
    if response["hint_used"]:
        label += "  |  Hint opened"
    lines = [f"{question['word']} ({question['pos']})  |  {label}", question["context"], ""]
    answer = question["choices"][response["choice"]] if choice else response["explanation"]
    lines.append(f"Your answer    {answer}")
    if not choice or answer != question["meaning"]:
        lines.append(f"Reference      {question['meaning']}")
    if "progress" in response:
        lines.append(f"Next review    {response['progress']['due']}")
    return "\n".join(lines)


def band_line(band, row, width=12):
    correct, total = row["correct"], row["total"]
    filled = round(width * correct / total)
    bar = "#" * filled + "-" * (width - filled)
    label = "Unranked" if band == "unranked" else f"Band {band}"
    hints = f"   Hints {row['assisted']}" if row["assisted"] else ""
    return f"{label:<9} [{bar}]  {correct:>2}/{total:<2}{hints}"


def correct_fraction(counts):
    total = sum(counts.values())
    return f"{counts['correct']}/{total}" if total else "-"


def summary(record):
    stats = record["summary"]
    count = stats["total"]
    choose = record["mode"] == "choose"
    learning = record["kind"] == "learn"
    mode = ("Daily learning" if learning else "Choose practice" if record["kind"] == "practice"
            else "Meaning recognition" if choose else "Explain")
    who = "Human" if record["respondent"] == "human" else "AI"
    language = "English" if record["language"] == "en" else record["language"]
    lines = [f"{language}  |  {mode}  |  {who}  |  {record['data']['version']}"]
    if choose:
        outcomes = stats["outcomes"]
        correct = outcomes["correct"]
        percent = f"{100 * correct / count:.1f}".removesuffix(".0")
        lines += [
            f"{correct}/{count} correct   {percent}% accuracy",
            f"Incorrect {outcomes['incorrect']}    Not sure {outcomes['not_sure']}",
            f"Correct    Without hint {correct_fraction(stats['unassisted_counts'])}    "
            f"Hint opened {correct_fraction(stats['assisted_counts'])}",
            "", "FREQUENCY BANDS    Correct / sampled",
        ]
        if record["kind"] == "practice":
            lines.insert(1, f"Question set seed {record['practice_seed']}")
            lines.insert(3, "Practice answers are saved for this session. No vocabulary level is calculated.")
        lines.extend(band_line(band, row) for band, row in stats["bands"].items())
        if correct == count and record["kind"] == "practice":
            lines += ["", "All practice questions answered correctly."]
        elif correct == count:
            lines += ["", "All sampled meanings recognized. No upper limit found."]
        else:
            lines += ["", "These counts describe this sample only."]
    else:
        lines += [f"{count} responses   |   Hints opened on {stats['assisted']}", "", "SELF-RATINGS"]
        lines.extend(f"{label:<12} {stats['self_ratings'][key]}" for key, label in RATINGS.items())
        if learning:
            lines += ["", f"New {stats['new']}    Reviewed {stats['reviewed']}"]
            dates = Counter(r["progress"]["due"] for r in record["responses"])
            lines.extend(f"Review on {day}    {n}" for day, n in sorted(dates.items()))
    words = [q["word"] for q, r in pairs(record) if revisit(r)]
    extra = f" (+{len(words) - 5} more)" if len(words) > 5 else ""
    lines.append("Revisit    " + (", ".join(words[:5]) + extra if words else "None"))
    return "\n".join(lines)


def print_details(record):
    for question, response in review_order(record):
        print("\n" + detail(question, response))


def print_report(record, details=False):
    print("\n" + summary(record))
    if details:
        print_details(record)
    print(f"\nRun ID  {record['id']}")
