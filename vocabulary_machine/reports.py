"""Human-readable views of both current and older saved records."""

from collections import Counter

from .session import RATINGS


SOURCES = {
    # Stable IDs remain in saved settings and results. Labels describe the method.
    "predefined": "Saved question bank",
    "generated": "Matched meaning builder",
    "dictionary": "Dictionary example cards",
    "oewn_predefined": "METHOD-JUST-CREATE-IT-ONE-BY-ONE",
}
FORMATS = {"choose": "Multiple choice", "explain": "Explain in your own words"}


def source_label(record):
    source = record.get("question_source")
    if source in SOURCES:
        return SOURCES[source]
    if record.get("kind") == "practice" and "practice_seed" in record:
        return SOURCES["generated"]
    if any(q.get("dictionary_card") for q in record.get("questions", [])):
        return "Includes dictionary cards"
    if record.get("data", {}).get("version") == "en-pilot-1" and record["kind"] == "test":
        return SOURCES["predefined"]
    return "Source unknown"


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
    lines = [f"{question['word']} ({question['pos']})  |  {label}"]
    if question.get("context"):
        lines.extend([question["context"], ""])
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


def analysis_label(record):
    stats = record["summary"]
    partial = "Partial scan · " if stats["skipped_by_reason"] else ""
    return (f"{partial}Writing · Files {stats['read']:,} · Words {stats['tokens']:,} · "
            f"Distinct forms {stats['distinct_forms']:,}")


WRITING_COLUMNS = (("Uses", 10), ("Files", 9))


def writing_counts(row):
    return f"{row['occurrences']:,}", f"{row['files_using_form']:,}"


def writing_table(forms):
    def line(values, word):
        return "".join(value.rjust(size - 2) + "  "
                       for value, (_, size) in zip(values, WRITING_COLUMNS)) + word

    lines = [line([name for name, _ in WRITING_COLUMNS], "Word")]
    lines.extend(line(writing_counts(row), row["form"]) for row in forms)
    return "\n".join(lines)


def summary(record):
    stats = record["summary"]
    if record["kind"] == "analysis":
        grading = record["grading"]
        lines = [f"{record['title']}  |  {record['completed'][:10]}", analysis_label(record),
                 f"Root folders {stats.get('roots', 1)} · Files matched {stats['matched']:,} · Files skipped {stats['skipped_files']:,}"]
        reasons = {"invalid_utf8": "Invalid UTF-8", "unreadable_file": "Unreadable files",
                   "link": "Links or junctions", "profile": "Profile folders",
                   "inaccessible_entry": "Inaccessible entries", "inaccessible_folder": "Inaccessible folders"}
        lines.extend(f"{reasons.get(reason, reason)}  {count:,}"
                     for reason, count in stats["skipped_by_reason"].items())
        lines.extend(["", grading["interpretation"], *grading["limitations"],
                      "Each file counts separately, including copies."])
        return "\n".join(lines)
    count = stats["total"]
    choose = record["mode"] == "choose"
    learning = record["kind"] == "learn"
    mode = FORMATS[record["mode"]]
    who = "Human" if record["respondent"] == "human" else "AI"
    language = "English" if record["language"] == "en" else record["language"]
    lines = [f"{language}  |  Vocabulary  |  {who}  |  {record['completed'][:10]}",
             f"{source_label(record)}  |  {mode}",
             "Review dates updated" if learning else "Review dates unchanged"]
    if learning and record.get("question_source") == "predefined" and any(
            q.get("dictionary_card") for q in record["questions"]):
        lines.append("Includes dictionary reviews.")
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
        lines.extend(band_line(band, row) for band, row in stats["bands"].items())
        if "practice_seed" in record:
            lines.append(f"Question set seed {record['practice_seed']}")
        if correct == count:
            lines += ["", "All sampled meanings recognized."]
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
    lines.append(f"Data version    {record['data']['version']}")
    return "\n".join(lines)


def print_details(record):
    if record["kind"] == "analysis":
        print(writing_table(record["forms"]))
        return
    for question, response in review_order(record):
        print("\n" + detail(question, response))


def print_report(record, details=False):
    print("\n" + summary(record))
    if details:
        print_details(record)
    print(f"\nRun ID  {record['id']}")
