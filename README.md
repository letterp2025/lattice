# Lattice

Lattice is a learning app. It starts with vocabulary, with room to grow into broader language study and other subjects. The name pairs with a lettuce logo, a play on mixing up the two words.

Open **Lattice** with one command.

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

**Total** shows how long you have viewed this spelling in Explore Graph across visits, meanings and restarts. The interactive graph saves time every second and when you leave a word. Search, details, branch selection, typing and self-rating pause the timer. Running `preview_graph.py` directly uses your active Lattice profile. Automated captures use temporary profiles.

In **English → Vocabulary**, click **0. Explore Graph** or press **0**. The tree starts at *forest*. Enter on the Vocabulary menu still starts **Learn today** when available. Browsing uses the local English dictionary. The active profile records each opened spelling and its viewing time in `learning/explore-en-oewn-2026.sqlite3`; this does not change Learn today review dates or test results.

Under **What can it include?**, open **tree** to explore its parts. Or follow **camping → shelter → architecture**. A small **· topic** marks a connection written for Lattice. Eight starter groups connect specific dictionary meanings. Press **D** to see the dictionary relationship or topic name and the selected word’s definition.

Headings adapt to the word you’re exploring. From *forest*, **What might you hear in a forest?** leads to *rustle*, *chirp* and *crackle*. Open *chirp* and the same group invites you to **Imagine the sounds of the woods…** with a path back to *forest*. All headings come from local language files.

Opening a word shows its definition and first connection group. The remaining groups appear automatically, one every 0.8 seconds. Any key or click stops the sequence so the tree does not move while you act. On wider terminals, press **N** or click **Show remaining now**; on the compact layout, press **N** or click **N Show rest**. The compact text fallback does not animate; choose **Show remaining groups now** to display all groups immediately. Back restores the previous word and its reveal progress, then resumes the sequence if groups remain.

The upper panel shows the open word and its definition. Navigation shortcuts appear beside the progress count, or above the word panel on small terminals. Test and History sit directly below the word. Related words appear in a separate panel below the controls. Only the branches scroll as you navigate.

The top of the graph shows how many distinct dictionary spellings you have opened and the percentage explored. Word buttons use the spelling-wide profile record: the New color means you have never opened that spelling; the Seen color means you have. This color is shared across the spelling's meanings and does not change when you self-rate one meaning. **D** shows the full opening count, time and recall history for the current meaning.

Press **T** or click **T Start test** beside History to keep exploring the same tree with definitions hidden. Follow links, search or change meanings freely. Press **T** again or click **T Exit test** to restore definitions.

To check a word, click the answer field above the branches or press **E**. Type your explanation, then press **Enter** or click **Show definition**. The control panel compares the two texts. Use Up and Down to read longer answers. Only now do the four rating buttons appear. Click one or press **1 Missed**, **2 Not sure**, **3 Partly** or **4 Got it**. **Esc** cancels without saving.

Choosing a rating saves your explanation, self-rating, meaning and timestamp in your local profile. The graph hides the definition and shows **Saved rating**. Continue browsing in Test mode or choose **E Try again**. Press **H** in either mode to review this word's checks across all meanings, newest first. Older versions kept rating totals without answer text. History identifies these earlier checks separately.

Click a word to open it. Use ↑ and ↓ to choose a branch, ← and → to highlight a word, and Enter to open it. Click **+5 more** to see the remaining five words in a group of eight, or press **+** for the entire branch. **R** picks a random word from the selected branch. **M** changes the meaning, **D** shows details, and **/** searches by spelling or prefix. **Esc** retraces your path and **Q** closes the tree. Small windows and plain mode use numbered menus.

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

- `profile.json` stores the profile ID, initial counts, saved Vocabulary settings by language and the run index.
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
