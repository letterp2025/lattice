"""Experimental English contrasts. One curated dimension per group, no free-form fallback."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from random import Random

from . import english, packs, profile


RULES = "contrast-2"
LIBRARY = packs.ENGLISH.with_name("en-contrasts.json")
CREDIT = ("Lattice experimental English contexts, hints and contrasts, AI-authored offline study "
          "material. Sense references from Open English Wordnet 2026 core by the Open English "
          "Wordnet team, derived from Princeton University WordNet. CC BY 4.0 "
          "https://creativecommons.org/licenses/by/4.0/ https://en-word.net/ See WNDB_License.txt. "
          "Ranks from Google Books via Peter Norvig.")


def gives_away(word, text):
    tokens = english.tokens(text)
    if english.echoes(word, text) or (word.endswith("ly") and word[:-2] in tokens):
        return True
    if any(word == a + b for a, b in zip(tokens, tokens[1:])):
        return True
    return any((len(word) >= 4 and word in t) or
               (len(word) >= 5 and t.startswith(word[:-1])) for t in tokens)


def issue(db, group, triple):
    """The whole set must work in each direction, including the two alternatives."""
    if not group["hint"].strip() or not group["axis"].strip():
        return "missing distinction or hint"
    if group.get("hold"):
        return "editorial hold"
    options = [row["meaning"] for row in triple]
    for row in triple:
        word, sense = row["word"], row["sense"]
        if word not in db.get(sense, {}).get("members", []):
            return "unverified sense"
        if not row["rank"] or not english.content(row["value"]):
            return "missing rank or value"
        problem = english.context_issue(word, row["context"])
        if problem:
            return problem
        if any(gives_away(word, text) for text in [*options, group["hint"]]):
            return "headword cue"
        for text in (row["context"], group["hint"]):
            overlap = [english.content(text) & english.content(opt) for opt in options]
            if not overlap[0] == overlap[1] == overlap[2]:
                return "uneven wording cue"
    for a, b in combinations(triple, 2):
        problem = english.relation_issue(db, a["sense"], b["sense"])
        if problem:
            return problem
        # A shared frame is intentional. Check the distinguishing phrases separately.
        if english.wording(a["value"], b["value"]) in ("duplicate", "meaning overlap"):
            return "overlapping values"
    sizes = list(map(len, options))
    if max(sizes) > 1.5 * min(sizes):
        return "length cue"


def render(group, row, triple):
    others = [i for i in triple if i is not row]
    topic = group["topic"]
    return dict(id=f"contrast-{row['sense']}-{row['word']}", draft=True,
                word=row["word"], pos=row["pos"], rank=row["rank"], band=row["band"],
                sense=row["sense"], context=row["context"], hint=group["hint"],
                meaning=row["meaning"], distractors=[i["meaning"] for i in others],
                family=topic, axis=group["axis"], value=row["value"],
                evidence=[dict(sense=i["sense"], candidate=i["word"], contrast=i["value"],
                               key_feature=row["value"]) for i in others])


def catalog(db, ranks, evaluation, *, transfer_only=False):
    library = profile.read(LIBRARY)
    options, rejected, rows = {}, [], []
    seen = set()
    for group in library["groups"]:
        if group["partition"] not in ("development", "evaluation", "transfer"):
            raise ValueError("Unknown data partition.")
        if evaluation != (group["partition"] in {"evaluation", "transfer"}):
            continue
        if transfer_only and group["partition"] != "transfer":
            continue
        topic = group["topic"]
        if topic in options or group["frame"].count("{}") != 1:
            raise ValueError(f"Check topic or frame for {topic}.")
        pool = []
        for entry in group["entries"]:
            word = entry["word"]
            if word in seen:
                raise ValueError(f"Repeated contrast word {word}.")
            seen.add(word)
            rank = ranks.get(word)
            pool.append(dict(entry, pos=packs.POS[entry["sense"][-1]], rank=rank,
                             band=packs.band(rank), meaning=group["frame"].format(entry["value"])))
        rows.extend(pool)
        options[topic] = []
        for triple in combinations(pool, 3):
            reason = issue(db, group, triple)
            items = [render(group, row, triple) for row in triple]
            if reason:
                rejected.append((reason, items))
            else:
                options[topic].append(items)
    return library["version"], options, rejected, rows


def select(options, rng, per_band):
    """Choose at most one triple per topic. Maximize complete sets under the band caps."""
    groups = list(options.values())
    rng.shuffle(groups)
    choices = []
    for candidates in groups:
        candidates = rng.sample(candidates, len(candidates))
        choices.append([(items, tuple(int(i["band"]) - 1 for i in items)) for items in candidates])

    # Bound the search by what the remaining topics can still supply in each band.
    capacities = [(0,) * 5 for _ in range(len(groups) + 1)]
    for i in reversed(range(len(groups))):
        capacities[i] = tuple(capacities[i + 1][b] +
                              max((bands.count(b) for _, bands in choices[i]), default=0)
                              for b in range(5))

    @lru_cache(None)
    def fill(index, remaining):
        available = sum(min(a, b) for a, b in zip(remaining, capacities[index]))
        limit = min(len(groups) - index, available // 3)
        if limit == 0:
            return ()
        best = ()
        for items, bands in choices[index]:
            free = list(remaining)
            for band in bands:
                free[band] -= 1
            if min(free) < 0:
                continue
            result = (items,) + fill(index + 1, tuple(free))
            if len(result) > len(best):
                best = result
            if len(best) == limit:
                return best
        skip = fill(index + 1, remaining)
        return skip if len(skip) > len(best) else best

    selected = fill(0, (per_band,) * 5)
    fill.cache_clear()
    return [item for group in selected for item in group]


def generate(seed, per_band, evaluation=True, *, prepared=None):
    pack, ranks = packs.load()
    version, options, rejected, rows = prepared or catalog(dict(packs.synsets()), ranks, evaluation)
    rng = Random(seed)
    items = select(options, rng, per_band)
    rng.shuffle(items)
    selected = {i["word"] for i in items}
    viable = {i["word"] for groups in options.values() for triple in groups for i in triple}
    skipped = [[r["band"], r["pos"], r["word"], r["sense"],
                "sampling cap" if r["word"] in viable else "no eligible triple"]
               for r in rows if r["word"] not in selected]
    samples = {}
    for reason, triple in rng.sample(rejected, len(rejected)):
        for row in triple:
            if row["word"] not in selected:
                samples.setdefault(row["family"], dict(row, reason=reason, id="reject-" + row["id"]))
    partition = "evaluation" if evaluation else "development"
    return dict(language="en", version=f"{version}-{RULES}-{seed}-{per_band}-{partition}",
                seed=seed, rules=RULES, per_band=per_band, partition=partition, library=version,
                dictionary=pack["dictionary"], frequency=pack["frequency"], source=CREDIT,
                status="draft", items=items, skipped=skipped, rejected_sample=list(samples.values())[:5],
                rejected=dict(Counter(reason for reason, _ in rejected)))
