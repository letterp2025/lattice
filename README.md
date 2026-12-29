# Lattice

Lattice is a learning app. It starts with vocabulary, with room to grow into broader language study and other subjects. The name pairs with a lettuce logo, a play on mixing up the two words.

## License

Original Lattice code and project-authored materials use the MIT License. Third-party datasets and their derived records keep their own license terms and attribution; see [third-party notices](THIRD_PARTY_NOTICES.md).

Open **English → Vocabulary → Explore Graph** directly with your active profile. Press **Q** to return to the terminal.

```powershell
.\.venv\Scripts\lattice.exe english vocabulary explore
```

To open the **Lattice** home menu, run the following command.

```text
lattice
```

Select **English → Vocabulary → Learn today**. Each submodule has one study action. The Vocabulary screen shows the session size and question source. Press Enter to start, or select **Answer format** to switch formats. Click **Details** or press D to see availability, feedback timing and review settings. Use **Settings** to change the plan.

## Start on Windows

From the repository root in PowerShell, use Python 3.11 or newer. Run the first two commands once.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\lattice.exe
```

On macOS or Linux, create the environment with `python3 -m venv .venv`, then run `.venv/bin/python -m pip install -e .` and `.venv/bin/lattice`. Activate the environment or use the executable's full path.

On first use, click **Create a new profile** or **Open an existing profile**. Type or paste a folder path, then click **Create** or **Open**. Leave the field empty when creating a profile to use the suggested folder under your home directory. You can also open a profile by entering the path to its `profile.json`. The same choices appear if the saved profile goes missing.

## Vocabulary

### Vocabulary in my writing

Choose **English → Vocabulary → Vocabulary in my writing** or run the following command from the checkout.

```powershell
.\.venv\Scripts\lattice.exe english vocabulary writing
```

Choose **Add folder** for each folder of your own English writing. **Analyze my writing** saves the list in the active profile and produces one combined report. **Remove folder** only changes the list. Choose **Save folders and go back** to save edits without scanning. To override the list for one scan, append `--root "D:\Journals" --root "D:\Notes"`.

The scanner reads UTF-8 `.txt` and `.md` files in subfolders. Overlapping folders count each path once. Markdown headings and link labels count. Code and link destinations are skipped. Press Ctrl+C during scanning to cancel.

Search the word table to see how often each form appeared and how many files contained it. Each scan saves a separate snapshot in Session history. The saved list can contain private names and topics. Source passages and file paths stay out of the report. Word use in this sample gives partial evidence of vocabulary in writing. Topics, sample size and quotations can change the counts.

In **Explore Graph**, press **U** twice from Word to open **My Writing**. It shows your latest saved scan. Both interactive views hide common English words like *the* and *and* by default. **Show all** restores every form. In My Writing, use **F** for that switch, **/** to search all forms, and **Enter** or a click to open an exact dictionary match.

See [course manifests and counting rules](DOCS/FEATURE_COURSE_MANIFESTS.md) for details.

### Learn today settings

The initial plan uses the **Saved question bank**, **Explain in your own words** and **scheduled reviews**. The proposed daily target starts at three new words. Existing profiles supply their own target. Settings are saved per language in your profile. **Back** discards edits. **Save settings** returns to the plan.

| Settings → Question method | What Lattice does | Answer format and reviews |
|---|---|---|
| Saved question bank | Samples 40 English items written in advance, eight per frequency band | Choose multiple choice or Explain. Explain can use scheduled reviews. |
| METHOD-JUST-CREATE-IT-ONE-BY-ONE | Uses static OEWN reference data for all 136,018 word/POS records, including unranked words | Multiple-choice coverage is still 41/136,018. Explain data exists for every item but does not count as completion of the all-word multiple-choice test. No scheduled reviews. |
| Matched meaning builder | Assembles questions offline from prepared meaning groups and shared sentence patterns. Five questions by default, up to 20, one per topic. | Choose multiple choice or Explain. This method leaves review dates unchanged. |
| Dictionary example cards | Adds local Open English Wordnet definitions and examples to daily word learning | Explain with scheduled reviews. The current cards have no reviewed distractors for multiple choice. |

The method and answer format are separate choices. The current answer format appears as a button on the Vocabulary plan. Click it to choose Multiple choice or Explain. Lattice saves this preference in your profile. Multiple choice means selecting among three meanings or **Not sure**. Explain means writing the meaning in your own words. The matched builder supports either format. Dictionary example cards currently support Explain. The existing one-by-one OEWN bank has reference data for all words and 41 multiple-choice items. Its proposed expansion to multiple choice for every dictionary entry was rejected. A new vocabulary design is proposed in the task order, but is not implemented yet: dictionary-backed Explain exploration would track how much of the available word inventory you have explored without AI, while multiple-choice questions would be generated with AI during each run. All current methods work offline. Some matched study material was authored with AI in advance, while the app assembles each round locally. Open **Settings → Question method → Explain these methods** for details. Matched questions may repeat across rounds. Leave the seed blank for a random selection or use a seed from Session history to repeat a set. The answer order can still change.

**Explain** lets you write a meaning and compare it with a reference. Rate your own explanation after each word when reviews are on, or after all responses when reviews are off. The explanation language tag records your choice without translating your answer.

**Choose** offers three meanings and **Not sure**. The result counts correct answers across all questions and shows the answers by frequency band. Band 1 contains the most common words in the frequency list. An opened hint is recorded even if you hide it. Hints carry no point penalty.

## Explore Graph

In **English → Vocabulary**, open **0. Explore Graph** to explore the OEWN dictionary as a 2D canvas. Each word card shows the selected OEWN meaning, part of speech, profile-backed exposure time, opening count and saved recall rating. The top counter tracks distinct spellings opened out of 128,063. Word node colors show the spelling-wide New or Seen state; they do not indicate that you know the meaning.

Explore restores the active profile’s open meaning, last visible page and cursor. You can move to another page and quit without opening another word. New profiles start on the **Word** map at (0, 0). Press **I** for map details, **G** for shared words, **B** for batch size and **Z** to reset. Press **L** for the full stored list or press it again to restart the map. **OEWN** keeps its own fixed pages. See the [navigation guide](DOCS/FEATURE_NAVIGATION.md) for the shared builder and incoming index. Each candidate is an exact OEWN sense ID ranked by the offline E5 builder. The graph displays the stored candidates without filtering or reranking. Press **X** to cycle through Word, OEWN, Gloss and Example. **OEWN** shows explicit dictionary relations; the legacy AI-authored topic groups remain in the tree comparison and are not mixed into the JSON neighbor list. Press **V** to shuffle candidate placement and return to rank order; **P** moves among prepared meanings. The repository tracks three full-candidate source records. This working copy has a locally generated pack for all 107,535 senses; the remaining files are gitignored and are not included in a clean checkout. Without those files, the canvas reports a missing record; use **R** for a random meaning or **/** to search. E5 suggestions are model-suggested neighbors, not verified synonyms or other named dictionary relations. Arrow keys select words and cross to the next page when no word remains in that direction. Click an edge arrow to move a full page. **Tab** and **Shift+Tab** select a node; on the map a click selects a node and **Enter** or a second click opens it. **Esc** returns to the previous page or word, and **Q** closes Explore Graph. **D** shows details for the selected node. Repeated spellings show a short part-of-speech and meaning number so different OEWN senses remain distinct.

Press **M** or click **All N meanings** on the word card to expand every OEWN meaning for that spelling. The active meaning is marked. Scroll with Up/Down, Page Up/Down or the mouse wheel; Enter or a click opens that exact sense. The collapsed card previews up to four meanings when space allows. Test mode hides all definitions until the learner chooses to compare.

Press **T** or click **T Start test** to keep exploring with definitions hidden. Click the answer row or press **E** to type an explanation. Press Enter to show the definition, compare it with the explanation, and choose **Missed**, **Not sure**, **Partly** or **Got it**. Only the learner's explicit rating is saved. Press **T** again to return to Explore mode. **H History** shows saved answers and ratings across the spelling's meanings. **Esc** leaves an unfinished answer without saving.

Total viewing time and opening count persist in the active profile across meanings and restarts. Search, typing, details and self-rating pause the timer. These are exposure records, not measures of mastery. Recall checks are stored per OEWN meaning and do not change New/Seen node colors or Learn today results.

`preview_graph.py` still opens the tree comparison directly. `preview_canvas.py` captures the fixed nine-page layout review. `capture_navigation.py --capture build/neighbors` records scripted Explore Graph sessions with temporary profiles. The repository default data location is `DATA/languages/en/vocabulary/relationships/oewn-2026/`. A custom folder is saved on the active profile for English/Vocabulary. See the [Explore Graph Canvas task order](DOCS/TASKS/TASK-ORDER_EXPLORE-GRAPH-CANVAS.md) for the module list, build commands and remaining quality work.

## Controls

| Action | Mouse | Keyboard |
|---|---|---|
| Open a menu item | Click the row | Number or Up/Down and Enter |
| Select an answer or rating | Click the row | Number or Up/Down |
| Deselect | Click the selected row again | Repeat its number |
| Show or hide a hint | Hint | F2 |
| Clear a draft | Clear | F3 |
| Confirm an answer | Submit | Enter |
| Go back or leave an unfinished round | Back or Leave without saving | Esc |
| Return to the subject list | Home | Home where shown |

The interactive screens center their content as the terminal resizes. Longer menu entries wrap under their labels. Mouse handling depends on the terminal. Use the optional `--plain` flag for text prompts. Small windows and long questions can switch to text prompts automatically. Enter a number or explanation, then press Enter. Use `/hint` for a hint or `/back` to leave a round. Ctrl+C interrupts the app.

## Review or continue

Each completed round is saved before its summary opens. **Review** shows missed and uncertain answers first. Use Left and Right to browse, then Back to return to the summary. Enter returns to Vocabulary with updated counts. Plain mode prints all answer details together.

**Session history** on Home lists sessions across subjects. Inside Vocabulary it shows only this submodule. Select a result to reopen it. Older results with insufficient information show an unknown source.

After a predefined round with reviews off, **Plan fresh questions** loads the next selection into Vocabulary. You can also do this from a compatible human result in Session history. Check the plan and select **Learn today** to begin. Clear the series selection to return to your saved settings.

The series keeps its original language, answer format, pack versions and any recorded frequency filter. It skips all items in retained rounds of the same series. A new unscheduled round defaults to ten questions, capped at the available pool. After a perfect Choose round, the next selection prioritizes less frequent words. Otherwise up to half the questions target bands with missed or uncertain answers. Explain samples across bands. These sampling rules remain proposed.

## Learn every day

Today's session starts with due reviews across bands, then draws new words up to the day's target. Each explanation gets immediate feedback and a self-rating. The default target is three new words per local calendar day. Repeating a session on the same day counts words already introduced toward that target. A band filter applies to new words.

**Got it** schedules a review in 3, 7, 14 and then 30 days on successive occasions. **Partly**, **Missed** or **Not sure** schedules tomorrow and resets the streak. Rounds with reviews off leave all due dates in place.

Select **Dictionary example cards** to expand the daily pool. This reads the local OEWN archive and can take a few seconds. It uses ranked headwords with a dictionary example containing the word. Dictionary examples and meanings are unedited and may include specialist or adult vocabulary. These cards return for scheduled reviews even after switching back to the Saved question bank. If you finish early, the plan shows the next review date when available. You can raise the daily target in Settings.

## Command transition

The former interactive `test` and `practice` commands now point to **Settings**. Choose **Saved question bank** for the fixed items or **Matched meaning builder** for locally assembled questions. Then select **Multiple choice** or **Explain in your own words** where the method supports both. The existing `learn today` shortcut opens the same guided flow. `vocab` remains a launcher alias. Lattice uses the original Vocabulary Machine registry to find existing profiles.

For automation see the [JSON protocol](DOCS/CLI_PROTOCOL.md). Contributors can use the [question study guide](DOCS/OFFLINE/STUDY.md) and [matched question report](DOCS/OFFLINE/MATCHED/EVALUATION.md).

## Manage a profile

Use **Profile** on Home to find the active folder or switch profiles. The following optional utilities support backups and record management.

```text
lattice profile show
lattice profile create "~/MyVocabulary"
lattice profile open "~/MyVocabulary/profile.json"
lattice --profile "~/MyVocabulary" results list
lattice results show RUN_ID
lattice results show RUN_ID --details
lattice results export RUN_ID ./saved-run.json
lattice results remove RUN_ID --yes
```

Use the 32-character ID printed after a run or returned by `results list`. Export requires a new destination. Removal permanently deletes the selected record and rebuilds affected learning progress from the remaining records. To back up or move your data, close the CLI and copy the entire profile folder. Restore by opening the copy. An individual export is for reading or sharing.

The [registry locations](DOCS/TASKS/TASK-ORDER_VOCABULARY_LIBRARY_AND_CLI_SELF_TEST.md#user-profile-and-run-records) hold paths only. The profile contains the following files.

- `profile.json` stores the profile ID, saved Vocabulary settings, the run index and optional learning-data folder overrides such as `data_paths.relationships.english.vocabulary`.
- `results/<id>.json` stores a snapshot of the questions, answers, data versions, hints, feedback and results.
- `learning/<language>.json` stores daily review dates and progress.
- `sessions/<id>.json` holds private, unfinished automation sessions, including scoring information. Only send the public questions to the respondent.

An interrupted interactive session discards unsubmitted work. During a save or deletion, a temporary `.pending.json` file allows the next profile command to finish the change. Keep profile folders and exported answers outside public repositories.

## More information

- [JSON sessions and additional language packs](DOCS/CLI_PROTOCOL.md)
- [Assessment plan and limitations](DOCS/VOCABULARY_LEVEL_TEST_PLAN.md)
- [Question methods and code map](DOCS/QUESTION_METHODS.md)
- [Learn today task order](DOCS/TASKS/TASK-ORDER_GUIDED_VOCABULARY_SESSION.md)
- [Open English Wordnet 2026 and Princeton WordNet attribution](DATA/dictionaries/oewn/2026/DATASET.md) and [licence notice](DATA/dictionaries/oewn/2026/WNDB_License.txt)
- [Google Books frequency data and transformations](DOCS/FREQUENCY_DATA.md)

The result describes the sampled meanings in the selected mode. It cannot establish overall language proficiency, a CEFR level or a total vocabulary size.
