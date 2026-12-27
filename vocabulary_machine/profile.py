"""Local registry and portable profiles. Only completed runs enter the index."""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from filelock import FileLock


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    raw = Path(path).read_bytes()
    # Windows PowerShell redirects to UTF-16 by default.
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return data


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False)
    try:
        with tmp:
            json.dump(data, tmp, ensure_ascii=False, indent=2)
            tmp.write("\n")
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def registry():
    if sys.platform == "win32":
        base = Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData/Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Application Support"
    else:
        base = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
        return base / "vocabulary-machine/profile-registry.json"
    return base / "VocabularyMachine/profile-registry.json"


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{32}", value):
        raise ValueError("Expected a 32-character run or session ID.")
    return value


def folder(value):
    path = Path(value).expanduser().resolve()
    return path.parent if path.name.lower() == "profile.json" else path


def manifest(root):
    data = read(root / "profile.json")
    if (data.get("schema") != 1 or not isinstance(data.get("runs"), list)
            or not isinstance(data.get("settings"), dict)):
        raise ValueError("Unsupported or damaged profile.json")
    identifier(data.get("profile_id"))
    return data


def activate(value, create=False):
    root = folder(value)
    if create:
        root.mkdir(parents=True, exist_ok=True)
        if any(root.iterdir()):
            raise ValueError("Choose an empty folder for a new profile.")
        for name in ("results", "learning", "sessions"):
            (root / name).mkdir()
        write(root / "profile.json", {
            "schema": 1, "profile_id": uuid4().hex, "created": now(),
            "settings": {"test_count": 10, "daily_new": 3}, "runs": [],
        })
    data = manifest(root)
    path = registry()
    known = read(path).get("profiles", {}) if path.exists() else {}
    known[data["profile_id"]] = str(root)
    write(path, {"active": str(root), "profiles": known})
    return root


def select(explicit, interactive):
    if explicit:
        root = folder(explicit)
        manifest(root)
        return root
    path = registry()
    saved = read(path).get("active") if path.exists() else None
    if saved and (Path(saved) / "profile.json").is_file():
        manifest(Path(saved))
        return Path(saved)
    if not interactive:
        raise ValueError("No available profile. Use profile create PATH, profile open PATH or --profile PATH.")
    print("Saved profile unavailable." if saved else "Welcome to Vocabulary Machine.")
    while True:
        action = input("[O]pen a profile or [C]reate one? ").strip().lower()
        if action not in ("c", "create", "o", "open"):
            continue
        create = action.startswith("c")
        default = Path.home() / "VocabularyMachine"
        prompt = f"New folder [{default}] " if create else "Profile folder or profile.json > "
        value = input(prompt).strip().strip('"')
        if not value and not create:
            continue
        try:
            return activate(value or default, create)
        except (OSError, ValueError) as error:
            print(error)


def lock(root):
    return FileLock(str(root / ".profile.lock"), timeout=10)


def result_path(root, run_id):
    return root / "results" / (identifier(run_id) + ".json")


def progress(root, language):
    path = root / "learning" / f"{language}.json"
    return read(path) if path.exists() else {}


# A pending edit is replayable. It only refers to files within this profile.
def recover(root):
    pending = root / ".pending.json"
    if not pending.exists():
        return
    change = read(pending)
    data = manifest(root)
    run_id = identifier(change["id"])
    path = result_path(root, run_id)
    deleting = change["action"] == "delete"
    if not deleting and not path.exists():
        write(path, change["record"])
    runs = [r for r in data["runs"] if r["id"] != run_id]
    if not deleting:
        record = read(path)
        runs.append({k: record[k] for k in (
            "id", "kind", "completed", "respondent", "language", "mode", "summary"
        )})
    data["runs"] = runs
    language = change.get("learning")
    if language:
        if not re.fullmatch("[a-z0-9-]+", language):
            raise ValueError("Invalid language in pending change.")
        state = {}
        for entry in runs:
            if entry["kind"] == "learn" and entry["language"] == language:
                for answer in read(result_path(root, entry["id"]))["responses"]:
                    state[answer["item_id"]] = answer["progress"]
        write(root / "learning" / f"{language}.json", state)
    write(root / "profile.json", data)
    if deleting:
        path.unlink(missing_ok=True)
    else:
        (root / "sessions" / f"{run_id}.json").unlink(missing_ok=True)
    pending.unlink()


def commit(root, record, *, delete=False):
    """Call with the profile locked and recovered."""
    path = result_path(root, record["id"])
    if not delete and path.exists():
        raise ValueError("Session already completed.")
    change = {"id": record["id"], "action": "delete" if delete else "save"}
    if not delete:
        change["record"] = record
    if record["kind"] == "learn":
        change["learning"] = record["language"]
    write(root / ".pending.json", change)
    recover(root)
