"""Browse English meanings and authored topic groups without starting a session."""

from collections import defaultdict
from dataclasses import dataclass, replace
import json
import random

from . import packs


@dataclass(frozen=True)
class Link:
    word: str
    sense: str
    example: str = ""


@dataclass(frozen=True)
class Branch:
    id: str
    label: str
    links: list[Link]


@dataclass(frozen=True)
class Position:
    word: str
    sense: str
    row: int = 0
    column: int = 0


class WordTree:
    def __init__(self, start="forest"):
        self.records = dict(packs.synsets())
        self.senses = defaultdict(list)
        self.kinds = defaultdict(list)
        self.topics = defaultdict(list)
        for sense, record in self.records.items():
            for word in record["members"]:
                if isinstance(word, str):
                    self.senses[word].append(sense)
            for parent in record.get("hypernym", []):
                self.kinds[parent].append(sense)
        for senses in self.senses.values():
            senses.sort(key=lambda key: (key[-1] != "n", key))
        # Keep the design walkthrough's grove, jungle and rainforest together.
        self.kinds["08455525-n"].sort(key=lambda s: s not in {"08455920-n", "08456014-n", "08456118-n"})
        source = packs.ENGLISH.with_name("en-topics.json")
        for group_id, group in json.loads(source.read_text(encoding="utf8"))["groups"].items():
            members = [Link(*entry) for entry in group["members"]]
            for member in members:
                if member.sense not in self.senses.get(member.word, ()):
                    raise ValueError(f"Unknown word sense for {member.word} in {group_id}")
                others = [item for item in members if item.sense != member.sense]
                self.topics[member.sense].append(Branch(group_id, group["label"], others))
        self.trail = []
        if start not in self.senses:
            raise ValueError(f"No exact dictionary entry for {start!r}.")
        self.restore(Position(start, self.senses[start][0]))

    def restore(self, position):
        self.pos = position
        word, sense = position.word, position.sense
        record = self.records[sense]
        self.definition = record["definition"][0]
        meanings = self.senses[word]
        self.info = f"{packs.POS[sense[-1]]}  ·  {meanings.index(sense) + 1}/{len(meanings)}"
        self.branches = []

        def add(key, label, ids):
            if ids:
                links = []
                for target in ids:
                    names = [n for n in self.records[target]["members"] if isinstance(n, str)]
                    links.append(Link(min(names, key=lambda n: n.count(" ")), target))
                self.branches.append(Branch(key, label, links))

        add("hypernym", "Category", record.get("hypernym"))
        synonyms = [Link(n, sense) for n in record["members"] if isinstance(n, str) and n != word]
        if synonyms:
            self.branches.append(Branch("synonyms", "Same meaning", synonyms))
        label = f"Ways to {word}" if sense.endswith("-v") else f"Types of {word}"
        add("types", label, self.kinds.get(sense))
        add("mero_member", "Includes", record.get("mero_member"))
        add("mero_part", f"Parts of {word}", record.get("mero_part"))
        add("mero_substance", "Made of", record.get("mero_substance"))
        self.branches.extend(self.topics.get(sense, []))

    @property
    def branch(self):
        return self.branches[self.pos.row]

    def move(self, step, *, vertical=False):
        if not self.branches:
            return
        if vertical:
            self.pos = replace(self.pos, row=(self.pos.row + step) % len(self.branches), column=0)
        else:
            self.pos = replace(self.pos, column=(self.pos.column + step) % len(self.branch.links))

    def open(self, link):
        self.trail.append(self.pos)
        self.restore(Position(link.word, link.sense))

    def back(self):
        if not self.trail:
            return False
        self.restore(self.trail.pop())
        return True

    def next_meaning(self):
        senses = self.senses[self.pos.word]
        if len(senses) > 1:
            self.open(Link(self.pos.word, senses[(senses.index(self.pos.sense) + 1) % len(senses)]))

    def surprise(self):
        if self.branches:
            self.open(random.choice(self.branch.links))
        else:
            word = random.choice(list(self.senses))
            self.open(Link(word, self.senses[word][0]))

    def matches(self, query):
        prefix = query.casefold()
        words = [word for word in self.senses if word.casefold().startswith(prefix)]
        words.sort(key=lambda word: (word != query, len(word), word.casefold()))
        return [Link(word, self.senses[word][0]) for word in words]
