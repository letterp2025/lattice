# Course and submodule manifests

**Proposed standard v1 · Planning only**

English is a course. Vocabulary is a submodule. A course lists its submodules. Each submodule declares which activities it offers, how to run them, what evidence they produce and what conclusions the learner can draw. A course can add a new activity without giving every other course the same behavior.

The first new activity answers **Which words appear in my writing, and how often?** A learner can select a journal folder and see the words they used. This provides one view of their English vocabulary level in writing. Topic, sample size, editing, quotations and authorship affect the result. A learner may know many words they had no reason to use.

See the [implementation order](TASKS/TASK-ORDER_COURSE-MANIFESTS-AND-WRITING-USAGE.md) and [assessment boundaries](VOCABULARY_LEVEL_TEST_PLAN.md).

## Three owners

| Owner | Proposed location | Responsibility |
|---|---|---|
| Course | `vocabulary_machine/courses/english/course.json` | Stable course ID, title, optional target language, existing profile scope and ordered submodule IDs |
| Submodule | `vocabulary_machine/courses/english/vocabulary/module.json` | Activities, input requirements, executable handler IDs, grading methods and result formats |
| Active profile | `<profile>/profile.json` | Private folder selection, preferences and completed run index |

Ship course definitions with the installed package. Derive paths from validated IDs. An ID is a lowercase ASCII letter followed by lowercase ASCII letters, digits or hyphens. Resolve the course by its ID, the submodule within that course, and the action within that submodule. Reject duplicate IDs, unsupported schema versions, mismatched parents, unknown fields and invalid references with the relevant field name. A missing optional capability disables its activity with an explanation.

### Course manifest

```json
{
  "schema": 1,
  "version": 1,
  "id": "english",
  "title": "English",
  "language": "en",
  "profile_subject": "en",
  "submodules": ["vocabulary"]
}
```

The menu and CLI use `english vocabulary`. Existing [run records](../vocabulary_machine/session.py) use `subject=en`, `submodule=vocabulary` and `language=en`. [Relationship packs](../vocabulary_machine/relationship_pack.py) use `subject_id=english` and `language_id=en`. Resolve both through the course definition. Preserve old runs and custom packs. A non-language course omits `language` and declares its own profile subject. It inherits no tokenizer or writing activity.

### Submodule manifest

This example covers the interactive routes, the existing test interface and the proposed writing activity. Learn today settings still select question methods, answer formats and schedules. Test and practice share a grading policy by ID.

```json
{
  "schema": 1,
  "version": 1,
  "course": "english",
  "id": "vocabulary",
  "title": "Vocabulary",
  "policies": {
    "vocabulary-responses-v1": {
      "method": "by-response",
      "formats": {"choose": "answer-key-v1", "explain": "self-rating-v1"}
    }
  },
  "activities": [
    {
      "id": "explore",
      "title": "Explore Graph",
      "execution": {"handler": "vocabulary.explore", "version": 1},
      "grading": {"method": "none"},
      "result": "explore-progress-v1"
    },
    {
      "id": "learn",
      "title": "Learn today",
      "execution": {"handler": "vocabulary.learn", "version": 1},
      "grading": {"policy": "vocabulary-responses-v1"},
      "result": "vocabulary-session-v1"
    },
    {
      "id": "test",
      "title": "Vocabulary test",
      "execution": {"handler": "vocabulary.test", "version": 1, "interface": "json"},
      "grading": {"policy": "vocabulary-responses-v1"},
      "result": "vocabulary-session-v1"
    },
    {
      "id": "writing",
      "title": "Vocabulary in my writing",
      "input": {
        "kind": "writing-folder",
        "profile_key": "writing",
        "recursive": true,
        "extensions": [".txt"],
        "encoding": "utf-8-sig",
        "follow_links": false
      },
      "execution": {
        "handler": "vocabulary.count-words",
        "version": 1,
        "trigger": "manual",
        "tokenizer": "en-writing-v1"
      },
      "grading": {
        "method": "observed-usage-v1",
        "dimension": "English vocabulary used in writing",
        "evidence": "partial",
        "unit": "normalized-word-form",
        "measures": ["tokens", "distinct_forms", "occurrences", "files_using_form"],
        "interpretation": "This sample provides partial evidence of your English vocabulary level through the words you used in these files.",
        "limitations": [
          "Topics and the amount of writing affect which words appear.",
          "Quotations, copied or edited passages and other authors can affect counts.",
          "A word may be familiar even if it never appears. Frequency alone cannot establish correct use or understanding."
        ],
        "overall_grade": false
      },
      "result": "writing-usage-v1"
    }
  ]
}
```

## Execution contract

