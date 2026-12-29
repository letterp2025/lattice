"""Shared canvas source for precomputed OEWN sense-neighbor records."""

import hashlib
import json
from collections import OrderedDict
from dataclasses import replace
from functools import cached_property
from pathlib import Path
from random import Random

from . import packs, profile
from .canvas_panel import arrange
from .navigation_map import MapSettings, build_map
from .relationship_pack import DEFAULT_RELATIONSHIP_DIR, LANGUAGE_ID, SUBJECT_ID, SUBMODULE_ID
from .word_tree import Link

METHODS = {
    "definition": "Gloss",
    "example": "Example",
    "headword": "Word",
    "dictionary": "OEWN",
}


def relationship_directory(root=None):
    active = Path(root) if root else profile.active_root()
    if active:
        saved = profile.relationship_directory(active, SUBJECT_ID, SUBMODULE_ID)
        if saved:
            return saved.resolve()
    return DEFAULT_RELATIONSHIP_DIR


class RelationshipNeighbors:
    """Read ranked sense IDs from relationship JSON and render them on the canvas."""

    def map_factory(self, tree):
        return build_map(tree, self, self.settings)

    extra_keys = ("v", "p", "x", "l", "g", "b", "z", "i")

    def __init__(self, root=None, *, method="headword", settings=MapSettings(), inspect_map=False):
        self.directory = relationship_directory(root)
        self.data = OrderedDict()
        source = packs.dictionary_dir() / "english-wordnet-2026-json.zip"
        with source.open("rb") as stream:
            self.dictionary_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        self.method = method
        self.settings = settings
        self.inspect_map = inspect_map
        self.shuffle = False
        self.list_view = False
        self.probe = 0

    @cached_property
    def probes(self):
        return sorted(path.stem for path in self.directory.glob("*.json"))

    @cached_property
    def has_probes(self):
        return next(self.directory.glob("*.json"), None) is not None

    def sense_data(self, sense_id):
        if sense_id not in self.data:
            path = self.directory / f"{sense_id}.json"
            if not path.is_file():
                self.data[sense_id] = None
            else:
                data = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    raise ValueError(f"Relationship file must contain a JSON object: {path}")
                source = data.get("source", {})
                scope = data.get("learning_scope", {})
                methods = data.get("methods", {})
                expected_scope = {
                    "subject_id": SUBJECT_ID,
                    "submodule_id": SUBMODULE_ID,
                    "language_id": LANGUAGE_ID,
                }
                if (not isinstance(source, dict) or not isinstance(scope, dict)
                        or not isinstance(methods, dict)
                        or source.get("dictionary_sha256") != self.dictionary_sha256
                        or source.get("sense_id") != sense_id or scope != expected_scope):
                    raise ValueError(
                        f"Relationship file does not match this English/Vocabulary OEWN pack: {path}"
                    )
                self.data[sense_id] = data
            if len(self.data) > 2048:
                self.data.popitem(last=False)
        else:
            self.data.move_to_end(sense_id)
        return self.data[sense_id]

    def toolbar(self, tree):
        controls = [(26, "X Input", "x")]
        if self.method != "dictionary":
            controls.append((35, "L Map" if self.list_view else "L List", "l"))
        if self.method != "dictionary" and not self.list_view:
            controls.append((49, "I", "i"))
        if self.has_probes:
            controls.append((42, "P Next", "p"))
        try:
            data = self.sense_data(tree.pos.sense)
        except (OSError, ValueError):
            data = None
        if (self.method != "dictionary" and data
                and isinstance(data.get("methods", {}).get(self.method), list)):
            controls.append((16, "V Shuffle" if not self.shuffle else "V Rank", "v"))
        return controls

    @property
    def map_title(self):
        return "E5 · " + METHODS[self.method]

    def __call__(self, tree):
        links = self.links(tree)
        if self.method == "dictionary":
            title = "OEWN" if links else "OEWN · no links"
        else:
            data = self.sense_data(tree.pos.sense)
            if data is None:
                title = "E5 · no record"
            elif not data.get("methods", {}).get(self.method):
                title = "E5 · no candidates"
            else:
                title = self.map_title
        return arrange(tree, [(link, False) for link in links]), title

    def links(self, tree):
        """Return the exact selected candidates, preserving JSON order by default."""
        if self.method == "dictionary":
            seen = {(tree.pos.word.casefold(), tree.pos.sense)}
            links = []
            for branch in tree.branches:
                if branch.is_topic:
                    continue
                for link in branch.links:
                    key = link.word.casefold(), link.sense
                    if key not in seen:
                        seen.add(key)
                        links.append(link)
            return links

        return self.links_for(tree.records, Link(tree.pos.word, tree.pos.sense))

    def links_for(self, records, origin):
        """Resolve one JSON list without opening its source in the word panel."""
        data = self.sense_data(origin.sense)
        candidates = data.get("methods", {}).get(self.method) if data else None
        if candidates is None:
            return []
        if not isinstance(candidates, list):
            raise ValueError(
                f"Relationship list {self.method!r} is not an array for {origin.sense}."
            )

        links = []
        for sense_id in candidates:
            record = records.get(sense_id) if isinstance(sense_id, str) else None
            if record is None:
                raise ValueError(
                    f"Relationship record for {origin.sense} contains unknown OEWN sense {sense_id!r}."
                )
            members = record.get("members", [])
            word = origin.word if origin.word in members else next(iter(members), None)
            if not word:
                raise ValueError(f"OEWN sense {sense_id!r} has no display spelling.")
            links.append(Link(word, sense_id))
        if self.shuffle:
            Random(origin.sense).shuffle(links)
        return links

    def empty_hint(self, tree):
        if self.method == "dictionary":
            return "No explicit OEWN links. Search (/) or Random (R) to continue."
        data = self.sense_data(tree.pos.sense)
        if data is None:
            return "No relationship JSON for this meaning. Search (/) or Random (R) to continue."
        if not data.get("methods", {}).get(self.method):
            return "No saved candidates for this input. Search (/) or Random (R) to continue."
        return None

    def act(self, action, tree):
        if action == "g":
            self.settings = replace(self.settings, overlap=self.settings.overlap % 3 + 1)
        elif action == "b":
            self.settings = replace(self.settings, batch=self.settings.batch % 8 + 1)
        elif action == "z":
            return True
        elif action == "l" and self.method != "dictionary":
            self.list_view = not self.list_view
        elif action == "v" and self.method != "dictionary":
            self.shuffle = not self.shuffle
        elif action == "x":
            methods = list(METHODS)
            self.method = methods[(methods.index(self.method) + 1) % len(methods)]
            self.shuffle = False
        elif action == "p":
            if not self.probes:
                return False
            if tree.pos.sense in self.probes:
                self.probe = self.probes.index(tree.pos.sense)
            self.probe = (self.probe + 1) % len(self.probes)
            sense_id = self.probes[self.probe]
            if sense_id not in tree.records:
                raise ValueError(f"Relationship file names unknown OEWN sense {sense_id!r}.")
            names = tree.records[sense_id]["members"]
            tree.open(Link("bank" if "bank" in names else names[0], sense_id))
        else:
            return False
        return True
