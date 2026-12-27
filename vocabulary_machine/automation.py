"""File-based JSON protocol for external test respondents."""

import json

from . import profile, session


def output(data, destination=None):
    body = json.dumps(data, ensure_ascii=False, indent=2)
    if destination:
        with open(destination, "x", encoding="utf-8") as stream:
            stream.write(body + "\n")
    else:
        print(body)


def start(root, run, destination):
    path = root / "sessions" / (run["id"] + ".json")
    profile.write(path, {"session": run})
    try:
        output(session.public(run), destination)
    except OSError:
        path.unlink(missing_ok=True)
        raise


def submit(root, args):
    public = profile.read(args.session)
    session_id = profile.identifier(public.get("id"))
    path = root / "sessions" / (session_id + ".json")
    if not path.is_file():
        raise ValueError("Unknown or completed session in this profile.")
    pending = profile.read(path)
    run = pending["session"]
    if public != session.public(run):
        raise ValueError("The question session was changed. Supply the original file.")
    payload = profile.read(args.answers)
    ratings = {}
    if args.action == "rate":
        if "answers" not in pending:
            raise ValueError("Submit explanations before rating them.")
        answers = pending["answers"]
        ratings = session.validate(run, payload, rating=True)
    else:
        answers = session.validate(run, payload)
        if run["mode"] == "explain":
            if pending.get("answers", answers) != answers:
                raise ValueError("Explanations have already been submitted.")
            profile.write(path, {**pending, "answers": answers})
            output({"id": session_id, "next": "rate", "ratings": list(session.RATINGS),
                    "review": [{"id": q["id"], "explanation": answers[q["id"]],
                                "meaning": q["meaning"]} for q in run["questions"]]})
            return
    record = session.finish(run, answers, ratings, set())
    profile.commit(root, record)
    output(record)
