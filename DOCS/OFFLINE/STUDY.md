# Run an offline question study

**Tested**  The [first evaluation](EVALUATION.md) covers generation, automated checks and simulated review. Independent human evidence is pending. The process below is proposed for the first human trial. The coordinator should keep the report, this repository and the answer keys away from reviewers and learners until their responses are recorded.

## Use practice questions or prepare a review

The [matched question method](MATCHED/EVALUATION.md) is available through the main app's saved `lattice practice` command. It gives an item-level score and stores the run in the active profile. The blind review and learner pilot in this guide evaluate question quality before questions are added to the scored assessment pack.

Run a practice session with `lattice practice`. It uses the mouse or keyboard, saves the completed run to the active profile and opens the usual summary and answer review. Add `--plain` for simple prompts. Omit the seed to get a fresh selection. A session allows up to 20 questions, one per topic. A fixed seed repeats the selection.

```powershell
.\.venv\Scripts\lattice.exe practice --seed 42 --count 5
```

For question development, create a private study outside Git in a new folder. The same folder holds both review slots. Keep it separate from personal profiles.

```powershell
$study = Join-Path $HOME "LatticeStudies\matched-42"
.\.venv\Scripts\lattice.exe drafts generate $study --method matched --seed 42
.\.venv\Scripts\lattice.exe drafts report $study
```

