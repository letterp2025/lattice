# Run an offline question study

**Tested**  The [first evaluation](EVALUATION.md) covers generation, automated checks and simulated review. Independent human evidence is pending. The process below is proposed for the first human trial. The coordinator should keep the report, this repository and the answer keys away from reviewers and learners until their responses are recorded.

## Reproduce the batch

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

> For each word, read the sentence and mark every defensible meaning. Edit only three fields in each question. Set `defensible` to an array such as `["a"]`, `["a","c"]` or `[]` if none fit. In `reasons`, write a short explanation for each of a, b and c. For each wrong meaning, describe what could make it attractive and what rules it out. Set `concerns` to a description of any ambiguity, giveaway, implausible alternative or confusing sentence. Use an empty string `""` if there are no concerns. Leave out names and personal details.

Return the completed worksheets to the same folder under their original names. The reveal commands validate the prompts and preserve the initial responses separately.

```powershell
.\.venv\Scripts\lattice.exe drafts reveal $study --slot 1
.\.venv\Scripts\lattice.exe drafts reveal $study --slot 2
```

Give each reviewer only their matching `check-1.json` or `check-2.json` with the licence notice. They should compare the intended meaning, sense and hint with their own worksheet and set each `verdict` to `"pass"` or `"hold"`. Pass only if the intended answer alone fits, both wrong answers are tempting for a clear reason, and neither the hint nor the wording gives away the answer. Return these files to the same folder. Leave the locked files untouched.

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

Only share the sanitized aggregate report after inspection. Keep raw reviews, learner comments and trial files outside the repository. The software cannot approve a scored release. The [task order](../TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md) defines the evidence needed before a separate reviewed pack update.
