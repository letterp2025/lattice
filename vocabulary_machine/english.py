"""Conservative English draft generation from OEWN sibling senses."""

import hashlib
import random
import re
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations

from . import packs

RULES = "siblings-1"
CREDIT = ("Examples and definitions selected from Open English Wordnet 2026 core by the "
          "Open English Wordnet team, derived from Princeton University WordNet. "
          "CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ https://en-word.net/ "
          "See WNDB_License.txt. Ranks from Google Books via Peter Norvig.")
_COMMON = frozenset("a the an in on at for of to that or by as with from and it is are be "
                    "some into which this who has have had not any can where being about within".split())
STOP = _COMMON.union("something someone one's very usually especially act other more".split())
# Display only. Match whole normalized forms, never stems or substrings.
WRITING_COMMON = _COMMON.union("""
    i me my mine myself we us our ours ourselves you your yours yourself yourselves
    he him his himself she her hers herself its itself they them their theirs themselves
    these those what whom whose when why how whether if but nor so than then because
    while although though until unless since per through between out up down over under
    before after during around against off without here there also both either neither
    each every all no more most such just only very am was were been do does did doing
    having will would should could shall may might must
    i'm i'd i'll i've you're you'd you'll you've he's he'd he'll she's she'd she'll
    it's it'd it'll we're we'd we'll we've they're they'd they'll they've that's there's
    what's who's isn't aren't wasn't weren't haven't hasn't hadn't don't doesn't didn't
    can't cannot couldn't won't wouldn't shouldn't mustn't
""".split())
# A small high-precision warning list. Human reviewers must check other paraphrases.
ALIASES = {"quick": "fast", "journey": "trip", "keen": "wanting", "desire": "wanting",
           "rapid": "fast", "large": "big", "little": "small", "begin": "start",
           "exactly": "exact", "mount": "support", "mounted": "support", "supports": "support",
           "framework": "frame", "ringing": "struck", "obstructing": "preventing"}


_DRAFT = re.compile(r"[a-z]+(?:'[a-z]+)?")
_WRITING = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")


def normalize_writing(text):
    return unicodedata.normalize("NFC", text).replace("’", "'").replace("‘", "'").casefold()


def tokens(text, *, writing=False):
    """Draft checks keep their ASCII rules. Writing preserves accents and repetition."""
    if writing:
        return _WRITING.findall(normalize_writing(text))
    return _DRAFT.findall(text.casefold())


def content(text):
    return {ALIASES.get(t, t) for t in tokens(text) if t not in STOP}


def wording(left, right):
    a, b = tokens(left), tokens(right)
    if a == b:
        return "duplicate"
    x, y = content(left), content(right)
    if not x - y or not y - x or len(x & y) / len(x | y) >= .6:
        return "meaning overlap"
    if max(len(a), len(b)) > 2 * min(len(a), len(b)):
        return "length cue"


def context_issue(word, text):
    if not text:
        return "missing example"
    words = tokens(text)
    if words.count(word) != 1:
        return "missing target"
    if len(words) < 6 or len(content(text) - {word}) < 2:
        return "weak context"


def root(word):
    return re.sub(r"(?:ation|ing|ion|ed|es|e|s)$", "", word)


def echoes(word, text):
    stem = root(word)
    return any(word == t or (len(stem) >= 4 and root(t).startswith(stem)) for t in tokens(text))


def ancestors(db, sense):
    seen = set()
    queue = [sense]
    while queue:
        for parent in db[queue.pop()].get("hypernym", []):
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)
    return seen


def relation_issue(db, left, right):
    a, b = db[left], db[right]
    if left == right or set(a["members"]).intersection(b["members"]):
        return "shared sense or lemma"
    if packs.POS[left[-1]] != packs.POS[right[-1]]:
        return "part of speech"
    if left in ancestors(db, right) or right in ancestors(db, left):
        return "broader or narrower"
    if any(right in a.get(rel, []) or left in b.get(rel, [])
           for rel in ("similar", "also", "entails", "causes", "mero_part")):
        return "related meanings"


def pair_issue(db, left, right):
    issue = relation_issue(db, left, right)
    if issue:
        return issue
    a, b = db[left], db[right]
    if not set(a.get("hypernym", [])).intersection(b.get("hypernym", [])):
        return "unrelated"
    return wording(a["definition"][0], b["definition"][0])


