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
            or not isinstance(data.get("settings"), dict)
            or not isinstance(data.get("data_paths", {}), dict)):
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
            "settings": {"test_count": 10, "daily_new": 3},
            "data_paths": {}, "runs": [],
        })
    data = manifest(root)
    path = registry()
    known = read(path).get("profiles", {}) if path.exists() else {}
    known[data["profile_id"]] = str(root)
    write(path, {"active": str(root), "profiles": known})
    return root


def select(explicit, prompt=None, *, switch=False):
    if explicit:
        root = folder(explicit)
        manifest(root)
        return root
    path = registry()
    saved = read(path).get("active") if path.exists() else None
    if not switch and saved and (Path(saved) / "profile.json").is_file():
        manifest(Path(saved))
        return Path(saved)
    if prompt is None:
        raise ValueError("No available profile. Use profile create PATH, profile open PATH or --profile PATH.")
    message = "Saved profile unavailable." if saved else "Welcome to Lattice."
    if switch:
        message = "Open or create a profile."
    while True:
        create, value = prompt(message, Path.home() / "Lattice")
        if not value:
            continue
        try:
            return activate(value, create)
        except (OSError, ValueError) as error:
            message = str(error)


def lock(root):
    return FileLock(str(root / ".profile.lock"), timeout=10)


def result_path(root, run_id):
    return root / "results" / (identifier(run_id) + ".json")


def load_result(root, data, run_id):
    if run_id == "latest":
        if not data["runs"]:
            raise ValueError("No completed runs yet.")
        run_id = data["runs"][-1]["id"]
    if not any(entry["id"] == run_id for entry in data["runs"]):
        raise ValueError("Unknown run ID. See vocab results list.")
    return read(result_path(root, run_id))


def series_items(root, data, previous):
    """Include sibling rounds when the same saved run is continued twice."""
    first = previous.get("series_id", previous["id"])
    seen = set()
    for entry in data["runs"]:
        if entry.get("kind") != "analysis" and entry.get("series_id", entry["id"]) == first:
            record = previous if entry["id"] == previous["id"] else read(result_path(root, entry["id"]))
            seen.update(q["item_id"] for q in record["questions"])
    return seen


def scope(record):
    # Schema 1 records before guided navigation all came from Vocabulary.
    return record.get("subject", record.get("language")), record.get("submodule", "vocabulary")


def progress(root, language):
    path = root / "learning" / f"{language}.json"
    return read(path) if path.exists() else {}


def active_root():
    """Return the active profile folder when the registry points to an existing profile."""
    path = registry()
    if not path.exists():
        return None
    active = read(path).get("active")
    if not active:
        return None
    root = folder(active)
    return root if (root / "profile.json").is_file() else None


def _path_scope(data, category, subject_id, *, create):
    owner = data
    for key in ("data_paths", category, subject_id):
        if key not in owner:
            if not create:
                return {}
            owner[key] = {}
        owner = owner[key]
        if not isinstance(owner, dict):
            raise ValueError(f"Invalid {category} directory structure in profile.json")
    return owner


def data_directory(root, category, subject_id, submodule_id, *, multiple=False):
    owner = _path_scope(manifest(root), category, subject_id, create=False)
    value = owner.get(submodule_id)
    if value is None:
        return [] if multiple else None
    paths = value if multiple and isinstance(value, list) else [value]
    if any(not isinstance(path, str) or not path.strip() for path in paths):
        raise ValueError(f"Invalid {category} directory in profile.json")
    selected = [Path(path).expanduser() for path in paths]
    return selected if multiple else selected[0]


def save_data_directory(root, category, subject_id, submodule_id, path, *, profile_id=None):
    # Writing roots have been checked for links. Never resolve a saved path
    # again here, as it could have been replaced with a junction.
    selected = path if isinstance(path, list) else Path(path).expanduser().resolve()
    with lock(root):
        recover(root)
        data = manifest(root)
        if profile_id is not None and profile_id != data["profile_id"]:
            raise ValueError("The active profile changed. Reopen the activity.")
        owner = _path_scope(data, category, subject_id, create=True)
        owner[submodule_id] = list(map(str, selected)) if isinstance(selected, list) else str(selected)
        write(root / "profile.json", data)
    return selected


def relationship_directory(root, subject_id, submodule_id):
    return data_directory(root, "relationships", subject_id, submodule_id)


def save_relationship_directory(root, subject_id, submodule_id, path):
    return save_data_directory(root, "relationships", subject_id, submodule_id, path)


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
            "id", "kind", "completed", "respondent", "summary"
        )})
        for field in ("series_id", "subject", "submodule", "language", "mode", "question_source"):
            if field in record:
                runs[-1][field] = record[field]
    data["runs"] = runs
    language = change.get("learning")
    if language:
        if not re.fullmatch("[a-z0-9-]+", language):
            raise ValueError("Invalid language in pending change.")
        state = {}
        for entry in runs:
            if entry["kind"] == "learn" and scope(entry) == (language, "vocabulary"):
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
    if record["kind"] == "learn" and scope(record) == (record.get("language"), "vocabulary"):
        change["learning"] = record["language"]
    write(root / ".pending.json", change)
    recover(root)
