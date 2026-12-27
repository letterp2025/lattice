# Testing vocabulary questions with one clear distinction

**2026-12-27 · Proposed method, automated checks passed, human evaluation pending.** Use these questions for independent review. The scored English test still uses its original 40 items.

[First experiment](../EVALUATION.md) · [Frozen contrast batch with keys](drafts.json) · [Review record](REVIEW.md) · [Run the study](../STUDY.md) · [Task order 04](../../TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md)

## What changed

The first generator found words that share a dictionary category. It could still offer two definitions of *population* that fit the same sentence. This experiment starts with a distinction a learner might confuse. Each option has to serve as the key for a different word in the same group.

Consider “The school rules **permit** students to wear hats outdoors.” The question asks what the rules say about the action.

| Meaning shown in the study | Word for which it is the key | What a mix-up would mean |
|---|---|---|
| to allow an action to take place | permit | Students may wear hats. |
| to ban an action from taking place | prohibit | Students must leave their hats off. |
| to make an action compulsory | require | Students must wear hats. |

All three words could occur in a sentence about school rules. Only the first choice expresses permission. A learner might confuse permission and obligation. The pilot needs to establish whether that actually happens.

**Trade-off.** The [English library](../../../vocabulary_machine/packs/en-contrasts.json) contains AI-authored contexts, hints, short meanings and the specific differences between senses. The [offline generator](../../../vocabulary_machine/contrasts.py) verifies sense membership and relationships against OEWN, forms sets of three, checks all directions and samples complete groups across the frequency bands. It needs no running AI or network. Coverage depends on preparing more groups. An arbitrary OEWN entry cannot yet become a reliable question on its own.

## Experiments

| Method | Middle-length option correct when lengths differed | Interpretation |
|---|---:|---|
| Original dictionary siblings, first 50 drafts | 19/38 | A possible length clue in the first sample. |
| Each eligible contrast word gets its two closest alternatives by character count | 18/52 | Close to one third on this inventory, with no guarantee for another inventory. |
| Same three meanings rotated across three words, seed 42 | 15/45 | Exactly one third by construction. The remaining 15 questions had ties. |

For the middle row, the test chooses the eligible pair minimizing the sum of the two absolute differences from the key length. Ties use library order. This covers 80 eligible words. The rows use different inventories or sampling rules, so these numbers cannot establish a change in learner accuracy.

**Why the rotation works.** For the same three meanings, a rule that always picks the middle-length option will pick the same meaning three times. Each of the three meanings is the key once. The same argument covers any rule using only the unordered choice texts. This property applies to complete groups with equal exposure. A single respondent's sample, a filtered band or a partially completed study may differ. A rule that reads the headword or context can still exploit clues.

### Repeated sampling

The [tests](../../../tests/test_contrasts.py) ran seeds 0 through 99 against the final catalog. Every run returned 60 different headwords, 12 per band, across 20 complete groups. The runs produced 98 distinct headword sets and used 79 distinct headwords in total. These runs reuse the same material. They test sampling stability.

| Middle-length key count / eligible questions | Batches |
|---|---:|
| 12/36 | 1 |
| 13/39 | 10 |
| 14/42 | 41 |
| 15/45 | 41 |
| 16/48 | 7 |

Across all 44 eligible three-word combinations, every target was checked in all six answer orders. All 3,168 scoring checks passed, including both alternatives and **Not sure**. Public questions contained no hidden sense, evidence, hint or key. The 15-test suite also exercised the frozen baseline, both review slots, synthetic pilot visits and scoring isolation.

### What the checks missed or rejected

- The first draft of *afternoon* contained “after noon”. The early check also missed *kneel* beside “knees”. The revised check detects split words and close spellings. It still cannot establish meaning.
- An early hint referred to the numbers in the arithmetic questions. Some options alone repeated “numbers”. Revised hints now undergo the same uneven word overlap check as contexts.
- A short substring rule flagged *car* in “carries”. The current substring rule starts at four letters. False positives and missed word families remain possible.
- The time-of-day definitions passed the mechanical checks after editing, but “between midday and dusk” can extend into evening. An AI editorial hold excludes the whole group. The frozen first batch used *ear* in another sense, so that headword was removed before the final comparison.
- The rules excluded *yesterday* and *tomorrow* because the wording differs by very little. That could be a useful contrast lost to an overly strict rule. The rejected sample includes this case for human review.

The three development groups had nine words. A separate challenge added seven new topics after the initial rules were written. Five topics passed, covering rules, time order, curvature, word parts and map readings. Line directions failed because “page” appeared unevenly. Schedules failed on forms such as *weekly* and “week”. These topics are now included in the final catalog. Development included edits after inspection, so this is an engineering comparison. All final evaluation headwords are distinct from the development words, the original 40 and the first 50 drafts.

### Final inventory and decisions

| Selection step | Counts |
|---|---|
| Evaluation library | 94 targets across 28 topics |
| Three-word combinations | 58 considered, 44 eligible |
| Excluded combinations | 9 headword clues, 3 overlapping values, 1 uneven wording clue, 1 editorial hold |
| Target selection at seed 42 | 14 without an eligible group, 20 omitted by sampling, 60 selected |
| Selected parts of speech | 27 nouns, 24 verbs, 9 adjectives, 0 adverbs |
| Independent reviews, learner attempts and scored releases | 0 each |

The [review record](REVIEW.md) preserves counts by band, part of speech and option. Each reviewer receives 60 candidates, five rejected examples, eight authored comparisons and three deliberately ambiguous controls. Counts at zero are pending evidence. The two reviewers can encounter repeated option sets. They should judge each sentence independently and mark every defensible meaning.

One disputed question holds its entire group out of the learner pilot. The pilot offers at most one member of a group to each learner and keeps that assignment on subsequent visits. For a new participant it favors members with fewer unhinted first attempts. With one question per group per person, **at least 60 independent learners per group** would be needed for the proposed 20 unhinted first attempts on each of its three questions. Hints and incomplete participation increase that number.

**Proposed next decision.** Prioritize the independent review before extending coverage. Keep the group's key hidden until both initial responses are in. Investigate disputed options, unused distractors and explanations that defend another choice. Even three perfectly balanced options could be too easy, too technical or ambiguous. No generated question qualifies for scored use yet.

## Reproduction and attribution

Use the [study commands](../STUDY.md) with `--method contrasts --seed 42 --per-band 12`. The tested environment was Python 3.12.7 on Windows. The adapter uses rule version `contrast-2`, library `en-contrasts-2`, [Google Books ranks via Norvig](../../FREQUENCY_DATA.md) and [OEWN 2026 core](../../../DATA/dictionaries/oewn/2026/DATASET.md). The study's sorted JSON fingerprint for the frozen batch is `36e441fdd2a81fcca351fe671fa68d828227e04b2775d1b2f7090c2ccbb71ad0`.

Sense references are from the Open English Wordnet team, derived from Princeton University WordNet, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the [underlying licence notice](../../../DATA/dictionaries/oewn/2026/WNDB_License.txt) with copies. The library supplies its own examples and meaning phrases. The study keeps the selected OEWN sense identifiers and ranks without copying the entire dictionary record.
