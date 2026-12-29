"""Session generation, public prompts, feedback and completion."""

import random
from collections import Counter
from datetime import date, timedelta
from uuid import uuid4

from . import packs, profile

RATINGS = {"got_it": "Got it", "partly": "Partly", "missed": "Missed", "not_sure": "Not sure"}
OUTCOMES = ("correct", "incorrect", "not_sure")


def daily(items, state, count, selected, today):
    by_id = {i["id"]: i for i in items}
    due = [by_id[k] for k, v in sorted(state.items(), key=lambda p: p[1]["due"])
           if k in by_id and v["due"] <= today]
    introduced = sum(v["introduced"] == today for k, v in state.items() if k in by_id)
    fresh = [i for i in items if i["id"] not in state]
    return due + packs.sample(fresh, max(0, count - introduced), selected)


def create(pack, items, mode, respondent, response_language, state=None):
    language = pack["language"]
    questions = []
    for index, item in enumerate(items, 1):
        question = {k: item[k] for k in ("word", "pos", "context", "meaning", "hint",
                                         "sense", "rank", "band") if k in item}
        if item.get("prompt"):
            question["prompt"] = item["prompt"]
        question.update(id=f"q{index}", item_id=item["id"], source=item.get("source", pack["source"]))
        if state is not None:
            question["previous"] = state.get(item["id"])
            if item.get("dictionary_card"):
                question["dictionary_card"] = True
        if mode == "choose":
            options = [item["meaning"], *item["distractors"]]
            random.shuffle(options)
            question["choices"] = dict(zip("abc", options))
            question["choices"]["not_sure"] = "Not sure"
            question["key"] = "abc"[options.index(item["meaning"])]
        questions.append(question)
    return {
        "schema": 1, "id": uuid4().hex, "started": profile.now(),
        "kind": "learn" if state is not None else "test", "mode": mode,
        "respondent": respondent, "language": language,
        "subject": language, "submodule": "vocabulary", "question_source": "predefined",
        "response_language": packs.language_id(response_language or language),
        "version": "0.1.0", "data": {k: pack[k] for k in ("version", "dictionary", "frequency")},
        "questions": questions,
    }


def remaining(pack, previous, seen):
    if previous["kind"] != "test" or previous["respondent"] != "human":
        raise ValueError("Only completed human tests can be continued.")
    if (pack["language"] != previous["language"] or
            any(pack[key] != previous["data"][key] for key in ("version", "dictionary", "frequency"))):
        raise ValueError("Select the original language pack and data versions with --pack.")
    band = previous.get("band_filter")
    return [item for item in pack["items"]
            if item["id"] not in seen and (not band or item["band"] == band)]


