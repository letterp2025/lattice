# Task order: METHOD-JUST-CREATE-IT-ONE-BY-ONE

**Status: In progress.** The static reference bank and Learn today method are implemented. The coverage report shows Explain/reference data for all 136,018 OEWN word/POS records, but 1,041 records (0.7653%) have a structurally complete multiple-choice set. The remaining 134,977 (99.2347%) still need choices. Batch 0001 added 1,000 distinct words with prepared choices and hints. Author in batches of 1,000 and refresh the [coverage report](../OFFLINE/METHOD-JUST-CREATE-IT-ONE-BY-ONE_COVERAGE.md) after each batch.

## Goal

Build **METHOD-JUST-CREATE-IT-ONE-BY-ONE** as Lattice's own predefined multiple-choice test for every word in the selected Open English Wordnet (OEWN) release. Read the source word by word and create a finished multiple-choice item for each one: one defensible correct meaning and two plausible, unambiguous incorrect meanings. Keep it inside the existing **Lattice → English → Vocabulary → Learn today** flow. Every question must be ready before a learner takes the test; the running app samples finished items and does not create their questions with AI.

This is close to the existing **Saved question bank** in how a learner takes it: Lattice samples completed question items. The difference is the scope and the authoring commitment: the Saved question bank has 40 items; this method must have a finished multiple-choice item for every OEWN word/POS record in the chosen release. Explain-only reference data does not count toward the coverage target. Do not treat dictionary example cards or runtime question assembly as completion of this method. Do not claim coverage of every word in English; the coverage target is the full OEWN release.

> We will read each word one by one and then create a test for each of them.

## OEWN shape in Lattice

The accepted local source is the OEWN 2026 core archive documented in [`DATASET.md`](../../DATA/dictionaries/oewn/2026/DATASET.md).

| Property | Current local source |
|---|---|
| Archive | `english-wordnet-2026-json.zip` |
| Compressed size | 9,392,609 bytes, about 9.4 MB |
| Contents | 81 JSON files under `src/yaml/` (the files are JSON despite the folder name) |
| Expanded JSON size | 46,885,778 bytes, about 46.9 MB |
| Upstream release counts | 136,018 words and 107,535 synsets, using OEWN's counting rules |
| Main record shape | Lexical entries connect headwords to parts of speech, senses, and synset IDs. Synset records group related word senses and contain members, definitions, and sometimes examples. |

The source separates a word spelling from its senses. A headword may have multiple parts of speech or meanings, and a synset may contain multiple related words. The method must choose and record a clear learning-item identity; do not silently treat a spelling as one unambiguous meaning.

The app currently reads synset JSON files from the ZIP for dictionary lookup and practice. Keep the downloaded archive unchanged. Record any derived index separately with its source archive hash, generation rules, and fields retained or omitted.

## Current frequency bands and the coverage question

The English ranks are a separate source from OEWN. [`FREQUENCY_DATA.md`](../FREQUENCY_DATA.md) records the current Google Books/Norvig token list and rules:

| Band | Current rank positions |
|---|---:|
| 1 | 1–1,000 |
| 2 | 1,001–2,000 |
| 3 | 2,001–3,000 |
| 4 | 3,001–5,000 |
| 5 | 5,001 onward in the ranked list |
| Unranked | No matching token in the list |

Band 5 is not currently a catch-all for every OEWN word. A word with no matching rank remains unranked. The rank source has 97,565 rows, while OEWN reports 136,018 words under a different counting rule; those totals cannot be compared as if they were already the same kind of item.

**Required audit question:** Does the current band grouping assign every OEWN lexical item to a band? Produce measured counts and explain every unmatched or excluded case. Do not infer full coverage from the existence of Band 5.

## Creator requirement: every word must have a predefined test and be reachable

> all BAND grouping should find a way to support all the words. I want the user to reach all of the words if the word is no where associated to a band it might lead to unreachable

Treat complete authorship and reachability as requirements, not hoped-for side effects of the frequency audit. The authored question inventory must include every OEWN word under the release's counting rule. The union of the method's selectable frequency groups must include every authored item. A missing frequency rank must never make a word disappear, remain questionless, or become unreachable.

Keep frequency meaning honest: do not silently label an unranked word as a low-frequency word. If no defensible rank mapping exists, assign its finished question to an explicit selectable group such as **Unranked** or another clearly named coverage group. The **All bands** or equivalent full-coverage selection must include ranked and unranked items. If OEWN lacks suitable prompt material, inspect the word's senses and author original supporting wording so the word still gets a finished question; record source and review status rather than silently dropping it.

## Work order

