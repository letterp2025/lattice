# Vocabulary question methods

**Status** Current methods documented from the implementation. Learner-facing names updated. A general method plug-in interface is proposed below and is not implemented yet.

Lattice uses **method** for the way a session gets its prompts and meanings. The source field in saved records keeps an internal ID for compatibility. That ID is not the learner-facing label.

## Methods available now

| Learner-facing name | What Lattice does | Data and provenance | Answer and review support |
|---|---|---|---|
| **Saved question bank** | Samples complete items already in a language pack. Each item stores a word, context, meaning, hint and two distractors. | English pilot items live in [`en.json`](../vocabulary_machine/packs/en.json). Its provenance says the items are original pilot items with AI editorial review only. This is not evidence that AI generated the questions. | Choose or Explain. Explain can use scheduled reviews. Choose leaves review dates unchanged. |
| **METHOD-JUST-CREATE-IT-ONE-BY-ONE** | Samples the existing static OEWN reference bank, with 41 prepared multiple-choice items. The proposed expansion to a question for every dictionary entry is rejected. | [`en-oewn-predefined.jsonl.gz`](../vocabulary_machine/packs/en-oewn-predefined.jsonl.gz) contains 136,018 rows and records the OEWN archive SHA-256. Lattice selects the first listed OEWN sense with a definition and uses a source example when it contains that exact word. The 40 pilot items and one reviewed addition supply multiple-choice choices. The rest use OEWN meanings and a Lattice Explain prompt. | Explain for all 136,018 records. Multiple choice for the 41 items with choices. No scheduled reviews. The [coverage report](OFFLINE/METHOD-JUST-CREATE-IT-ONE-BY-ONE_COVERAGE.md) tracks structural choice readiness separately from reference-data presence. |
| **Matched meaning builder** | Builds a round from prepared groups. Each group has related meanings and one shared sentence pattern. The app selects one target per topic and assembles the question offline. | [`en-contrasts.json`](../vocabulary_machine/packs/en-contrasts.json) holds the earlier topic groups. [`en-matched.json`](../vocabulary_machine/packs/en-matched.json) holds shared contexts, hints and wording. The method record identifies this offline study material as AI-authored. Runtime question selection does not call AI. | Multiple choice or Explain. No scheduled reviews. Up to 20 questions, one per topic. A later round can select the same words again. |
| **Dictionary example cards** | Adds word, example and meaning cards to scheduled learning. It does not build multiple-choice distractors. | Reads the local OEWN 2026 archive and English ranks. OEWN senses provide definitions and examples. Some source text is unedited, so examples and meanings can contain specialist or adult vocabulary. | Explain with scheduled reviews. Previously introduced cards can return when due after the method is switched. |

The dictionary cards are a card-building path inside daily learning. They are not a third multiple-choice question builder. This distinction should stay visible in the settings text.

**Current status for METHOD-JUST-CREATE-IT-ONE-BY-ONE:** Explain/reference data exists for all 136,018 OEWN word/POS records, but that is not the completion metric. The goal is multiple-choice coverage: 41 of 136,018 records (0.0301%) currently have a structurally complete choice set, leaving 135,977 (99.9699%) without one. Explain-only data does not count as covered. The checker does not evaluate choice quality. Author review is recorded for one item; learner performance remains untested. The Explain prompts use the OEWN first listed sense with a definition, so other senses of a multi-sense word are not yet separately covered.

Rebuild the static data with `python -m vocabulary_machine.oewn_predefined`; refresh the compact coverage report with `python -m vocabulary_machine.oewn_coverage`.

## Proposed direction

The next vocabulary design has two complementary paths. **Dictionary-backed Explain exploration** uses local dictionary targets without AI. Learners explain a word, compare their response with the reference, and manually record the result. The TUI and CLI show explored and unexplored targets, counts, and percentages so a learner can work toward complete dictionary coverage. **Multiple choice** calls AI during each run to prepare questions for selected words and senses. Both paths are described in [`TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md`](TASKS/TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md). They are proposed and not implemented.

The long-term reusable question data should accept community contributions and work toward full coverage over time. Accepted shared-bank items will record who authored them and carry the official stable authoring method ID `community_authored`. This contribution path is planned, not implemented. The plan will define how these entries inform runtime AI multiple-choice generation. AI assistance will be recorded separately from contributor attribution. Learner exploration coverage and approved community-question coverage are separate measurements.

