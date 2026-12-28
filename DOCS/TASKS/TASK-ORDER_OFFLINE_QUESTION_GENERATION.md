# Task order 04 • Generate vocabulary questions offline and evaluate distractors

**Status, 2026-12-28**  Matched questions are available in the main app through **Learn today** with the **Generated** source. Automated checks covered 100 generated batches. Independent blind review and real learner evidence are pending before selected questions are moved into the scored assessment pack. The [study procedure](../OFFLINE/STUDY.md) covers question review, learner evidence and group pauses.

**First experiment, tested 2026-12-27.** The [first evaluation](../OFFLINE/EVALUATION.md) found concerns in 18 of 50 drafts. All 50 remain ungraded pending independent reviewers and learner evidence.

**Second experiment, tested 2026-12-27.** The [contrast method](../OFFLINE/CONTRASTS/EVALUATION.md) produced 60 drafts per batch across 100 seeds. Rotating each meaning through the key removed the length advantage across complete groups. Semantic quality still requires independent review and learner evidence. The [new review record](../OFFLINE/CONTRASTS/REVIEW.md) remains separate from the first batch.

**Third experiment, tested 2026-12-28.** The [new review record](../OFFLINE/MATCHED/REVIEW.md) separates words revised from the previous inventory and newly added words. The review command collects all defensible meanings before the key is shown. An alternative defended by a learner or a reported wording clue pauses the group. The proposed evidence threshold only identifies items for manual inspection.

**Accepted direction**  Lattice must be able to generate, present and score Choose questions locally without an AI model, API key or network connection. An external agent can still use the [JSON interface](../CLI_PROTOCOL.md).

> "The difficult part is generating convincing, unambiguous incorrect answers." should be carefully tested if our solution is working properly

## Goal

A learner who knows the intended meaning should find exactly one defensible answer. A learner who confuses two related ideas should find the corresponding wrong option plausible. A second defensible answer disqualifies the entire question, even if most people chose the key.

The [existing loader](../../vocabulary_machine/packs.py) checks for three distinct strings. Two different strings can express the same meaning. This order covers both generating candidates and finding out how often the selection rules get that distinction wrong.

## Proposed implementation

1. Build an offline generator for the English pack using the [OEWN archive](../../DATA/dictionaries/oewn/2026/DATASET.md) and [frequency ranks](../FREQUENCY_DATA.md). Keep English-specific processing in the adapter. Use a fixed seed and record source versions, rule version and seed so a failure can be reproduced.
2. Choose a headword, part of speech and specific sense. Require a reference meaning, an example that uses that sense and a hint that leaves the answer to the learner. Skip missing or ambiguous material. Preserve attribution for all derived text.
3. Gather candidate meanings with the same part of speech and comparable grammatical form, reading difficulty and topic. Prefer a concrete point of confusion, such as width versus length. Record why each candidate might attract a learner and which feature makes it wrong.
4. Exclude the target's synonym group, its other senses for this pilot, normalized duplicates and options that repeat the answer. Flag close paraphrases, broader or narrower meanings, overlap between wrong answers, and giveaways in wording or length for review. Absence of a dictionary link cannot establish that two meanings differ.
5. Keep one key and two distractors. If two suitable distractors cannot be found, skip the item and log the reason. Keep **Not sure** separate. Never fill a gap with a random definition.
6. Write drafts and review evidence separately from the [40 pilot items](../../vocabulary_machine/packs/en.json). Only approved versions may enter a scored pack. Use the existing [pack format](../CLI_PROTOCOL.md#additional-languages) with stable item IDs, a new pack version and traceable sense IDs. Preserve previous results and keep daily dictionary practice separate.

## Proposed test plan

### 1. Automated checks

Build a fixed collection of known-good and deliberately flawed examples before tuning the rules. Reserve a second set of headwords for evaluation after tuning. Record whether each example was accepted, flagged or skipped and why.

| Case | Expected treatment |
|---|---|
| *Eager* with “keen to do something” and “strongly wanting to do something” | Block the item. Both options convey the intended desire. |
| *Eager* with “ready to do something out of duty” | Candidate for review. Duty can explain readiness without implying desire. |
| *Narrow lane* with “having little length” | Candidate for review. Both meanings concern dimensions, but only width defines narrow here. |
| *Light* in “The bag was light” with both weight and colour options | Hold for clearer context. “She could lift the light bag with one finger” gives stronger evidence for weight. |
| *Bridge* with an unrelated animal definition | Reject the distractor even though both are nouns. |
| Repeated options differing only in case, spaces or punctuation, missing example, or too few viable choices | Reject or skip with a specific reason. |

Exercise every ordering of the three meanings. Verify that exactly one choice scores as correct, both distractors score as incorrect and **Not sure** remains separate. Check that hints and answer keys stay out of public JSON. Run generation and the human and JSON test flows with network access disabled. Confirm that the same inputs reproduce the candidate set, skipped items and rejection reasons.

### 2. Blind meaning review

**AI suggestion for the pilot**  Sample 50 fresh drafts across all five bands, aiming for ten per band. Cover different parts of speech and words with multiple senses. Report any shortfall. Mix in existing authored questions and deliberately flawed examples without revealing their origin. Keep these controls out of learner scoring.

- Have two reviewers independently see the sentence and shuffled choices without the key or hint. Ask each to mark **every** defensible answer, including none, and explain why each remaining option is tempting and wrong.
- Reveal the intended sense and hint afterwards. Both reviewers must independently select only the intended key and find a plausible confusion for each distractor. If either reviewer finds ambiguity, an obvious giveaway or an implausible option, hold the item for revision and repeat blind review.
- Review a sample of rejected drafts too. Record usable questions lost to overly strict rules. Keep the initial findings separate from results after edits so manual corrections cannot hide generator failures.

### 3. Learner pilot

Use a separate, ungraded pilot with reviewed drafts. Randomize answer order. Compare generated and authored items of similar frequency and part of speech. Count human first attempts without hints separately from repeats, hint openings and automated responses.

**AI suggestion for the first trial**  Aim for 20 independent, unhinted first attempts per item. This pilot target needs evaluation. Treat smaller samples as preliminary. For each distractor, look for a learner who can describe the intended confusion. If that evidence is missing, investigate with additional learners or revise the option.

For each option, report the number choosing it and the total opportunities. Ask a sample of learners why they chose it and whether another answer also fit. Flag options nobody selects, choices driven by grammar or length, and alternatives defended by learners who can explain the target sense. A popular wrong answer can signal ambiguity. An unused one may reflect an easy word or too little evidence. Investigate both before drawing conclusions.

## Completion criteria

- [x] Deliver the generator, reproducible checks, draft pack, review record and an evaluation report under `DOCS/`. Keep raw learner responses and personal data out of the public repository.
- [ ] Report attempted, skipped, reviewed, revised and accepted counts by band and part of speech. Show how many flawed controls slipped through, reviewer disagreements, unresolved ambiguities, and selection counts for each distractor. Record versions, seed, commands and representative failures.
- [x] Block release if the review process misses any deliberately ambiguous control, scoring changes with option order, or an offline workflow requires AI or network access.
- [ ] Admit only items with completed review, learner evidence and no unresolved ambiguity or plausibility concerns. Record insufficient evidence as pending. Recheck revised items and add confirmed failures to the regression cases.
- [x] Keep the existing assessment available if the pilot fails. Document the findings even if no generated items qualify. This task evaluates questions. User-level grading remains halted. See the [historical grading proposal](../VOCABULARY_LEVEL_TEST_PLAN.md#halted-grading-proposal).