Continue with [independent review](#independent-review). Only send the assigned worksheet, licence and instructions to each reviewer. The coordinator can use the report to identify missing evidence. The commands below for older experiments reproduce their separate batches.

## Reproduce the first batch

After [installing Lattice](../../README.md#start-on-windows), run these commands from the repository root in PowerShell. Choose a new private directory outside Git for every study. The commands leave the active profile and saved assessments alone.

```powershell
$study = Join-Path $HOME "LatticeStudies\oewn-42"
.\.venv\Scripts\lattice.exe drafts generate $study --seed 42 --per-band 10
.\.venv\Scripts\lattice.exe drafts report $study
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The default uses dictionary siblings and the evaluation partition. Use `--development` with a different folder for tuning. The private `skips.json` contains band, part of speech, word, sense and skip reason for each skipped attempt. Drafts include the alternative sense IDs and proposed distinctions. The [snapshot](drafts.json) and [initial report](REVIEW.md) preserve the first run.

### Try the proposed contrast method

To reproduce the [contrast experiment](CONTRASTS/EVALUATION.md), use a separate folder. Continue with the same review and pilot commands below.

```powershell
$study = Join-Path $HOME "LatticeStudies\contrasts-42"
.\.venv\Scripts\lattice.exe drafts generate $study --method contrasts --seed 42 --per-band 12
.\.venv\Scripts\lattice.exe drafts report $study
```

The default cap for contrasts is 12 questions per band. The generator selects complete sets of three and may leave slots empty for other caps. Each meaning is the key once per set. Evaluate each sentence on its own even when the options look familiar. The pilot requires the whole group to pass review. Each participant sees at most one member of each group across visits, with repeats recorded separately. Keep the same anonymous participant number within the study.

## Independent review

Assign one slot to each of two independent reviewers. Give each person only their own `blind-1.json` or `blind-2.json`, the accompanying `WNDB_License.txt` and the instructions below. The worksheets shuffle items and choices separately, capitalize the first letter and add terminal punctuation for consistent presentation. Neither the labels nor the answer keys appear in the worksheets. Keep reviewers separate and collect both initial responses before either reveal.

Reviewers with Lattice installed can work in a private folder containing only their own files. Use your assigned number in the filename. The review command never needs the coordinator's drafts. Use `--count 5` for short sessions or omit it to finish the worksheet.

```powershell
lattice drafts review .\blind-1.json --count 5
```

Click every defensible meaning, then confirm. Choose **None fit** if appropriate. Keyboard users can toggle choices with 1–3 and finish with 4. With `--plain`, enter the letters together or type `-` for none. Explain each option and record any concerns. Each completed question saves immediately. Repeat the command to resume. A partially answered question will restart. Keep a copy of your completed worksheet for the second stage. Leave out personal details. The same review can also be done by hand.

> For each word, read the sentence and mark every defensible meaning. Edit only three fields in each question. Set `defensible` to an array such as `["a"]`, `["a","c"]` or `[]` if none fit. In `reasons`, write a short explanation for each of a, b and c. For each wrong meaning, describe what could make it attractive and what rules it out. Set `concerns` to a description of any ambiguity, giveaway, implausible alternative or confusing sentence. Use an empty string `""` if there are no concerns. Leave out names and personal details.

Return the completed worksheets to the coordinator under their original names. The first reveal validates and locks both sets of initial responses before writing a check sheet. A missing or incomplete second worksheet blocks the first reveal. Use both commands to produce the two check sheets.

```powershell
.\.venv\Scripts\lattice.exe drafts reveal $study --slot 1
.\.venv\Scripts\lattice.exe drafts reveal $study --slot 2
```

Give each reviewer only their matching `check-1.json` or `check-2.json` with the licence notice. They should keep that file beside their own completed blind worksheet and run `lattice drafts review .\check-1.json --count 5`, using their assigned number. Alternatively they can set each `verdict` to `"pass"` or `"hold"` by hand. Compare the intended meaning, sense and hint with the initial responses. Pass only if the intended answer alone fits, both wrong answers are tempting for a clear reason, and neither the hint nor the wording gives away the answer. Return the completed check sheets. Leave the locked files untouched.

Run `drafts report` again. A missed ambiguous control in either slot blocks the whole pilot. Each reviewer must have identified both defensible options for each such control. Review the reasons manually before recruiting learners. The software checks completion and recorded selections. It cannot verify reviewer independence or the reasoning in the text.

## Ungraded learner pilot

Only the held-out batch can enter the pilot. The software requires completed reviews, successful controls and two independent passes for each item with no recorded concern. Previously flagged drafts, deliberately flawed controls and sampled rejects stay out. Authored comparisons must pass the same reviews. Compare generated and authored items within the same band and part of speech when both exist. Report unmatched groups separately.

```powershell
.\.venv\Scripts\lattice.exe drafts pilot $study --participant 101 --count 10
.\.venv\Scripts\lattice.exe drafts report $study
```

Use one anonymous positive number per learner and reuse it on return visits. Reserve this command for human learners. Keep synthetic checks and automated respondents in disposable studies. The pilot prioritizes unseen items, shuffles choices and asks about the learner's reasoning, other possible answers and wording clues. It saves each completed response privately without creating a score or profile record.

**Proposed evidence target**  Aim for 20 independent unhinted first responses per item. The denominator includes Not sure. An earlier hinted attempt prevents a later unhinted repeat from being counted as a first attempt. Numbers for Wrong 1 and Wrong 2 refer to the original draft order regardless of display order.

Investigate unused alternatives, alternatives chosen as often as the key, missing reasons, grammar or length cues and any defended alternative. Check the private explanations for evidence of the intended confusion for each wrong option. A nonempty rationale alone proves nothing. Pause a disputed item, preserve the original study and review any revision in a new version. Compare rejected samples that passed both reviews to find potential false rejections.

Any recorded comment about an alternative or cue pauses the item and its whole contrast group for future visits. Leave those two fields blank if no issue occurred. The prompts also accept “no”, “n” or “none” as a blank answer. Inspect the private comments and start a fresh version for revisions. The matched report counts an item as ready for inspection only after 20 unhinted first attempts, at least one written reason per distractor from a learner who chose it, and more selections for the key than for either distractor. Check the reasons personally. A group that passed review can still contain an ineffective choice.

Only share the sanitized aggregate report after inspection. Keep raw reviews, learner comments and trial files outside the repository. The software cannot approve a scored release. The [task order](../TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md) defines the evidence needed before a separate reviewed pack update.