User-level grading is halted. Lattice may still show whether an individual multiple-choice answer was right or wrong and report what happened in a round. Do not turn those results into an overall vocabulary grade under the current direction. See the [assessment plan's halted grading proposal](VOCABULARY_LEVEL_TEST_PLAN.md#halted-grading-proposal).

## How the methods are selected

The learner enters **Lattice → English → Vocabulary**. The plan shows **Learn today** and the current answer format. Clicking **Answer format** opens Multiple choice or Explain, saves the preference in the profile, then returns to the plan. **Settings** also exposes the format alongside method, review and count options. The learner starts a round with **Learn today** and does not need a separate command for each method.

The source IDs `predefined`, `generated`, `dictionary` and `oewn_predefined` remain in profile settings and saved records so existing profiles and results keep working. The UI now calls them **Saved question bank**, **Matched meaning builder**, **Dictionary example cards** and **METHOD-JUST-CREATE-IT-ONE-BY-ONE**. Historical records can use their saved method ID. Records without enough evidence continue to display an unknown method.

## Code map

| File | Responsibility |
|---|---|
| [`vocabulary.py`](../vocabulary_machine/vocabulary.py) | Vocabulary settings, method-specific plan construction, method selection and session handoff. Current method branches live here. |
| [`reports.py`](../vocabulary_machine/reports.py) | Maps stable method IDs to learner-facing labels and identifies a method in saved result summaries. |
| [`packs.py`](../vocabulary_machine/packs.py) | Loads finished question-bank items, ranks, OEWN senses and builds dictionary example cards. |
| [`oewn_predefined.py`](../vocabulary_machine/oewn_predefined.py) | Reads OEWN lexical entries and writes the static all-word Explain/reference bank, retaining the 41 existing multiple-choice items. |
| [`oewn_coverage.py`](../vocabulary_machine/oewn_coverage.py) | Checks exact word/POS/sense mapping, structural choice readiness and frequency-band counts, then writes the compact coverage report. |
| [`contrasts.py`](../vocabulary_machine/contrasts.py) | Prepares and samples matched meaning groups, then returns question items for the session. |
| [`session.py`](../vocabulary_machine/session.py) | Turns selected items into prompts, tracks answers and produces records. It should stay independent of any one content method. |
| [`app.py`](../vocabulary_machine/app.py) | Routes to the Vocabulary submodule. It should not implement question-generation rules. |
| [`en.json`](../vocabulary_machine/packs/en.json) | Saved English question bank. |
| [`en-contrasts.json`](../vocabulary_machine/packs/en-contrasts.json) | Earlier curated groups used by matched question preparation. |
| [`en-matched.json`](../vocabulary_machine/packs/en-matched.json) | Matched sentence and hint material. |
| [`en-oewn-predefined.jsonl.gz`](../vocabulary_machine/packs/en-oewn-predefined.jsonl.gz) | Static Explain/reference data for every OEWN word/POS record, with multiple-choice data for 41 records. |
| [`DOCS/OFFLINE/MATCHED/EVALUATION.md`](OFFLINE/MATCHED/EVALUATION.md) | Matched method checks, limits and current learner-evidence status. |

## Plug-in boundary

**Proposed.** The current screen can switch among the four method IDs, but method execution is selected with branches in `vocabulary.py`. There is no independent registration interface yet.

To make methods plugable, define one small method contract and a registry. A method adapter should provide:

- a stable internal ID, a clear learner name and a short explanation
- which language packs and answer formats it supports
- whether it can schedule reviews, and any method-specific limits
- a way to prepare the preview and the exact item selection for a session
- a method and data version to store with the result

Vocabulary settings would list registered methods. The plan would ask the selected adapter to prepare its session. The shared session and profile code would save the result without knowing the adapter's internal generation rules. Adding a method would add its adapter and registration entry, rather than another source branch spread across the screens and result code.

Keep dictionary access as a reusable data capability. A future method may use OEWN or another local dictionary without inheriting the current dictionary-card behavior. Keep AI runtime optional. A method may use content prepared with AI, but its description must say what the app does during the session and whether an AI service is required.

Before implementing this contract, keep method labels and IDs centralized as they are now, and keep every method switch in Vocabulary settings. The contract is a proposed architecture, not a claim that the methods are already plug-ins.

## Current limits

- The saved bank contains 40 English items across five frequency bands.
- The all-word reference bank has an Explain item for every OEWN word/POS record and 41 structurally complete multiple-choice sets. The proposed expansion to multiple choice for every OEWN entry was rejected. Dictionary-based Explain items have not received individual human semantic review.
- Matched questions depend on prepared English topic groups. The builder cannot safely produce a vetted item from every arbitrary dictionary entry.
- Dictionary example cards rely on OEWN examples and definitions. They are useful prompts, not independently reviewed distractor questions.
- Matched question review and learner evidence are still pending. See the [evaluation record](OFFLINE/MATCHED/EVALUATION.md).
- None of these methods alone provides a validated overall vocabulary level.
