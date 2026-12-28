# Vocabulary question methods

**Status** Current methods documented from the implementation. Learner-facing names updated. A general method plug-in interface is proposed below and is not implemented yet.

Lattice uses **method** for the way a session gets its prompts and meanings. The source field in saved records keeps an internal ID for compatibility. That ID is not the learner-facing label.

## Methods available now

| Learner-facing name | What Lattice does | Data and provenance | Answer and review support |
|---|---|---|---|
| **Saved question bank** | Samples complete items already in a language pack. Each item stores a word, context, meaning, hint and two distractors. | English pilot items live in [`en.json`](../vocabulary_machine/packs/en.json). Its provenance says the items are original pilot items with AI editorial review only. This is not evidence that AI generated the questions. | Choose or Explain. Explain can use scheduled reviews. Choose leaves review dates unchanged. |
| **Matched meaning builder** | Builds a round from prepared groups. Each group has related meanings and one shared sentence pattern. The app selects one target per topic and assembles the question offline. | [`en-contrasts.json`](../vocabulary_machine/packs/en-contrasts.json) holds the earlier topic groups. [`en-matched.json`](../vocabulary_machine/packs/en-matched.json) holds shared contexts, hints and wording. The method record identifies this offline study material as AI-authored. Runtime question selection does not call AI. | Multiple choice or Explain. No scheduled reviews. Up to 20 questions, one per topic. A later round can select the same words again. |
| **Dictionary example cards** | Adds word, example and meaning cards to scheduled learning. It does not build multiple-choice distractors. | Reads the local OEWN 2026 archive and English ranks. OEWN senses provide definitions and examples. Some source text is unedited, so examples and meanings can contain specialist or adult vocabulary. | Explain with scheduled reviews. Previously introduced cards can return when due after the method is switched. |

The dictionary cards are a card-building path inside daily learning. They are not a third multiple-choice question builder. This distinction should stay visible in the settings text.

## How the methods are selected

The learner enters **Lattice → English → Vocabulary**. The plan shows **Learn today** and the current answer format. Clicking **Answer format** opens Multiple choice or Explain, saves the preference in the profile, then returns to the plan. **Settings** also exposes the format alongside method, review and count options. The learner starts a round with **Learn today** and does not need a separate command for each method.

The source IDs `predefined`, `generated` and `dictionary` remain in profile settings and saved records so existing profiles and results keep working. The UI now calls them **Saved question bank**, **Matched meaning builder** and **Dictionary example cards**. Historical records can use their saved method ID. Records without enough evidence continue to display an unknown method.

## Code map

| File | Responsibility |
|---|---|
| [`vocabulary.py`](../vocabulary_machine/vocabulary.py) | Vocabulary settings, method-specific plan construction, method selection and session handoff. Current method branches live here. |
| [`reports.py`](../vocabulary_machine/reports.py) | Maps stable method IDs to learner-facing labels and identifies a method in saved result summaries. |
| [`packs.py`](../vocabulary_machine/packs.py) | Loads finished question-bank items, ranks, OEWN senses and builds dictionary example cards. |
| [`contrasts.py`](../vocabulary_machine/contrasts.py) | Prepares and samples matched meaning groups, then returns question items for the session. |
| [`session.py`](../vocabulary_machine/session.py) | Turns selected items into prompts, tracks answers and produces records. It should stay independent of any one content method. |
| [`app.py`](../vocabulary_machine/app.py) | Routes to the Vocabulary submodule. It should not implement question-generation rules. |
| [`en.json`](../vocabulary_machine/packs/en.json) | Saved English question bank. |
| [`en-contrasts.json`](../vocabulary_machine/packs/en-contrasts.json) | Earlier curated groups used by matched question preparation. |
| [`en-matched.json`](../vocabulary_machine/packs/en-matched.json) | Matched sentence and hint material. |
| [`DOCS/OFFLINE/MATCHED/EVALUATION.md`](OFFLINE/MATCHED/EVALUATION.md) | Matched method checks, limits and current learner-evidence status. |

## Plug-in boundary

**Proposed.** The current screen can switch among the three method IDs, but method execution is selected with branches in `vocabulary.py`. There is no independent registration interface yet.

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
- Matched questions depend on prepared English topic groups. The builder cannot safely produce a vetted item from every arbitrary dictionary entry.
- Dictionary example cards rely on OEWN examples and definitions. They are useful prompts, not independently reviewed distractor questions.
- Matched question review and learner evidence are still pending. See the [evaluation record](OFFLINE/MATCHED/EVALUATION.md).
- None of these methods alone provides a validated overall vocabulary level.