1. Build the menu and course shortcuts from one validated catalog. The proposed command is `lattice english vocabulary writing`. Both entry points resolve the same activity and invoke the same callable. Preserve `lattice english vocabulary explore` and existing automation commands.
2. Resolve the active or explicit profile through [profile selection](../vocabulary_machine/profile.py). Store a user-selected root under `data_paths.writing.english.vocabulary`. The manifest supplies the key and scope. The actual path belongs to that profile. Allow a one-run `--root PATH` override. An interactive user can select or change a folder. A noninteractive request with no configured input returns an actionable error.
3. Resolve `execution.handler` and its version through a registry of packaged Python callables. The manifest selects the script to run by ID. It cannot supply shell commands, arbitrary import paths or executable files from the journal. Validate the handler's accepted input, tokenizer, grading method and result version together before reading files.
4. For writing, pass the resolved folder, scan policy, tokenizer and progress callback to the handler. The handler returns counts and scan diagnostics. The grading method derives the descriptive summary. One shared presenter renders the summary and limitations for terminal and saved review. The profile layer owns persistence.
5. Run only on request. Report discovery, files processed, skipped files and running token totals. Allow cancellation. Keep the profile lock out of the scan. Recheck profile identity under lock before committing the result.

## What gets graded

For a test, resolve the policy before starting. Freeze the selected items, answer format, respondent type, language, item source and grading versions in the session. Deliver prompts without the key. Validate one response per item against that session, then use the declared method. Reveal references for Explain self-ratings after submission. Preserve the original response and hint use. Reject incomplete submissions as completed scores. Existing [JSON session commands](CLI_PROTOCOL.md) keep their current routes. A JSON-only activity does not add a menu entry.

| Activity | Evidence and rule | Example of a supported result |
|---|---|---|
| Choose | Score each answer against the saved key. Keep incorrect and unsure separate and split assisted from unassisted responses. | 7 correct, 2 incorrect, 1 unsure across 10 unassisted items |
| Explain | Save the respondent's explanation and self-rating. Count each rating separately. | 3 Got it, 1 Partly |
| Daily practice | Report new and reviewed items and scheduling separately from response outcomes. | 3 new, 2 reviewed |
| Explore | Opening a spelling records exposure. A recall check records a self-rating for one meaning. | 14 spellings opened, 2 checks |
| Writing | Count observed forms, occurrences and spread across files. Report the scope and limitations from the activity manifest. | “forest” appears 3 times across 2 files |

Writing is **partial evidence for English Vocabulary**. It can inform a future assessment alongside recognition and recall. Keep the measures separate. Frequency and file spread cannot establish a sense, correct usage, total vocabulary size, general proficiency or CEFR level. Do not give missing words a failing grade. The existing halt on overall grading remains in force. Any later level bands or weighting need a separate task defining the construct, comparison samples, validation and uncertainty. Keep human and AI evidence separate.

## Writing analysis v1

**Input.** Prompt for the learner's own English writing. Show the chosen root and recursive scope before the first run. Read regular files with a case-insensitive `.txt` suffix under that root. Skip links, Windows junctions, paths outside the root and Lattice profile storage. Do not run scripts or modify sources. A missing or inaccessible root requires reselection. No matching files, no readable files or zero tokens yields an explanatory message without a grade or a completed run.

**Counting.** Stream files locally with strict UTF-8 decoding and optional BOM. Count each eligible path once. Merge a file's counters only after successful reading. Report skipped files by reason, including decode and access failures. Count identical copies at separate paths separately and disclose that choice. Recompute a fresh snapshot each run so repeated scans never inflate a cumulative total.

**Tokenizer.** Use a versioned English capability. Normalize Unicode to NFC, convert curly apostrophes to straight apostrophes and case-fold. Count runs of letters with internal apostrophes. Hyphens separate words. Exclude standalone punctuation and numbers. Keep common words, names, accents and inflections. Count `walk` and `walked` separately. Avoid guessing lemmas, language or OEWN meanings. [english.tokens](../vocabulary_machine/english.py) currently targets ASCII draft text. Share tokenization infrastructure while preserving that existing behavior. Its `content` filter removes common words and returns a set, which loses repetition.

**Example.** Two files contain `Forest, forest! I walk.` and `I walked through the forest.` The result has 9 tokens and 6 distinct forms.

| Form | Occurrences | Files containing it |
|---|---:|---:|
| forest | 3 | 2 |
| i | 2 | 2 |
| the | 1 | 1 |
| through | 1 | 1 |
| walk | 1 | 1 |
| walked | 1 | 1 |

Sort by descending count, then normalized spelling. Each file contributes at most one to a form's file count. The sum of occurrences equals the token total.

## Result and privacy

Save one JSON snapshot through [profile.commit and recover](../vocabulary_machine/profile.py) under `results/<run-id>.json`. Index only the summary in `profile.json`. Record the following fields in addition to the existing run ID, timestamps and profile scope.

- `kind=analysis`, `mode=writing`, `respondent=human` for self-declared personal writing, `course=english`, `subject=en`, `language=en`, `submodule=vocabulary` and the activity ID. Describe authorship as user-declared. The scanner cannot verify it.
- Course and submodule versions, handler and tokenizer versions, scan policy, grading method, result version, interpretation and limitations. Preserve the rules used when reviewing an older result.
- Summary counts for matched, read and skipped files, skip reasons, total tokens and distinct forms. A partial scan must say so. Keep the complete form table in the result only.

Tell learners that storing the word list can expose private names and topics. Keep source text, sentences, file names and absolute paths out of results, exports and logs. Deleting an analysis removes its profile record and index entry and leaves the writing untouched. An analysis never updates Explore visits, daily scheduling or a test series. Route review by result kind before accessing question-specific fields.
