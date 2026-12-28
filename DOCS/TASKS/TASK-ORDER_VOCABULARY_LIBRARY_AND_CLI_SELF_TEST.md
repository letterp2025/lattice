# Task Order: Vocabulary Library and CLI Self-Test Plan

**Status**  Local CLI prototype implemented. Runtime checks and learner evaluation are pending. The creator approved the profile, multilingual scope and external JSON direction. Exact defaults are AI suggestions. See the [usage guide](../../README.md) and [JSON protocol](../CLI_PROTOCOL.md).

## Creator request

The original request is recorded here verbatim:

> Download the vocab library
>
> create codex guide at the root
>
> plan out on the task order on how the software will work. I think I want a CLI for ai or human to easily test one self and record a result.

The creator also gave this direction:

> This repo project should be applicable to any language
>
> I also want this idea too .. to learn new vocab everyday
>
> I also want the respondent to be able to add explanation as another option instead of just choosing already made option OR make it as primary method.. instead of choosing the user will explain the vocab
>
> the app have a universal location like app data that stores where the user profile is located .. the user profile have all the information ... when the app doesn't have user profile it will ask where the file is located to reload it or create a new if this is the first run
>
> if we already planned that each run will emit a record json then let us continue with that .. just make sure that it is recorded on user profile as central information for that user

## Goal

Keep an attributable dictionary dataset, build a language-neutral CLI, and document how people or external AI agents can use it to learn and check word meanings. Keep every person's settings, learning progress, and run records together under that person's profile.

This task order covers a local self-check and learning tool. It does not plan a high-stakes or proctored exam.

## Decisions and current evidence

- **Accepted English dictionary source:** Open English Wordnet (OEWN), starting with the 2026 core edition. This is the creator's accepted choice, recorded in [the vocabulary level test plan](../VOCABULARY_LEVEL_TEST_PLAN.md).
- **Downloaded archive:** [`english-wordnet-2026-json.zip`](../../DATA/dictionaries/oewn/2026/english-wordnet-2026-json.zip)
- **Download record and attribution:** [OEWN 2026 dataset record](../../DATA/dictionaries/oewn/2026/DATASET.md)
- **Upstream release count:** 136,018 words and 107,535 synsets for the 2026 core edition. These are OEWN release counts, not a count of every English word.
- **Archive shape checked:** the ZIP contains JSON files partitioned under `src/yaml/`. The archive does not include a licence notice.
- **Integrity record:** the downloaded archive opens as a ZIP; its byte size and SHA-256 are in the dataset record.
- **Project scope:** the application should support any language. OEWN is the first accepted English dictionary data source; other languages need their own compatible sources and language-specific handling where required.
- **Profile storage direction:** a global app-data registry points to the selected user profile. The profile owns that user's settings, progress, and run records.
- The [English frequency pilot](../FREQUENCY_DATA.md) uses Google Books ranks via Peter Norvig. Future language packs require their own sources.

## Plain explanation of the AI interface

The AI interface lets an external program use the CLI. Lattice runs locally without calling an AI service.

A person can run the CLI and answer its prompts. An external AI agent can instead ask the CLI for a JSON question session, read that session, return JSON answers, and let the CLI validate and save the result. For example:

```text
lattice                            # English / Vocabulary / Learn today
vocab test start --interface json --respondent ai --output session.json  # CLI writes a question session for an agent
vocab test submit --session session.json --answers answers.json
```

An explanation answer would contain a question ID and the respondent's explanation text. A choice answer would contain a question ID and a choice ID. In both cases, the CLI—not the agent—validates the response format and writes the run record to the selected profile. The record labels whether the respondent was human or AI. The JSON question session does not include the scoring key.

The creator agreed to include this machine-readable AI/automation path. The [prototype protocol](../CLI_PROTOCOL.md) documents the current commands.

## Human terminal screen and mouse input