def held_out(word):
    # Partition by headword before sampling, independent of the generation seed.
    return hashlib.sha256(word.encode()).digest()[0] < 128


def gloss(entry, ranks):
    text = entry["definition"][0]
    words = tokens(text)
    if not 4 <= len(words) <= 12 or not re.fullmatch("[a-z][a-z ',.-]+", text):
        return None
    if words[-1] in {"the", "a", "to", "at", "from", "of", "by", "with", "for"}:
        return None
    if any(ranks.get(t, 100000) > 20000 for t in words):
        return None
    return text


def form(text):
    first = text.split()[0]
    if first in {"a", "an", "the"}:
        return "article"
    return "gerund" if first.endswith("ing") else "bare"


def choose(db, siblings, ranks, sense, word, rng, log, rejects):
    target = db[sense]
    meaning = gloss(target, ranks)
    if not meaning:
        return None, "unsuitable definition"
    examples = [e for e in target.get("example", []) if isinstance(e, str) and word in tokens(e)]
    usable = [e for e in examples if not context_issue(word, e) and len(tokens(e)) <= 18
              and re.search(rf"\b{word}\b", e, re.I)]
    if not usable:
        return None, "weak context" if examples else "missing example"
    context = rng.choice(usable)
    if echoes(word, meaning) or content(context) & content(meaning):
        return None, "wording cue"
    for parent in target.get("hypernym", []):
        family = siblings[parent]
        topic = db[parent]["members"][0]
        if len(family) > 80 or len(family) < 3 or echoes(word, topic):
            continue
        candidates = []
        for other in family:
            if other == sense:
                continue
            text = gloss(db[other], ranks)
            if not text:
                log["unsuitable definition"] += 1
                continue
            issue = pair_issue(db, sense, other)
            if not issue and (echoes(word, text) or content(context) & content(text)):
                issue = "wording cue"
            if not issue and not content(text) & content(meaning):
                issue = "weak topic match"
            if not issue and form(text) != form(meaning):
                issue = "grammar cue"
            if not issue and max(len(text), len(meaning)) > 1.65 * min(len(text), len(meaning)):
                issue = "length cue"
            if issue:
                log[issue] += 1
            else:
                candidates.append(other)
        if len(candidates) < 2:
            continue
        rng.shuffle(candidates)

        def preference(k):
            text = db[k]["definition"][0]
            return (-len(content(meaning) & content(text)), abs(len(text) - len(meaning)))

        candidates.sort(key=preference)
        for a, b in combinations(candidates, 2):
            issue = pair_issue(db, a, b)
            texts = [db[k]["definition"][0] for k in (a, b)]
            if not issue and max(map(len, texts)) > 1.65 * min(map(len, texts)):
                issue = "length cue"
            common = content(texts[0]) & content(texts[1]) & content(meaning)
            if not issue and not common:
                issue = "weak topic match"
            if not issue and any(len(content(t) - common) < 2 for t in [meaning, *texts]):
                issue = "insufficient contrast"
            if issue:
                log[issue] += 1
                rejects.setdefault(word, dict(word=word, pos=packs.POS[sense[-1]], sense=sense,
                    context=context, meaning=meaning, distractors=texts, reason=issue,
                    alternatives=[a, b], hint="Look for clues in the sentence."))
                continue
            shared = set(tokens(meaning)) & set(tokens(texts[0])) & set(tokens(texts[1])) - STOP
            evidence = [{"sense": k, "shared_parent": parent, "topic": topic,
                         "candidate": db[k]["members"][0],
                         "shared_words": sorted(common),
                         "contrast": sorted(content(text) - content(meaning)),
                         "key_features": sorted(content(meaning) - content(text))}
                        for k, text in zip((a, b), texts)]
            return dict(word=word, pos=packs.POS[sense[-1]], sense=sense, context=context,
                        meaning=meaning, distractors=texts, evidence=evidence,
                        hint=(f"How does the sentence narrow down '{sorted(shared)[0]}'?"
                              if shared else "Which detail in the sentence distinguishes the choices?")), None
    return None, "too few alternatives"


