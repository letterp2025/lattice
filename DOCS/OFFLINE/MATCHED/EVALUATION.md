# Can the sentence give away the answer?

**2026-12-28 · Available in Learn today.** Selecting **Matched meaning builder** runs matched questions through the main app and saves item-level results in the profile. The learner can choose Multiple choice or Explain. Mechanical checks passed. Independent human judgments and learner responses are pending before any of these questions are added to the saved question bank.

[Run practice or start a question review](../STUDY.md) · [Frozen questions with keys](drafts.json) · [Initial review record](REVIEW.md) · [Previous question method](../CONTRASTS/EVALUATION.md) · [Task order 04](../../TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md)

## What the experiment changed

Cover the word in “The ducks can ___ across the pond.” Someone might select the water option from the sentence alone. In the revised set, all three targets use “Some animals can ___ faster than others.” Each sentence is grammatical. The three options describe travelling through water, moving through the air and taking steps. The learner sees one word in the blank.

The [English templates](../../../vocabulary_machine/packs/en-matched.json) supply one shared sentence per topic, five additional topics, wording changes and editorial holds. They build on the [previous library](../../../vocabulary_machine/packs/en-contrasts.json). These are AI-authored materials prepared in advance. The generator checks the sense IDs and relationships offline using OEWN. It cannot create a vetted question from an arbitrary dictionary entry.

The [generator](../../../vocabulary_machine/contrasts.py) hides the target in each completed draft, sorts the three choices and groups identical remaining sentences, parts of speech, hints and option texts. In each group, every meaning must be the intended answer exactly once. A change to one hint or sentence blocks the batch. This check also catches articles such as “a” versus “an” that could distinguish one sentence.

| Seed 42 comparison | Previous contrasts | Matched sentences |
|---|---:|---:|
| Drafts | 60 | 60 |
| Distinct prompts after hiding the word and ignoring choice order | 60 | 20 |
| Complete groups with identical masked prompts | 0 | 20 |
| Middle-length key when all three lengths differ | 15/45 | 15/45 |

A strategy that always chooses the same meaning from an identical masked prompt gets one of the three right across complete groups with equal exposure. This is a property of the question design. It says nothing about how many people actually guessed from the earlier sentences. Different exposure rates, the target spelling, background knowledge and the naturalness of each completed sentence still matter. Reviewers should check whether the shared sentence supports the intended sense and whether the other meanings really are plausible mistakes.

## Iterations and results

The first shared sentences left little room for variation. An intermediate inventory produced only two distinct word sets in 100 samples. The final version added match results, frequency, periods of time, project stages and ownership. It also reworded the calendar choices so that the overlap check could distinguish yesterday and tomorrow. An early ownership option used *rent*, which can describe either side of an agreement. The final option uses *donate*. These edits followed inspection. The revised inventory is an engineering experiment.

The parts of a day remain on hold because afternoon and evening can overlap. The moving-object group is on hold because pulling a box can also lift it. For a container, *depth* can be measured in a different direction from the one in the proposed definition. It was excluded. The [review packet](REVIEW.md) includes that rejected example for a second opinion.

| Check | Observed result |
|---|---|
| Evaluation inventory | 109 words across 33 topics |
| Combinations of three | 44 eligible, 9 headword clues, 8 editorial holds, 2 overlapping values |
| Eligibility by word | 96 with an eligible combination, 13 without one |
| Seed 42 selection | 60 selected, 36 viable words left out by sampling |
| Selected material | 51 revised words, 9 new words. 30 nouns, 21 verbs, 6 adjectives, 3 adverbs |
| Seeds 0 through 99 | 100 distinct word sets, each with 20 groups of three and 12 words in each of five frequency bands. All 96 eligible words appeared |
| Matched scoring checks | 44 combinations × 3 targets × 6 answer orders × 4 responses = 3,168 successful checks |
| Human reviews, observed learner attempts, releases | 0 each |

## What is usable now

The **Matched meaning builder** uses one question per group and supports both Multiple choice and Explain. Its result is saved under the active profile and reports responses from that run. It does not turn the result into a vocabulary-level grade. Each reviewer can work through a private worksheet in short sessions, with no need to edit JSON. For seed 42 each worksheet includes 60 drafts, five sampled rejects, eight authored comparisons and three deliberately flawed controls. Both blind worksheets must be complete and locked before either check sheet is issued.

The [pilot](../STUDY.md#ungraded-learner-pilot) prioritizes unseen items with fewer first attempts. A concern about a second defensible choice or a giveaway pauses the entire group for future visits. A missed ambiguous control blocks the pilot. Selection counts and inspection flags cannot establish the quality of a participant's explanation.

**Simulation only.** Assuming all eligible candidates and authored comparisons pass review, 68 items would need 1,360 unhinted first attempts to reach the proposed 20 per item. The [simulation](../../../tests/test_study.py) used ten items per person, seed 42, no hints, no repeat visits and no pauses. It reached the target after 137 simulated people, with 58 items at 20 attempts and ten at 21. This tests allocation. Actual recruitment depends on the reviews, hints, repeats and any concerns. No simulated responses are study evidence.

## Reproduction

Use the [study commands](../STUDY.md) with `--method matched --seed 42 --per-band 12`. The [sampling and scoring tests](../../../tests/test_contrasts.py) check both versions. The offline integration tests block network calls. A separate terminal test sends simulated mouse and keyboard events through prompt_toolkit. Windows asyncio uses a local socket pair internally during that test.

Tested with Python 3.12.7 on Windows, rules `matched-1`, library `en-matched-1` based on `en-contrasts-2`. The frozen batch fingerprint is `3507fd9edebfa73075199fa36cd0fff1a1f79ac4b1422c665cd2350a9b61bafb`.

Ranks come from [Google Books via Peter Norvig](../../FREQUENCY_DATA.md). Sense references come from [Open English Wordnet 2026 core](../../../DATA/dictionaries/oewn/2026/DATASET.md) by the Open English Wordnet team, derived from Princeton University WordNet, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the [underlying licence notice](../../../DATA/dictionaries/oewn/2026/WNDB_License.txt) with copies.
