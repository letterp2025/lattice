"""Browse English meanings and authored topic groups without starting a session."""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace
import json
import random

from . import packs


@dataclass(frozen=True)
class Link:
    word: str
    sense: str
    example: str = ""


def representative_link(records, sense):
    names = (n for n in records[sense]["members"] if isinstance(n, str))
    return Link(min(names, key=lambda n: n.count(" ")), sense)


@dataclass(frozen=True)
class Branch:
    branch_id: str
    branch_type: str
    relation_id: str | None
    label: str
    prompt_id: str
    prompt_args: dict
    conversational_label: str
    short_label: str
    links: Sequence[Link]

    @property
    def id(self):
        return self.branch_id

    @property
    def is_topic(self):
        return self.branch_type == "topic_group"


class Choices(Sequence[Link]):
    """Resolve only requested links, skipping the current member in shared groups."""

    def __init__(self, items, resolve=None, skip=None):
        self.items = items
        self.resolve = resolve
        self.skip = skip

    def __len__(self):
        return len(self.items) - (self.skip is not None)

    def __getitem__(self, index):
        indices = range(len(self))
        if isinstance(index, slice):
            return [self[i] for i in indices[index]]
        i = indices[index]
        if self.skip is not None and i >= self.skip:
            i += 1
        item = self.items[i]
        return self.resolve(item) if self.resolve else item


@dataclass(frozen=True)
class Topic:
    id: str
    label: str
    members: tuple[Link, ...]
    prompt_id: str
    prompt_args: dict
    overrides: dict


def render_prompt(prompts, prompt_id, args):
    try:
        return prompts[prompt_id].format_map(args)
    except (KeyError, IndexError, ValueError) as error:
        raise ValueError(f"Invalid branch prompt {prompt_id!r} or missing argument: {error}") from error


@dataclass(frozen=True)
class Position:
    word: str
    sense: str
    row: int = 0
    column: int = 0
    revealed: int = 1


class WordTree:
    def __init__(self, start="forest"):
        self.testing = False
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
        catalog = json.loads(packs.ENGLISH.with_name("en-branch-prompts.json").read_text(encoding="utf8"))
        self.prompts = catalog["prompts"]
        self.relations = catalog["dictionary"]
        self.load_topics(json.loads(packs.ENGLISH.with_name("en-topics.json").read_text(encoding="utf8")))
        self.trail = []
        if start not in self.senses:
            raise ValueError(f"No exact dictionary entry for {start!r}.")
        self.restore(Position(start, self.default_link(start).sense))

    def load_topics(self, data):
        """Keep one member list per topic and one index entry per membership."""
        for group_id, group in data["groups"].items():
            members = []
            overrides = {}
            seen = set()
            prompt = group["prompt_id"]
            args = group.get("prompt_args", {})
            render_prompt(self.prompts, prompt, args)
            for item in group["members"]:
                word, sense = item["word"], item["synset_id"]
                if sense not in self.senses.get(word, ()) or sense in seen:
                    raise ValueError(f"Unknown or duplicate meaning for {word} in {group_id}")
                seen.add(sense)
                members.append(Link(word, sense, item.get("example", "")))
                if "prompt_id" in item:
                    override = (item["prompt_id"], item.get("prompt_args", {}))
                    render_prompt(self.prompts, *override)
                    overrides[sense] = override
            if len(members) < 2:
                raise ValueError(f"Topic {group_id} needs at least two meanings.")
            topic = Topic(group_id, group["label"], tuple(members), prompt, args, overrides)
            for index, member in enumerate(members):
                self.topics[member.sense].append((topic, index))

    def representative(self, sense):
        return representative_link(self.records, sense)

    def dictionary_branch(self, relation, links):
        entry = self.relations[relation]
        prompt = entry["prompt_id"]
        specific = f"{prompt}.{packs.POS[self.pos.sense[-1]]}"
        if specific in self.prompts:
            prompt = specific
        if len(links) == 1 and prompt + ".one" in self.prompts:
            prompt += ".one"
        args = {"word": self.pos.word}
        label = render_prompt(self.prompts, prompt, args)
        short = self.prompts.get(prompt + ".short", entry["label"])
        return Branch(branch_id=f"oewn:2026:{self.pos.sense}:{relation}",
                      branch_type="dictionary_relation", relation_id=relation, label=entry["label"],
                      prompt_id=prompt, prompt_args=args, conversational_label=label,
                      short_label=short, links=links)

    def restore(self, position):
        self.pos = position
        word, sense = position.word, position.sense
        record = self.records[sense]
        self.definition = record["definition"][0]
        meanings = self.senses[word]
        self.info = f"{packs.POS[sense[-1]]}  ·  {meanings.index(sense) + 1}/{len(meanings)}"
        self.branches = []

        for relation in self.relations:
            if relation == "synonyms":
                names = record["members"]
                links = Choices(names, lambda name: Link(name, sense), skip=names.index(word))
            else:
                ids = self.kinds.get(sense, ()) if relation == "hyponym" else record.get(relation, ())
                links = Choices(ids, self.representative)
            if links:
                self.branches.append(self.dictionary_branch(relation, links))

        for topic, index in self.topics.get(sense, ()):
            prompt, args = topic.overrides.get(sense, (topic.prompt_id, topic.prompt_args))
            label = render_prompt(self.prompts, prompt, args)
            self.branches.append(Branch(
                branch_id=topic.id, branch_type="topic_group", relation_id=None, label=topic.label,
                prompt_id=prompt, prompt_args=args, conversational_label=label,
                short_label=topic.label, links=Choices(topic.members, skip=index),
            ))

        self.revealed = min(max(position.revealed, 1 if self.branches else 0), len(self.branches))
        row = min(position.row, max(self.revealed - 1, 0))
        column = min(position.column, len(self.branches[row].links) - 1) if self.branches else 0
        self.pos = replace(position, row=row, column=column)

    @property
    def visible_count(self):
        return self.revealed

    @property
    def has_more(self):
        return self.revealed < len(self.branches)

    def reveal_next(self):
        """Reveal one more connection group and focus it."""
        if not self.has_more:
            return False
        self.pos = replace(self.pos, row=self.revealed, column=0)
        self.revealed += 1
        return True

    def reveal_remaining(self):
        """Show all groups immediately and focus the last one revealed."""
        if self.has_more:
            self.pos = replace(self.pos, row=len(self.branches) - 1, column=0)
        self.revealed = len(self.branches)

    @property
    def branch(self):
        return self.branches[self.pos.row]

    def move(self, step, *, vertical=False):
        if not self.visible_count:
            return
        if vertical:
            self.pos = replace(self.pos, row=(self.pos.row + step) % self.visible_count, column=0)
        else:
            self.pos = replace(self.pos, column=(self.pos.column + step) % len(self.branch.links))

    def open(self, link):
        self.trail.append(replace(self.pos, revealed=self.revealed))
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
            self.open(self.default_link(word))

    def default_link(self, word):
        """Resolve an exact spelling when no individual meaning was specified."""
        return Link(word, self.senses[word][0])

    def matches(self, query):
        prefix = query.casefold()
        words = [word for word in self.senses if word.casefold().startswith(prefix)]
        words.sort(key=lambda word: (word != query, len(word), word.casefold()))
        return [self.default_link(word) for word in words]