def follow_up(pack, previous, fresh, count):
    """Steer sampling by the last round. Frequency is only a sampling guide."""
    count = min(count, len(fresh))
    if not count:
        raise ValueError("No fresh questions left in this selection.")
    if previous["mode"] == "explain":
        items = packs.sample(fresh, count, None)
    else:
        gaps = {band for band, row in previous["summary"]["bands"].items()
                if row["incorrect"] or row["not_sure"]}
        if gaps:
            focus = [item for item in fresh if item["band"] in gaps]
            items = packs.sample(focus, (count + 1) // 2, None)
        else:
            # Explore the least frequent available forms first after a perfect round.
            ranked = [item for item in fresh if item["rank"] is not None]
            items = sorted(ranked, key=lambda item: item["rank"], reverse=True)[:count]
        taken = {item["id"] for item in items}
        other = [item for item in fresh if item["id"] not in taken]
        items.extend(packs.sample(other, count - len(items), None))
        random.shuffle(items)
    run = create(pack, items, previous["mode"], "human", previous["response_language"])
    run.update(series_id=previous.get("series_id", previous["id"]), parent_id=previous["id"],
               band_filter=previous.get("band_filter"))
    return run


def public(session):
    """Allowlist fields so an exported prompt never includes the scoring key."""
    metadata = ("schema", "id", "kind", "mode", "respondent", "language", "response_language",
                "question_source", "data")
    fields = ("id", "word", "pos", "context", "prompt", "choices")
    return {**{k: session[k] for k in metadata}, "questions": [
        {k: q[k] for k in fields if k in q} for q in session["questions"]
    ]}


def validate(session, payload, *, rating=False):
    field = "rating" if rating else ("choice" if session["mode"] == "choose" else "explanation")
    rows = payload.get("ratings" if rating else "answers")
    if payload.get("id") != session["id"] or not isinstance(rows, list):
        raise ValueError("Supply the session id and an array of answers or ratings.")
    questions = {q["id"]: q for q in session["questions"]}
    parsed = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", field}:
            raise ValueError(f"Each row must contain exactly id and {field}.")
        key, value = row["id"], row[field]
        if not isinstance(key, str) or key not in questions or key in parsed:
            raise ValueError("Unknown or repeated question ID.")
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing {field} for {key}.")
        if field == "choice" and value not in questions[key]["choices"]:
            raise ValueError(f"Invalid choice for {key}.")
        if field == "rating" and value not in RATINGS:
            raise ValueError(f"Invalid self-rating for {key}.")
        parsed[key] = value
    if parsed.keys() != questions.keys():
        raise ValueError("Answer every question exactly once.")
    return parsed


def schedule(old, rating, day):
    streak = ((old or {}).get("streak", 0) + 1) if rating == "got_it" else 0
    interval = (1, 3, 7, 14, 30)[min(streak, 4)]
    return {"introduced": old["introduced"] if old else day.isoformat(),
            "last": day.isoformat(), "rating": rating, "streak": streak,
            "due": (day + timedelta(days=interval)).isoformat()}


def finish(session, answers, ratings, hints):
    rows = []
    mode = session["mode"]
    method = session.get("grading", {}).get("formats", {}).get(mode)
    # Older pending sessions and custom packs predate course policies.
    choose = method == "answer-key-v1" if method else mode == "choose"
    if method and (method not in ("answer-key-v1", "self-rating-v1") or choose != (mode == "choose")):
        raise ValueError("Incompatible saved grading method.")
    learning = session["kind"] == "learn"
    today = date.today()
    for question in session["questions"]:
        key = question["id"]
        value = answers[key]
        item = {"id": key, "item_id": question["item_id"], "hint_used": key in hints}
        if choose:
            item["choice"] = value
            item["outcome"] = ("not_sure" if value == "not_sure" else
                               "correct" if value == question["key"] else "incorrect")
        else:
            item.update(explanation=value, rating=ratings[key])
        if learning:
            item["progress"] = schedule(question["previous"], item["rating"], today)
            if question.get("dictionary_card"):
                card = {k: v for k, v in question.items() if k not in ("id", "previous", "item_id")}
                item["progress"]["card"] = {**card, "id": question["item_id"]}
        rows.append(item)

    def counts(group):
        values = Counter(row["outcome" if choose else "rating"] for row in group)
        return {k: values[k] for k in (OUTCOMES if choose else RATINGS)}

    summary = {"total": len(rows), "assisted": len(hints),
               "assisted_counts": counts(r for r in rows if r["hint_used"]),
               "unassisted_counts": counts(r for r in rows if not r["hint_used"])}
    summary["outcomes" if choose else "self_ratings"] = counts(rows)
    if choose:
        summary["bands"] = {}
        for band in packs.BANDS:
            group = [r for q, r in zip(session["questions"], rows) if q["band"] == band]
            if group:
                summary["bands"][band] = {"total": len(group), **counts(group),
                                           "assisted": sum(r["hint_used"] for r in group)}
    if learning:
        summary["new"] = sum(q["previous"] is None for q in session["questions"])
        summary["reviewed"] = len(rows) - summary["new"]
    return {**session, "completed": profile.now(), "responses": rows, "summary": summary}
