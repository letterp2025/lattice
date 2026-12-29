# Task order — Course manifests and vocabulary in personal writing

**Implemented · Temporary-profile review partly complete · Learner review open**

Adopt the [course and submodule manifest standard](../FEATURE_COURSE_MANIFESTS.md). Deliver English → Vocabulary → Vocabulary in my writing as the first activity that analyzes a learner-selected folder. The learner should be able to see every counted word and how often it occurs. The manifest must explain how this contributes partial evidence of English vocabulary level.

## Learner journey

1. Choose the activity from English → Vocabulary or run `lattice english vocabulary writing`.
2. Select one or more folders of personal English writing. Include `.txt` and `.md` files recursively. Review and save the folder list for this profile.
3. Start the local scan. Show progress and allow cancellation.
4. Show the sample size, distinct forms, skipped files and a searchable word table. Explain what the writing sample supports and what it misses. Allow the learner to review or delete this snapshot later.

## Implementation record

The [catalog](../../vocabulary_machine/course_catalog.py) loads the packaged declarations and schema. The [writing activity](../../vocabulary_machine/writing.py) owns folder selection, review and profile commits. The [scanner](../../vocabulary_machine/writing_scan.py) reads plain text and Markdown, counts occurrences and file spread, and reports skipped entries. The existing report and profile APIs handle analysis records alongside tests.

## Temporary-profile review, 2026-12-29

Two synthetic profiles used an isolated registry. The plain menu and the installed CLI both opened the activity.

- Uppercase `.TXT` plus nested `.MD` with a UTF-8 BOM yielded **9 tokens, 6 forms**. Forest appeared 3 times across 2 files. Headings, list text and link labels counted. YAML metadata, the link destination and a fenced code block contributed no words. Search found forest.
- The punctuation sample yielded **6 tokens, 4 forms** with two occurrences each of café and don't. A junction and malformed UTF-8 file were skipped, an empty file contributed zero and a Python script was ignored. The report flagged the partial scan.
- A new profile had no configured folder. Each profile remembered its own selection. A one-run override reproduced the other sample's counts, then the next scan returned to the saved folder. Repeated scans produced independent snapshots.
- Reopened a report in Session history, listed runs, showed details, exported JSON and removed a temporary run. The export contained aggregate forms and policy metadata. The central index contained summary counts. Separate one-item JSON Choose and Explain sessions recorded one unsure response and one Partly rating respectively.
- Built a wheel and inspected its contents for both manifests, the schema and the writing modules. Loaded a temporary Mathematics course with no activities. It inherited no writing activity.

Still open are native mouse review, a standalone wheel installation, malformed manifest cases, interruption and recovery, large scans, denied access, edits between scans, further Markdown edge cases, full Learn today and Explore regression review and learner interpretation.

## Writing review follow-up, 2026-12-29

