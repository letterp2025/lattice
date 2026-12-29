# Course and submodule manifests

**Standard v1 · Implemented for English Vocabulary · [Review findings](TASKS/TASK-ORDER_COURSE-MANIFESTS-AND-WRITING-USAGE.md#temporary-profile-review-2026-12-29)**

English is a course. Vocabulary is a submodule. A course lists its submodules. Each submodule declares which activities it offers, how to run them, what evidence they produce and what conclusions the learner can draw. A course can add a new activity without giving every other course the same behavior.

The first new activity answers **Which words appear in my writing, and how often?** A learner can select a journal folder and see the words they used. This provides one view of their English vocabulary level in writing. Topic, sample size, editing, quotations and authorship affect the result. A learner may know many words they had no reason to use.

See the [implementation order](TASKS/TASK-ORDER_COURSE-MANIFESTS-AND-WRITING-USAGE.md) and [assessment boundaries](VOCABULARY_LEVEL_TEST_PLAN.md).

## Three owners

| Owner | Location | Responsibility |
|---|---|---|
| Course | `vocabulary_machine/courses/english/course.json` | Stable course ID, title, optional target language, existing profile scope and ordered submodule IDs |
| Submodule | `vocabulary_machine/courses/english/vocabulary/module.json` | Activities, input requirements, executable handler IDs, grading methods and result formats |
| Active profile | `<profile>/profile.json` | Private folder selection, preferences and completed run index |

Ship course definitions with the installed package. Derive paths from validated IDs. An ID is a lowercase ASCII letter followed by lowercase ASCII letters, digits or hyphens. Resolve the course by its ID, the submodule within that course, and the action within that submodule. Reject duplicate IDs, unsupported schema versions, mismatched parents, unknown fields and invalid references with the relevant field name. A missing optional capability disables its activity with an explanation.

## Installed declarations

- [English course](../vocabulary_machine/courses/english/course.json) maps the `english` route to profile subject `en` and language `en`. [Relationship packs](../vocabulary_machine/relationship_pack.py) use `subject_id=english` and `language_id=en`. Existing run scopes and custom language packs keep their IDs.
- [Vocabulary submodule](../vocabulary_machine/courses/english/vocabulary/module.json) declares Explore, Learn today, JSON tests and writing. Its shared response policy maps Choose to an answer key and Explain to self-rating. The writing policy includes a learner-facing interpretation, limitations and `overall_grade: false`.
- [Manifest schema](../vocabulary_machine/courses/manifest.schema.json) defines the v1 fields. [Course catalog](../vocabulary_machine/course_catalog.py) checks parent IDs, policies, registered handlers and result compatibility. Direct activities supply shortcuts. The prepared learning plan and JSON interface continue to use their existing session flows.

A non-language course omits `language` and declares its own profile subject. It inherits no tokenizer or writing activity. Adding a new kind of submodule also requires a registered Python implementation.

## Execution contract

1. Build the menu and course shortcuts from one validated catalog. Use `lattice english vocabulary writing` or choose **English → Vocabulary → Vocabulary in my writing**. Both resolve the same [activity](../vocabulary_machine/writing.py).
2. Resolve the active or explicit profile through [profile selection](../vocabulary_machine/profile.py). Store the ordered list of private folders under `data_paths.writing.english.vocabulary`. Read an older single path as a one-item list. English Vocabulary manifest v2 declares `writing-folders`. Users can add or remove folders, then save the list with or without a scan. Repeated `--root PATH` arguments override the entire list for one run. A noninteractive request with no configured input returns an actionable error.
3. Resolve `execution.handler` and its version through a registry of packaged Python callables. The manifest selects the script to run by ID. It cannot supply shell commands, arbitrary import paths or executable files from the journal. Validate the handler's accepted input, tokenizer, grading method and result version together before reading files.
4. For writing, pass the resolved folders, scan policy, tokenizer and progress callback to the handler. The handler returns counts and scan diagnostics. The grading method derives the descriptive summary. One shared presenter renders the summary and limitations for terminal and saved review. The profile layer owns persistence.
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

**Input.** Select one or more folders of your own English writing. The [scanner](../vocabulary_machine/writing_scan.py) combines regular `.txt` and `.md` files recursively, including uppercase extensions. Duplicate and nested selections count each path once. The snapshot records the number of distinct selected roots. It skips links, Windows junctions and Lattice profile storage. A missing or inaccessible root requires reselection. No matching files, no readable files or zero tokens yields an explanatory message without a grade or a completed run.

**Markdown.** The `prose-v1` reader uses markdown-it-py with CommonMark and tables. It counts headings, paragraphs, lists, block quotes, table text and link labels. It skips opening YAML front matter delimited by `---` and a closing `---` or `...`, code spans, code blocks, image markup, link destinations, angle-bracket autolinks and raw HTML blocks. Plain URLs in prose can still produce words. Plain text streams line by line. Each Markdown file is parsed as a document so references and fences can cross lines.

**Counting.** Stream files locally with strict UTF-8 decoding and optional BOM. Count each eligible path once. Merge a file's counters only after successful reading. Report skipped files by reason, including decode and access failures. Count identical copies at separate paths separately and disclose that choice. Recompute a fresh snapshot each run so repeated scans never inflate a cumulative total.

**Tokenizer.** [english.tokens](../vocabulary_machine/english.py) has a writing mode called by `en-writing-v1`. It normalizes Unicode to NFC, converts curly apostrophes to straight apostrophes and folds case. Internal apostrophes stay in words. Hyphens separate words. Decimal digits and punctuation are separators. Common words, names, accents and inflections count. The forms `walk` and `walked` remain separate. The original draft tokenizer still uses ASCII matching.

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

**Interactive review.** The writing report and [My Writing](FEATURE_NAVIGATION.md#what-the-learner-profile-already-remembers) share [WritingWords](../vocabulary_machine/writing.py). Initially hide forms on the [English common word list](../vocabulary_machine/english.py), including articles, conjunctions, pronouns and auxiliaries. If that leaves no rows, start with all words. The filter matches whole spellings, so hiding *and* keeps *sand*. It can hide other uses of the same spelling, such as *can* as a noun. **Show all** restores every form. Search includes hidden words, places exact matches first and returns to the previous filter when cleared. The original snapshot, summary, export and non-interactive report retain all counts.

## Result and privacy

Save one JSON snapshot through [profile.commit and recover](../vocabulary_machine/profile.py) under `results/<run-id>.json`. Index only the summary in `profile.json`. Record the following fields in addition to the existing run ID, timestamps and profile scope.

- `kind=analysis`, `mode=writing`, `respondent=human` for self-declared personal writing, `course=english`, `subject=en`, `language=en`, `submodule=vocabulary` and the activity ID. Describe authorship as user-declared. The scanner cannot verify it.
- Course and submodule versions, handler and tokenizer versions, scan policy, grading method, result version, interpretation and limitations. Preserve the rules used when reviewing an older result.
- Summary counts for matched, read and skipped files, skip reasons, total tokens and distinct forms. A partial scan must say so. Keep the complete form table in the result only.

Tell learners that storing the word list can expose private names and topics. Keep source text, sentences, file names and absolute paths out of results, exports and logs. Deleting an analysis removes its profile record and index entry and leaves the writing untouched. An analysis never updates Explore visits, daily scheduling or a test series. Route review by result kind before accessing question-specific fields.