def generate(seed, per_band, evaluation=True):
    pack, ranks = packs.load()
    excluded = {i["word"] for i in pack["items"]} | {"light", "animal", "quick", "fast", "trip"}
    rng = random.Random(seed)
    db = dict(packs.synsets())
    siblings = defaultdict(list)
    pools = defaultdict(list)
    for sense, entry in db.items():
        for parent in entry.get("hypernym", []):
            siblings[parent].append(sense)
        if sense[-1] not in "nv" or not entry.get("example"):
            continue
        for word in entry["members"]:
            if (word in ranks and word not in excluded and word.isalpha()
                    and held_out(word) == evaluation):
                pools[packs.band(ranks[word])].append((word, sense))

    items, skipped, log, rejects = [], [], Counter(), {}
    used, used_senses = set(), set()
    for band, pool in sorted(pools.items()):
        rng.shuffle(pool)
        total = 0
        for word, sense in pool:
            if word in used:
                continue
            if sense in used_senses:
                skipped.append([band, packs.POS[sense[-1]], word, sense, "repeated sense"])
                continue
            item, issue = choose(db, siblings, ranks, sense, word, rng, log, rejects)
            if issue:
                skipped.append([band, packs.POS[sense[-1]], word, sense, issue])
                continue
            item.update(id=f"en-oewn-{sense}-{word}", rank=ranks[word], band=band, draft=True)
            used_senses.add(sense)
            items.append(item)
            used.add(word)
            total += 1
            if total == per_band:
                break
    sample = []
    for word, row in rejects.items():
        if word not in used:
            row.update(id=f"reject-{word}", rank=ranks[word], band=packs.band(ranks[word]), draft=True)
            sample.append(row)
    rng.shuffle(sample)
    return dict(language="en", version=f"en-draft-{RULES}-{seed}-{per_band}-{'eval' if evaluation else 'dev'}",
                seed=seed, rules=RULES, per_band=per_band, rejected_sample=sample[:5],
                status="draft", partition="held-out" if evaluation else "development",
                dictionary=pack["dictionary"], frequency=pack["frequency"], source=CREDIT,
                items=items, skipped=skipped, rejected=dict(log))


# Preserve the first automatic results. These are additional editorial holds, not reviewer votes.
HOLDS = {
    "en-oewn-08196797-n-population": "people living in a country also fits",
    "en-oewn-08066153-n-association": "professional organization also fits the example",
    "en-oewn-13956593-n-crisis": "a difficult situation also fits",
    "en-oewn-13806578-n-expansion": "the specific expression is a sum of terms",
    "en-oewn-07560035-n-affection": "broader feeling fits the example",
    "en-oewn-06752258-n-accounting": "two explanations of actions",
    "en-oewn-11518603-n-thrust": "a force moving something along also fits",
    "en-oewn-08244837-n-fellowship": "overlapping descriptions of an association",
    "en-oewn-13798938-n-myriad": "multiple descriptions of a large number",
    "en-oewn-01311041-v-replace": "both alternatives describe putting things in order",
    "en-oewn-13991755-n-unemployment": "the definition repeats the word stem",
    "en-oewn-08540894-n-heart": "radio coverage and petroleum storage are implausible",
    "en-oewn-07963437-n-enemy": "living and dead people give away the answer",
    "en-oewn-04159023-n-screen": "glove thumb is implausible",
    "en-oewn-01384203-v-muster": "oyster gathering is implausible",
    "en-oewn-02400142-v-cover": "grammar cue and overlapping protection meanings",
    "en-oewn-05925922-n-reaction": "two alternatives describe fanciful ideas",
    "en-oewn-00332776-n-motion": "public ownership is implausible",
}


def controls(pack):
    originals = {i["word"]: i for i in pack["items"]}
    rows = []
    for band in packs.BANDS[:5]:
        for pos in ("noun", "verb"):
            item = next((i for i in originals.values() if (i["band"], i["pos"]) == (band, pos)), None)
            if item:
                rows.append({**item, "origin": "authored", "draft": True})
    for word, paraphrase in (("eager", "strongly wanting to do something"),
                             ("narrow", "having little space from side to side")):
        item = originals[word]
        rows.append({**item, "origin": "flaw", "draft": True, "id": "control-" + word,
                     "distractors": [paraphrase, item["distractors"][1]]})
    rows.append(dict(word="light", id="control-light", pos="adjective", sense="01189951-a",
                     context="The bag was light.", hint="Consider lifting the bag.",
                     meaning="having little weight", draft=True, origin="flaw",
                     distractors=["having a pale colour", "having a rough surface"]))
    return rows