The learner reported that articles and conjunctions dominated the first page. Implemented the [reversible English filter](../FEATURE_COURSE_MANIFESTS.md#writing-analysis-v1) in the interactive report and [Explore Graph](TASK-ORDER_EXPLORE-GRAPH-WORD-PANEL.md). Existing results work without a new scan. The profile continues to store all forms. Review the usefulness of the initial word list with the learner, including ambiguous spellings, abbreviations and units.

Verified filtered review, Show all and exact search on an existing snapshot. Both [writing panel tests](../../tests/test_writing_panel.py) passed. The full suite passed 45 of 47 tests. Two existing Learn today expectations in `test_oewn_predefined.py` and `test_study.py` still refer to the previous Explain bank wording and version.

## Multiple writing folders, 2026-12-29

Implemented the [folder list and combined snapshot](../FEATURE_COURSE_MANIFESTS.md#writing-analysis-v1). Three writing tests passed. A temporary profile with a legacy path gained a second root and a nested root. Two files yielded four words with three uses of *forest* across both files. Verified duplicate and reversed nested selections, one-run overrides, missing-folder recovery and removal. The installed CLI also combined two explicit roots into one report. Native interactive review of the folder menu remains open.

## Execution order

1. **Define and validate the manifests.** Package the two JSON examples and their schema under `vocabulary_machine`. Build the loader and callable registry. Validate identity, versions, capabilities and grading contracts before any script runs. Map `english` to the existing `en` profile scope. Exercise a second, non-language course fixture with no writing capability.
2. **Connect the existing entry points.** Start at [app.catalog](../../vocabulary_machine/app.py), the [CLI parser](../../vocabulary_machine/cli.py) and [Vocabulary menu](../../vocabulary_machine/vocabulary.py). Derive labels, available activities and shortcuts from the same catalog. Bind the existing Explore and Learn today owners. Preserve custom packs, profile selection, direct graph resume and JSON automation.
3. **Define evidence and grading.** Bind existing [session scoring](../../vocabulary_machine/session.py) and [reports](../../vocabulary_machine/reports.py) to the declared response methods. Give writing its own descriptive evaluator. Require the partial-evidence statement and limitations in the manifest, saved result and review. Keep [overall grading halted](../VOCABULARY_LEVEL_TEST_PLAN.md#halted-grading-proposal).
4. **Implement the writing input and counter.** Share [profile path handling](../../vocabulary_machine/profile.py) across the menu and CLI. Build one folder reader and one counting handler. Inject versioned tokenization through the language capability. Follow the [counting contract and worked example](../FEATURE_COURSE_MANIFESTS.md#writing-analysis-v1). Keep [English drafting](../../vocabulary_machine/english.py) and [contrast generation](../../vocabulary_machine/contrasts.py) compatible.
5. **Save and review analyses.** Extend result dispatch before calling the existing question-specific formatters. Audit `profile.recover`, `profile.series_items`, `App.history`, `cli.results`, `vocabulary.describe`, `vocabulary.review` and the fresh-question filters. Support summary, review, export and deletion without synthesizing questions or responses. Keep writing data separate from [Explore progress](../../vocabulary_machine/explore_progress.py).
6. **Review with temporary profiles.** Use synthetic journals for the checks below. Record measured results and unresolved issues here before marking the activity implemented. Review wording with a learner separately from mechanical checks.

## Acceptance checks

| Area | Required evidence |
|---|---|
| Manifest routing | The installed package and checkout expose the same course routes. Unknown handlers, duplicate IDs, executable paths, invalid method combinations and unsupported versions fail before reading any journal. |
| Profile isolation | Two profiles remember different roots. An explicit one-run root leaves both saved settings intact. Missing paths prompt interactively and fail promptly without a terminal. |
| Folder scope | Nested files, uppercase extensions, BOM, empty files, malformed UTF-8, denied access, symlinks, junctions and an unrelated script yield the documented counts and skips. No source file changes. |
| Markdown | Count headings, table cells and link labels. Exclude opening YAML metadata, code blocks, code spans and link destinations. Count a form shared across Markdown and plain text once per file for file spread. |
| Word boundaries | The worked example returns 9 tokens and 6 forms. `Don’t don't café CAFÉ re-read 42` yields `don't × 2`, `café × 2`, `re × 1`, `read × 1`. Counts reconcile with totals. |
| Progress and cancellation | A large folder emits status during discovery and counting. Canceling leaves no completed run. A partially unreadable file contributes zero tokens. |
| Repeat runs | Two scans of unchanged files return identical tables in separate runs. Editing or deleting a file affects only the next snapshot. Old reports remain readable with their original interpretation. |
| History and privacy | Review, export, recovery and deletion work beside older Choose and Explain runs. No raw passages, file names or root paths appear in result data or logs. Word tables stay out of the central index. |
| Interpretation | Show the limits for short, repetitive, mixed-author and topic-specific samples. No score is inferred for absent words. No overall grade, CEFR claim, automatic self-rating or combined human/AI result appears. |
| Regression | Existing Learn today scoring, daily progress, follow-up rounds, Explore cursor and exposure totals stay independent. Menu and CLI produce the same analysis for the same files and rules. |

## Decisions to review

The first release uses manual scans, recursive text and Markdown input, word forms and independent snapshots. Lemma grouping, duplicate-content detection, comparison over time and any calibrated grading scale need separate decisions.
