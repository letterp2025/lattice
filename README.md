# Lattice

Lattice is a learning app. It starts with vocabulary, with room to grow into broader language study and other subjects. The name pairs with a lettuce logo, a play on mixing up the two words.

## Vocabulary

Practise a word in context, explain its meaning in your own words, or choose a meaning and review your result. The CLI works locally. English is the first included language. The 40 pilot questions cover eight words in each of five book frequency bands. They have had an AI editorial pass only. Learner evaluation is pending.

Practise generated vocabulary questions with `lattice practice`. Choose a meaning or **Not sure**, then review your answers in the usual result screen. Practice runs are saved in your profile and show your score for that set. They do not calculate an overall vocabulary level. Use `--plain` for text prompts or `--seed 42` to repeat a question set.

For contributors, [generate and review English question drafts](DOCS/OFFLINE/STUDY.md) with `lattice drafts`. The [matched question report](DOCS/OFFLINE/MATCHED/EVALUATION.md) explains how the question set was built and how its quality is being checked before items are added to the scored test pack.

## Start on Windows

From the repository root in PowerShell, use Python 3.11 or newer. Run the first two commands once.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\lattice.exe test
```

On macOS or Linux, create the environment with `python3 -m venv .venv`, then run `.venv/bin/python -m pip install -e .` and `.venv/bin/lattice test`. Activate the environment or use the executable's full path.

The examples below use `vocab`, the original vocabulary command. Both `lattice test` and `vocab test` open the same assessment and use the same profile. Lattice keeps the original Vocabulary Machine registry location so existing profiles and saved results remain accessible.

On first use, click **Create a new profile** or **Open an existing profile**. Type or paste a folder path, then click **Create** or **Open**. Leave the field empty when creating a profile to use the suggested folder under your home directory. You can also open a profile by entering the path to its `profile.json`. The same choices appear if the saved profile goes missing.

## Take a test

```text
vocab test
vocab test --mode explain --count 5 --response-language es
vocab test --mode choose --band 3 --count 4
vocab practice --count 5
vocab practice --seed 42 --count 5 --plain
vocab test --plain
vocab bands
vocab lookup bridge
```

Without a mode, the terminal asks which way you want to answer. The default sample is ten different items drawn in rounds across available bands. Selecting one band limits the sample to that band. An explicit count must fit the available pool.

- **Explain** lets you write an answer for each word. After the last answer, compare each explanation with the reference and rate it. The response language defaults to the pack language. A different tag records which language you used. The CLI does no translation or grading.
- **Choose** gives three meanings and a **Not sure** option. Accuracy divides correct choices by all sampled questions, including uncertain responses. The result shows the size of each sample alongside its frequency band.
- **Practice** uses generated English meaning questions, with five questions by default. It saves your answers in the same profile as tests and shows their score in the usual result view. It can ask up to 20 questions, selecting at most one target word from each topic. `--seed` repeats the same selection. The run does not assign an overall vocabulary level.
- **Hints** are recorded when opened, even if you hide them. The summary separates correct answers by whether the hint was opened. A dash means there were no responses in that group. Opening a hint has no point penalty and by itself does not put a word on the revisit list.

| Action | Mouse | Keyboard |
|---|---|---|
| Pick a profile action or test mode | Click the row to continue immediately | Press its number or use Up/Down and Enter |
| Select or change an answer or rating | Click a row | Press its number |
| Deselect | Click the selected row again or Clear | Repeat the number or press F3 |
| Write an explanation | Click the input and type | Type directly |
| Show or hide a hint | Click Hint | F2 |
| Clear a draft | Click Clear | F3 |
| Confirm | Click Submit | Enter |
| Leave without completing | | Ctrl+C |

Mouse handling depends on the terminal. Use `--plain` for simple prompts. Enter a number or an explanation and press Enter to submit. Type `/hint` to print a hint. Small terminals automatically use plain prompts.

## Review or continue

Each round is saved before its result appears. The summary covers the current round. Explain and daily practice show self-ratings. Choose shows the correct fraction for each band. A perfect sample leaves the upper limit of recognition unknown.

| Action | Shortcut | What happens |
|---|---|---|
| Review | R | See missed or uncertain responses first, then the rest. A matching choice and reference appear once. |
| Previous or next | Left or Right | Move through the answers. |
| Back | B | Return to the summary. |
| Continue assessment | C | Start a separate round using fresh questions from the same test series. |
| Exit | X | Leave the summary in the terminal. |

Plain mode prints all review details together. To read an older result or continue later, substitute its ID for `latest` below. The word `latest` refers to the most recently completed run in the selected profile.

```text
vocab results show latest
vocab results show latest --details
vocab test --continue latest --count 5
```

Continue is available for human tests with questions remaining. It uses the original mode and response language. Supply the original `--pack` for a custom pack. New tests save an explicit band restriction. Older records lack this setting and can continue across bands. Each follow-up stores its parent and series IDs. The CLI skips item IDs from all retained rounds in that series. Removing a round can make its items available again. A new `vocab test` starts a separate series.

The next round uses the current command's count or the profile default, capped at the remaining pool. After a perfect Choose round it prioritizes the least frequent ranked items available. Otherwise it reserves up to half the round, rounded up, for bands with incorrect or uncertain answers and draws the rest across available bands. Explain continues with balanced sampling. These are proposed sampling rules. Book frequency alone cannot establish question difficulty. See the [grading proposal](DOCS/VOCABULARY_LEVEL_TEST_PLAN.md#proposed-grading-method).

## Learn every day

```text
vocab learn today
vocab learn today --band 4 --count 5
vocab learn today --dictionary
```

Today's session starts with due reviews across bands, then draws new words up to the day's target. Each explanation gets immediate feedback and a self-rating. The default target is three new words per local calendar day. Repeating a session on the same day counts words already introduced toward that target. A band filter applies to new words.

**Got it** schedules a review in 3, 7, 14 and then 30 days on successive occasions. **Partly**, **Missed** or **Not sure** schedules tomorrow and resets the streak. Completed tests never change the schedule.

Use `--dictionary` to expand the daily pool beyond the pilot items. This reads the local OEWN archive and can take a few seconds. It uses ranked headwords with a dictionary example containing the word. Dictionary examples and meanings are unedited and may include specialist or adult vocabulary. These cards return for scheduled reviews even without the flag. They stay out of assessment sampling.

## Manage a profile

```text
vocab profile show
vocab profile create "~/MyVocabulary"
vocab profile open "~/MyVocabulary/profile.json"
vocab --profile "~/MyVocabulary" results list
vocab results show RUN_ID
vocab results show RUN_ID --details
vocab results export RUN_ID ./saved-run.json
vocab results remove RUN_ID --yes
```

Use the 32-character ID printed after a run or returned by `results list`. Export requires a new destination. Removal permanently deletes the selected record and rebuilds affected learning progress from the remaining records. To back up or move your data, close the CLI and copy the entire profile folder. Restore by opening the copy. An individual export is for reading or sharing.

The [registry locations](DOCS/TASKS/TASK-ORDER_VOCABULARY_LIBRARY_AND_CLI_SELF_TEST.md#user-profile-and-run-records) hold paths only. The profile contains the following files.

- `profile.json` stores the profile ID, settings (`test_count` and `daily_new`), and run index. Use positive integers for the two settings.
- `results/<id>.json` stores a snapshot of the questions, answers, data versions, hints, feedback and results.
- `learning/<language>.json` stores daily review dates and progress.
- `sessions/<id>.json` holds private, unfinished automation sessions, including scoring information. Only send the public questions to the respondent.

An interrupted interactive session discards unsubmitted work. During a save or deletion, a temporary `.pending.json` file allows the next profile command to finish the change. Keep profile folders and exported answers outside public repositories.

## More information

- [JSON sessions and additional language packs](DOCS/CLI_PROTOCOL.md)
- [Assessment plan and limitations](DOCS/VOCABULARY_LEVEL_TEST_PLAN.md)
- [Task order and proposed defaults](DOCS/TASKS/TASK-ORDER_VOCABULARY_LIBRARY_AND_CLI_SELF_TEST.md)
- [Open English Wordnet 2026 and Princeton WordNet attribution](DATA/dictionaries/oewn/2026/DATASET.md) and [licence notice](DATA/dictionaries/oewn/2026/WNDB_License.txt)
- [Google Books frequency data and transformations](DOCS/FREQUENCY_DATA.md)

The result describes the sampled meanings in the selected mode. It cannot establish overall language proficiency, a CEFR level or a total vocabulary size.
