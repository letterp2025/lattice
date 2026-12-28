# Task order: METHOD-JUST-CREATE-IT-ONE-BY-ONE

**Status: Complete — rejected.** The task to author a fixed multiple-choice item for every OEWN entry is closed. The creator rejected that direction because the quality of a large batch of generated questions is questionable. Do not continue expanding the static question bank.

## Outcome

The existing order correctly established OEWN as a local source of English words, parts of speech, senses and definitions. It also produced a structural coverage checker. It incorrectly treated a complete static question for every dictionary entry as the learning goal.

The 1,000-item batch from commit `c8c4388` was removed from the active data. The bank is back to the 41 earlier multiple-choice items. Those 41 are existing data, not evidence that the proposed every-word approach is accepted or quality-validated. Structural coverage remains useful for auditing prepared material, but percentage of all OEWN entries is not the success measure for the next method.

## OEWN reference shape

The retained local source is the OEWN 2026 core archive documented in [`DATASET.md`](../../DATA/dictionaries/oewn/2026/DATASET.md).

| Property | Local source |
|---|---|
| Archive | `english-wordnet-2026-json.zip` |
| Compressed size | 9,392,609 bytes |
| Contents | 81 JSON files under `src/yaml/` |
| Expanded JSON size | 46,885,778 bytes |
| Release counts | 136,018 words and 107,535 synsets under OEWN's counting rules |
| Record shape | Lexical entries connect spellings and parts of speech to senses and synset IDs. Synsets contain related words, definitions and sometimes examples. |

OEWN is a dictionary reference. It does not decide which words should be taught next, whether a sense is useful to a particular learner, or whether generated choices make a fair question.

## Decision

The next direction is recorded in [`TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md`](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md). Lattice should use AI during learning to help select useful words and build questions as the learner progresses. The work must first define what makes a word useful for a learner and how learner progress changes the next selection.

The question set is built along the learning path. It is not an advance commitment to write one question for every dictionary entry. Frequency can inform word selection, alongside the learner's interests, encountered language, demonstrated knowledge and review needs.

## Closed acceptance criteria

- [x] The static every-OEWN-entry multiple-choice direction is explicitly rejected and closed.
- [x] The 1,000-question batch has been removed from active question data.
- [x] OEWN remains documented as source data for words, senses and definitions.
- [x] The next task order records the AI-assisted learning direction and focuses on choosing useful words during learner progress.
- [x] Existing question-bank and dictionary behavior remains documented as current implementation until the follow-up task is implemented.
