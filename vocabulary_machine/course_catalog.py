"""Resolve packaged course declarations to trusted application callables."""

from dataclasses import dataclass
from functools import cache
import json
from pathlib import Path
from typing import Callable

from jsonschema import Draft202012Validator

ROOT = Path(__file__).with_name("courses")


@dataclass(frozen=True)
class Course:
    spec: dict
    modules: dict


@dataclass(frozen=True)
class Submodule:
    spec: dict
    activities: dict

    @property
    def shortcuts(self):
        return {key: activity for key, activity in self.activities.items()
                if activity.interface == "direct"}


@dataclass(frozen=True)
class Activity:
    course: dict
    module: dict
    spec: dict
    handler: Callable
    grading: dict

    @property
    def interface(self):
        return self.spec["execution"].get("interface", "direct")

    def metadata(self):
        return dict(course=self.course["id"], course_version=self.course["version"],
                    submodule=self.module["id"], submodule_version=self.module["version"],
                    activity=self.spec["id"], execution=self.spec["execution"],
                    result=self.spec["result"], grading=self.grading)

    def launch(self, app, *, args=None):
        if self.interface != "direct":
            raise ValueError("This activity needs a prepared session.")
        if app is None:
            return self.handler(None, self, args=args)
        return self.handler(app, self)


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate manifest field: {key}")
        result[key] = value
    return result


def _read(path, validator):
    value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_object)
    error = next(validator.iter_errors(value), None)
    if error:
        raise ValueError(f"{path.name} {error.json_path}: {error.message}")
    return value


def _bind(course, module, spec):
    from . import vocabulary, writing
    from .automation import start

    # Result type, grading method and calling convention are part of each handler's API.
    bindings = {
        "vocabulary.explore": (vocabulary.open_graph, "explore-progress-v1", "none", "direct"),
        "vocabulary.learn": (vocabulary.learn_round, "vocabulary-session-v1", "by-response", "plan"),
        "vocabulary.test": (start, "vocabulary-session-v1", "by-response", "json"),
        "vocabulary.count-words": (writing.open_writing, "writing-usage-v1", "observed-usage-v1", "direct"),
    }
    execution = spec["execution"]
    name = execution["handler"]
    if name not in bindings or name.split(".")[0] != module["id"]:
        raise ValueError(f"Unknown execution.handler for {module['id']}: {name}")
    handler, result, method, interface = bindings[name]
    grading = spec["grading"]
    if "policy" in grading:
        grading = module.get("policies", {}).get(grading["policy"])
        if not grading:
            raise ValueError(f"Unknown grading.policy for {spec['id']}")
    if (spec["result"], grading["method"], execution.get("interface", "direct")) != (
            result, method, interface):
        raise ValueError(f"Incompatible result, grading or interface for {name}")
    if not course.get("language") or course["profile_subject"] != course["language"]:
        raise ValueError(f"{name} requires a language course")
    if interface == "direct" and course["language"] != "en":
        raise ValueError(f"{name} requires English")
    if handler is writing.open_writing:
        if ("input" not in spec or execution.get("trigger") != "manual"
                or execution.get("tokenizer") not in writing.TOKENIZERS):
            raise ValueError(f"Invalid input, trigger or tokenizer for {name}")
    elif "input" in spec or "tokenizer" in execution or "trigger" in execution:
        raise ValueError(f"Unexpected input or execution settings for {name}")
    return Activity(course, module, spec, handler, grading)


def load(root=ROOT):
    schema = json.loads((ROOT / "manifest.schema.json").read_text(encoding="utf-8"))
    validators = {key: Draft202012Validator({"$defs": schema["$defs"], "$ref": f"#/$defs/{key}"})
                  for key in ("course", "module")}
    catalog = {}
    subjects = set()
    for path in sorted(root.glob("*/course.json")):
        course = _read(path, validators["course"])
        key = course["id"]
        if key != path.parent.name or key in catalog or course["profile_subject"] in subjects:
            raise ValueError(f"Duplicate or mismatched course id or profile_subject: {key}")
        subjects.add(course["profile_subject"])
        modules = {}
        for sub in course["submodules"]:
            module = _read(path.parent / sub / "module.json", validators["module"])
            if module["id"] != sub or module["course"] != key:
                raise ValueError(f"Invalid module id or course for {key}/{sub}")
            activities = {}
            for spec in module["activities"]:
                action = spec["id"]
                if action in activities:
                    raise ValueError(f"Duplicate activity id: {action}")
                activities[action] = _bind(course, module, spec)
            modules[sub] = Submodule(module, activities)
        catalog[key] = Course(course, modules)
    return catalog


@cache
def installed():
    catalog = load()
    if not catalog:
        raise ValueError("No course manifests found. Reinstall Lattice with its package data.")
    return catalog