1. **Create the complete source inventory.** Enumerate every OEWN word according to the release's counting rule. Keep the exact source identity, headword, part of speech, available sense IDs, and dictionary references in a manifest. Handle homographs, variants, and multiword entries explicitly so none vanish through deduplication.
2. **Resolve the frequency-band membership for every inventory item.** Match items against the current rank source and count each band. Assign unmatched words to an explicit, selectable coverage group or another documented fallback. Verify that **All bands** includes every inventory word. Never leave a word outside the bands just because it has no rank.
3. **Build the authoring coverage check before writing question batches.** Create a repeatable checker that compares the complete OEWN manifest with every predefined dataset or batch written so far. Keep a per-word ledger internally so the check can find missing, duplicate, drafted, reviewed, finished, and blocked items. Use this checker after each authoring batch and before continuing, not only at final release.
4. **Read and author one word at a time.** For each inventory word, inspect its OEWN senses and create a complete predefined multiple-choice question tied to the selected target meaning. Record its source sense, part of speech, intended meaning, prompt/context, hint, two distractors, frequency assignment, and provenance. Update the ledger so work can resume without skipping words. The existing first pass supplies a static Explain/reference item for every word; those rows are source material for authoring and do not count as multiple-choice coverage.
5. **Finish the answer choices and review each item.** Each Multiple choice item needs one defensible correct meaning and two plausible but clearly wrong meanings. Use the safeguards and ambiguity checks from the [offline question generation task](TASK-ORDER_OFFLINE_QUESTION_GENERATION.md). Do not mark an item finished while it lacks a safe choice set. Keep an Explain response option where supported; do not treat self-rating as automated semantic grading. Grading is outside this order.
6. **Build and integrate the complete predefined bank.** Package finished items as versioned Lattice data. Add the new method to Learn today so a learner can select frequency bands and take a test from the finished bank. The app must not build missing questions during a session or silently skip items.
7. **Report coverage and keep it current.** Publish a reproducible summary of total source words, finished questions, remaining count and percentage, counts by band/coverage group, and blocked items. Update [`QUESTION_METHODS.md`](../QUESTION_METHODS.md) to distinguish this exhaustive predefined method from the 40-item Saved question bank, Matched meaning builder, and Dictionary example cards.

## Required coverage report view

The normal report must be concise enough to use after every authoring batch. It must show:

- source inventory total
- structurally complete multiple-choice count and percentage, plus the count with explicit review metadata
- remaining multiple-choice count and percentage to 100% coverage
- counts and remaining percentage for each frequency band or coverage group
- Explain/reference data count shown separately and excluded from the multiple-choice coverage percentage
- blocked, duplicate, draft-only, invalid, and missing multiple-choice counts
- the next batch or word range to author
- whether the exact internal manifest agrees with the displayed totals

The full per-word ledger is required for the checker's exact comparison, but do not dump all OEWN words into every report or chat update. Keep the ledger available for targeted lookup when a word is questioned. The checker can establish source mapping and choice structure; it cannot establish plausible, unambiguous distractors. Count a word as complete only after its multiple-choice item has one defensible key, two plausible and unambiguous distractors, and a recorded review. Explain-only data, drafts, duplicates, and blocked items do not count. The completion threshold is 100% of the defined OEWN inventory covered, with zero missing or blocked words.

## Design boundaries

- Use OEWN for lexical entries, senses, definitions, and examples; use the frequency source only for ranking and bands. Preserve each source's attribution and licence.
- Keep English-specific dictionary and frequency logic in the English data adapter so the general Lattice learning flow can support other languages.
- Keep the finished predefined questions separate from dictionary storage and frequency grouping, while retaining links to the OEWN source entries used to author them.
- Do not describe dictionary availability as validated question quality. OEWN definitions and examples may be specialist, incomplete, or unsuitable as learner prompts.
- Do not call a method fully covering the release unless every OEWN word has a finished predefined question and the report accounts for every item under the release's counting rule.
- Do not add a new proficiency or vocabulary-level grade in this task.

## Acceptance criteria

- [x] A reproducible structural report accounts for every OEWN word and shows whether it has a complete multiple-choice item. Explain-only data is reported separately. The report does not claim semantic review.
- [ ] Every OEWN word/POS record has at least one reviewed, finished multiple-choice item tied to an explicit OEWN sense.
- [x] Every item is assigned to a selectable band or named coverage group; the full-coverage selection reaches every word, including unranked words.
- [ ] The authoring manifest records source identity, question state, band, review state, and any exception. Work can resume without losing its place or silently skipping a word.
- [x] The structural coverage checker is implemented and used. Its concise report shows multiple-choice coverage, percent remaining, per-band/group progress, and missing, duplicate, draft-only, invalid, or blocked counts. It reports Explain/reference data separately and does not count it toward coverage. The per-word review ledger remains unfinished.
- [ ] Every Multiple choice item has one defensible answer and two plausible, unambiguous distractors; no unfinished item is presented as complete. All-word multiple-choice coverage is 1,041/136,018.
- [ ] The method samples only predefined, versioned multiple-choice items for every OEWN word in Learn today and records method and data versions in results. The current app can sample all-word Explain/reference items and the 1,041 structurally complete multiple-choice items; the all-word multiple-choice data set is incomplete.
- [x] Human and JSON Learn today flows for this method are implemented and automated checks cover source mapping, band assignment, item structure, selection and result records. These checks do not validate all-word multiple-choice coverage or semantic item quality.
- [x] `QUESTION_METHODS.md` names the method and states its current limitations and coverage accurately.
