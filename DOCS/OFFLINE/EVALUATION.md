# Offline vocabulary generation • first evaluation

**Decision on 2026-12-27 — hold all 50 drafts.** The offline process works. It still offers multiple defensible meanings for some words. The scored English pack remains at 40 authored questions. There is no automatic promotion path.

[Task order 04](../TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md) · [Frozen drafts with keys](drafts.json) · [Review record and option counts](REVIEW.md) · [Run the study](STUDY.md)

## What failed

An **AI editorial screen** after generation flagged 18 of 50 drafts for specific concerns. That is a lower bound on potential issues in this sample. The other 32 still need review. No independent reviewer or learner contributed to this result. The generator runs locally without an AI model.

| Draft | Observation | Consequence |
|---|---|---|
| population | In “the population seemed to be well fed and clothed”, both people inhabiting a territory or state and people living in a nation or country fit. | A learner can understand the word and still get marked wrong. |
| replace | Two alternatives both describe arranging objects in order. | The learner could eliminate both without knowing the word. |
| heart | In “the heart of the struggle”, the alternatives concern radio coverage and petroleum storage. | A shared category such as area can be too broad to produce plausible confusions. |
| unemployment | The key contains “unemployed”. | The current check misses some related forms. |
| top | The options contrast the upper, lower and front sides of a desk. | This is a promising contrast for review. Its appeal to learners remains unknown. |

A second warning came from a shortcut. Picking the option with the middle character count gave the key on **19 of 38** drafts with distinct lengths. The other 12 had ties. This exploratory check suggests testing whether choosing alternatives close in length to the key makes the key predictable. Learner behavior is unknown.

**AI suggestion for the next trial**  Start with a specific difference such as direction, dimension or timing. Have an editor verify the difference for each alternative. Test whether choosing three options of similar length as a group reduces the shortcut. Preserve this batch as a baseline. Use fresh headwords for the next evaluation.

## What was measured

The [English adapter](../../vocabulary_machine/english.py) uses OEWN 2026 core and [Google Books ranks via Norvig](../FREQUENCY_DATA.md). It excludes pilot headwords and fixture targets. The first byte of the SHA-256 of each lowercase headword determines the partition. Values below 128 are held out. Definitions and related senses may occur in both partitions. This split tests new headwords only.

During development, a shared dictionary parent alone produced near duplicates. For example, the options for *frame* included a framework supporting a picture and a framework in which a picture is mounted. I added wording checks and a requirement for a shared content word and distinguishing terms before inspecting the held-out batch.

**Tested prototype, proposed rules.** Version `siblings-1` samples ranked nouns and verbs with examples. It takes one sense, its first definition and an example containing the exact headword. Alternatives share a direct dictionary parent and part of speech. All three pairs undergo checks for shared lemmas, broader or narrower senses, related meanings, duplicate wording and overlap. The adapter also checks sentence length, word repetition, article or gerund form, word ranks and length differences. These English heuristics miss paraphrases, some grammatical differences and unclear context. Adjectives and adverbs need other grouping rules.

The draft records each candidate sense, shared parent, common terms and contrasting terms. These are proposed reasons for confusion and possible distinctions. They provide no guarantee that an alternative is false. The 18 editorial holds are separate from the automatic checks and remain attached to those item IDs. A new context or new options for a held sense require fresh review.

**Held-out batch**  Python 3.12.7 on Windows, seed 42, ten drafts per band, version `en-draft-siblings-1-42-10-eval`. The [study guide](STUDY.md) has the commands. The frozen JSON fingerprint using the study's sorted serialization is `52b1263030e01eef76a9c1a1fada2b2a27536e2290eb1aa8e1ac668d8f342065`.

| Measure | Result |
|---|---:|
| Headword and sense attempts before reaching the band quotas | 1,423 |
| Skipped attempts | 1,373 |
| Generated | 50 |
| Nouns / verbs | 44 / 6 |
| Independently reviewed / revised / accepted for scoring | 0 / 0 / 0 |
| Learner attempts | 0 |

The [review record](REVIEW.md) breaks attempts, skips, drafts, review status, editorial holds and option counts down by band and part of speech. All groups have zero revisions and acceptances. Attempts may revisit a word with another sense. The yield applies to this sampling process, not the whole dictionary.

| Skip reason | Attempts |
|---|---:|
| Definition outside the wording or rank limits | 748 |
| No plain example using this headword | 332 |
| Too few qualifying alternatives | 146 |
| Weak context | 117 |
| Wording clue | 29 |
| Repeated sense | 1 |

## Automated evidence

Eight tests passed with Python's unittest runner. The integration tests blocked Python socket connection, name resolution and datagram sends. They used temporary profiles, simulated keyboard input in plain mode and the JSON start and submit commands. They did not exercise the mouse interface. Two identical generation runs reproduced the drafts, skipped attempts, reasons and blind packets. The stored snapshot and report matched.

| Case | Observed |
|---|---|
| Eager / strongly wanting to do something | Blocked for meaning overlap |
| Eager / duty and narrow / length | Passed the wording check for possible review |
| Light bag alone / lifting with one finger | Weak context blocked / longer example passed context check |
| Bridge / animal | Blocked for unrelated senses |
| Shared sense, another sense of bridge, parent sense, different part of speech | Blocked by the corresponding dictionary checks |
| Case, spaces and punctuation only | Duplicate blocked |
| Missing example or too few alternatives | Skipped |
| Scoring across six permutations of 50 drafts | 300 layouts and 1,200 response checks passed, including Not sure |
| Public questions and blind packets | No key, hint or private sense metadata |
| Altered blind prompt, disagreement, missed control or incomplete review | Rejected altered prompt, held disputed item, blocked pilot for missed controls or incomplete reviews |

The three deliberately flawed controls were injected into the review packets. Tested separately, zero of three cleared both automated wording and context checks. *Eager* triggered overlap, *narrow* a length cue and *light* weak context. The length cue alone does not establish semantic equivalence. In a synthetic test one simulated reviewer missed all three and the pilot stayed closed.

**Pending human evidence.** The two packets each contain 50 drafts, five sampled rejected candidates, eight authored comparisons and three flawed controls. No reviewer judgments exist yet. Control detection, disagreement, usable rejected items, unresolved ambiguity rates and distractor appeal are unmeasured. Zero selections with zero opportunities say nothing about a distractor. Keep all questions ungraded until independent review, learner evidence and the [release conditions](../TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md#completion-criteria) are satisfied.

## Attribution

The adapter selects definitions and plain examples from [Open English Wordnet 2026 core](../../DATA/dictionaries/oewn/2026/DATASET.md) by the Open English Wordnet team, derived from Princeton University WordNet, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the [underlying notice](../../DATA/dictionaries/oewn/2026/WNDB_License.txt) with any distributed copies. The archive hash and release links are in the dataset record. Drafts retain selected text, member names and sense IDs. They omit the other entries, examples and dictionary links. Lattice supplies the groupings, hints, checks, ranks and review metadata. The authored comparisons and deliberately flawed controls are separate material.