**Implemented, pending runtime review.** The first-run profile menu and Vocabulary settings accept a single click, a number, or Up/Down followed by Enter. The profile path field accepts typing or pasting with clickable Open and Create controls. Question selections still require a separate submission. See the [keyboard and mouse controls](../../README.md#controls).

The creator wants the human CLI to support clicking an answer, changing or clearing a selection, and toggling a hint.

**AI suggestion:** keep the CLI's plain text path and add an interactive terminal screen (TUI) for human use. In the TUI:

- Clicking an answer selects it. Clicking another answer changes the selection; a clear-selection control removes it.
- Every mouse action also has a keyboard control, so mouse input is never required.
- A **Hint** control shows or hides a hint. Record whether a hint was used for that question. Do not treat a hint-assisted response as unassisted; the prototype separates assisted counts without a penalty.
- In Explain mode, clicking the response area focuses the text input. The respondent can type, toggle a hint, and submit with a button or keyboard.

The prototype uses Python and [prompt_toolkit](https://python-prompt-toolkit.readthedocs.io/en/stable/pages/full_screen_apps.html). Terminal mouse support varies. Use keyboard shortcuts or plain prompts where needed.

## User profile and run records

### Creator direction

The app has one standard app-data location for a small registry of profile paths. The actual profile can be in a location the user chooses. The profile is the central home for that user's information.

### AI suggestion: proposed file layout

```text
Operating-system app-data folder/
  profile-registry.json             # known profile locations and active profile

User-chosen profile folder/
  profile.json                      # profile identity, settings, and run index
  results/
    <run-id>.json                   # one record for each completed run
  learning/
    <language-id>.json              # daily-learning status and review progress
  sessions/                         # pending JSON tests and private scoring data
```

**AI suggestion for registry location:** use each operating system's standard configuration/app-data area for the small registry, then keep the profile itself wherever the user chooses.

| Operating system | Registry path proposal |
|---|---|
| Windows | `%LOCALAPPDATA%\VocabularyMachine\profile-registry.json` |
| macOS | `~/Library/Application Support/VocabularyMachine/profile-registry.json` |
| Linux | `${XDG_CONFIG_HOME:-~/.config}/vocabulary-machine/profile-registry.json` |

Lattice keeps these registry paths from Vocabulary Machine for compatibility. The user selects the profile location and the registry stores it. For a new profile, the suggested folder is now `~/Lattice`.

The user-specific data lives in the profile folder. The registry only locates profile folders; it should not become a second copy of the user's test answers. Shared dictionaries and question packs can remain application data, referenced by version from each run record.

### First run and profile recovery

1. On first interactive use, ask whether to open an existing profile or create a new profile.
2. To open one, let the user select or enter the location of its `profile.json` file or profile folder.
3. To create one, ask where the new profile folder should be placed and create its initial `profile.json` and data folders.
4. Store the selected profile location in the app-data registry.
5. If the registry points to a missing profile, ask the user to locate the existing profile or create another. Do not silently replace the missing profile with an empty one.
6. For non-interactive or AI-driven CLI use, use the registered profile or require an explicit profile path. If neither exists, return a clear setup error rather than prompting or creating an unrequested profile.

### One record for every completed run

Each test or learning session that completes creates one JSON record under the active profile. The record should include:

- a unique run ID, run type, completion time, and respondent kind (`human` or `ai`);
- target language and, if different, response language;
- test or learning mode, test/item-bank version, and any dictionary/frequency data versions used;
- the questions shown and the respondent's submitted answers;
- automatic scores where the mode supports them, or the user's self-rating where it does not;
- enough context to display and export the run later.

After writing the run file, update `profile.json` to index the record and refresh any profile-level summary. The JSON record includes the submitted explanation text or selected choice, hint use, and self-rating/score for that run. If a run is interrupted, do not call it completed; keep or discard its temporary session according to a documented recovery rule.

Keep profile data local by default. Provide commands to show the current profile path, export a run, and remove a run. Do not require the user's name, an online account, or uploading answers. The user can back up or move the profile folder as a unit.

See the [profile guide](../../README.md#manage-a-profile) for the current manifest, backup, removal and recovery rules.

## Language-neutral application design

Keep the CLI workflow and result schema general. Each run identifies a target language. Language-specific packs provide the data and operations the app needs, such as:

- a dictionary or lexical resource with lemmas, senses, and usable explanations;
- a frequency list and documented rank/group mapping;
- tokenization, normalization, and lemma handling where the language requires them;
- reviewed question items and examples suitable for that language.

OEWN supplies the first English dictionary data. It does not provide every future language's dictionary, frequency list, or normalization rules. A language can use the common CLI flow only to the extent that suitable data and handling are available. Do not claim that scores from different language packs are directly comparable.

## Frequency grouping

Frequency groups come from a separate frequency list, not from OEWN's dictionary entry count. Group lemmas by their rank in the selected language's frequency data. Keep words absent from that list marked **unranked**; do not guess a band.

**AI suggestion: starting rank groups**

| Group | Frequency rank |
|---|---:|
| 1 | 1–1,000 |
| 2 | 1,001–2,000 |
| 3 | 2,001–3,000 |
| 4 | 3,001–5,000 |
| 5 | 5,001 and above |
| Unranked | No usable rank in the selected list |

These are proposed grouping boundaries, not an established proficiency scale. The exact bands, frequency source, lemma policy, and number of items per group need agreement. The same rank boundaries may be reused as an organizing scheme for each language, but that does not make group scores equivalent across languages.

## Explanation and choice response modes

The creator requires the respondent to be able to explain a word, not only select a prewritten option. Whether explanation mode is the default assessment or an optional mode is not decided yet.

**AI suggestion:** support two clearly labeled modes:

1. **Explain:** show the headword and context if needed; let the respondent explain the meaning in their own words. After the response, show the reference meaning and let the respondent rate it as **got it**, **partly**, **missed**, or **not sure**. Save the explanation and self-rating. Do not automatically claim the paraphrase is correct unless a separate, reviewed grading method is adopted.
2. **Choose:** show answer choices and **Not sure**. Score selected options automatically. Keep this result distinct from explanation-mode self-ratings.

The response language may be the target language or a language the learner selects. Store the response language because explaining a meaning in one's strongest language and explaining it in the target language are different tasks. The prototype accepts a response language tag with typed explanations.

For an assessment session, show results and reference explanations after the session so one answer does not teach the respondent answers to later questions. Lattice also has a saved `practice` command for the matched English question set. It uses the same profile and item-level result reporting. Its user vocabulary-level grading remains separate and undecided.

## Daily vocabulary learning

The creator wants a way to learn new vocabulary every day. This should be a learning flow in addition to the test, with its progress stored under the user's profile and kept separate from test scores.

**AI suggestion:** a daily session can first review words that are due, then introduce a user-selected number of new words from a chosen frequency group. For each new word, ask the learner to explain it before revealing the reference meaning and examples. The learner records whether they got it, partly understood it, or missed it. Use that response to set a later review; do not call a word permanently mastered based on one answer.

The [daily workflow](../../README.md#learn-every-day) uses a proposed target of three new words and a schedule based on self-ratings. Custom vocabulary entry remains open.

## Assessment claims and result wording

Keep the first product focused on sampled word-meaning work. Do not report a complete vocabulary size, overall language proficiency, or CEFR level. Report only what the selected mode and its evidence support:

- **Choose mode:** correct, incorrect, and “Not sure” counts, with counts by frequency group only after a suitable frequency source and item set are in place.
- **Explain mode:** saved explanations and respondent self-ratings, not a machine-generated correctness score unless a validated grading method is separately adopted.
- **Daily learning:** new, partly known, and review-due words as learning progress, not as a proficiency score.

Label every record with target language, mode, respondent kind, and data/item versions. An AI result describes that AI respondent under the recorded conditions; it is not a human learner's result.

## Work breakdown

### Completed

- [x] Download the official OEWN 2026 core JSON archive into the repository.
- [x] Record the download URL, release, size, SHA-256, archive layout, counts, and upstream attribution/licence links.
- [x] Add the root `AGENTS.md` Codex guide.
- [x] Add this task order and list it in the task-order index.
- [x] Record the creator's profile-first storage direction and the requirement to create one JSON record per completed run.
- [x] Record the creator's agreement to include a JSON path for external AI/automation respondents.

### Implemented pilot choices

The following implementation details are AI suggestions pending evaluation. They can change independently of the accepted direction.

- [x] Add book frequency ranks and five groups, with a separate unranked category.
- [x] Offer both modes on the terminal. Keep Choose scores and Explain self-ratings separate. Collect all test responses before feedback.
- [x] Sample ten items by default across available groups. Keep daily reviews separate.
- [x] Implement the registry, profile recovery, result index, export and removal. Document backups and interrupted sessions.
- [x] Implement external JSON sessions with private scoring keys and a second step for self-ratings.
- [x] Add keyboard, mouse, plain prompts and assisted counts.
- [x] Inspect OEWN entries and synsets. Include dictionary lookup and optional expanded daily practice.
- [x] Add a reusable pack schema and 40 original English pilot items with OEWN sense IDs.
- [x] Add main-app English Choose practice from matched question groups. Save each run to the active profile and report question accuracy without assigning an overall vocabulary level.

### Pending evaluation

- [ ] Exercise the human and automation workflows on supported platforms, including mouse input and recovery.
- [ ] Review question quality with learners, evaluate the proposed bands and review intervals, and decide on long-term defaults.
- [ ] Decide how to license original project code and question text before public redistribution. Keep upstream notices with their datasets.

## Completion criteria for the planned CLI

- The app can use a profile path recorded in the operating-system app-data registry.
- First interactive use asks the user to open an existing profile or create one; a missing profile is never silently replaced.
- Every completed run writes a separate JSON record under the active profile and updates the profile index.
- In the human TUI, answer selection and hint controls work by mouse where supported, and equivalent keyboard controls remain available.
- A person can take a test from the terminal. An external AI agent can use the documented JSON flow without an AI model inside Lattice.
- The application core can use different language packs, while records name the language and data versions used.
- Test modes and daily learning are recorded distinctly; automatic scores are not mixed with free-response self-ratings.
- The app does not present a dictionary count or sampled score as total vocabulary, overall proficiency, or CEFR level.
- Users can find, export, and back up profile data without an online account.

## Scope limits

- It does not treat OEWN as a multilingual dictionary or frequency source.
- It does not include an automatic AI grader for free-form explanations in the current plan.
- It does not add PDF/text document analysis; that remains a later feature in the vocabulary test plan.

## Sources

- [OEWN 2026 release and counts](https://github.com/globalwordnet/english-wordnet/releases/tag/2026-edition)
- [OEWN downloads](https://en-word.net/downloads)
- [OEWN upstream licence and attribution](https://github.com/globalwordnet/english-wordnet/blob/2026-edition/LICENSE.md)
- [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Vocabulary Level Test Plan](../VOCABULARY_LEVEL_TEST_PLAN.md)
