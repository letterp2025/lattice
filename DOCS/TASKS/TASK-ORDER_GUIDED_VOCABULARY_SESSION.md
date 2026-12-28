# Task order 05 • One Learn today action in every Lattice submodule

**Accepted direction** Lattice is a general learning app. Start with **Lattice → English → Vocabulary → Learn today**. Each submodule has exactly one learner command, **Learn today**.

**Status** Implemented. Runtime and learner review are pending. The examples below illustrate the flow. The initial answer format and counts remain proposed defaults.

## Implementation notes

[App navigation](../../vocabulary_machine/app.py) owns the subject list, profile and history. [Vocabulary](../../vocabulary_machine/vocabulary.py) owns settings, selection, dictionary lookup and the plan. [Terminal controls](../../vocabulary_machine/terminal.py) support clicks, keys and plain prompts. The [user guide](../../README.md) describes the command transition.

**AI suggestion, implemented** Save settings by language under the profile's vocabulary settings. A series selected from History temporarily overrides the plan until it is cleared or completed. The next round requires Learn today. Preserve the existing review files and record kinds for compatibility. No new grading method is included.

## Creator direction

> Let us go with lattice -> learn this specific which is english -> other submodule which is vocabulary
>
> lattice is a general learning app

> I only want one command per each submodule "learn today" I dont want another different command

> I want to know what method test it is using clearly

> Can you design this properly so that the user does not need to remember hundreds of commands

> Rename the test... is test identifying what vocab level you are ? test and learn today is the same thing if you are going to look at it properly

## Proposed navigation

The learner types `lattice` once. Everything after that happens inside the app. Selecting a subject opens its submodules. Selecting a submodule shows today's plan with **Learn today** in focus. A learner can click it or press Enter. There is no second command to type.

```text
LATTICE
What would you like to learn?

  1  English

  History    Profile    Exit
```

```text
LATTICE  ›  English
What would you like to work on?

  1  Vocabulary

  Back
```

```text
LATTICE  ›  English  ›  Vocabulary

10 questions  ·  Saved question bank

 > 1. Learn today
   2. Answer format   Multiple choice

   3. Settings
   4. Session history
   5. Look up a word

Esc Back    Home    D Details
```

**Implemented compact plan.** The interactive screen shows the count and source once. Scheduled sessions show due and new counts. Select Details by mouse or press D for availability, feedback, review timing and any session notes. Returning keeps the prepared questions. Back and Home remain clickable in the footer. Plain prompts keep the full text and numbered navigation.

The Vocabulary plan groups **Learn today**, **Answer format** and **Look up a word** together at the top. Settings and Session history follow below.

The numbers above are illustrative. Calculate the counts from the active profile. **Back** goes up one level and **Home** returns to the subject list. After a session, return to the current submodule with updated counts. History, Profile, Settings and Lookup are utilities. They never start a different kind of lesson.

Show English and Vocabulary as explicit choices even while they are the only ones available. Add other subjects or submodules when they have usable material. Only Vocabulary owns word meanings, dictionary lookup and frequency bands. A future subject can have its own content and answer formats under the same **Learn today** action.

## Proposed vocabulary settings

Put the method in plain view before the first question and repeat it in the results. A learner who likes the displayed plan can begin immediately. **Settings** edits that plan in place. It has no separate Start button.

| Question method or word source | Explanation shown in Settings | Answer format |
|---|---|---|
| Saved question bank | Sample finished questions saved in the selected language pack. The English pack currently has 40. | Multiple choice or Explain |
| Matched meaning builder | Assemble questions offline from prepared groups of related meanings and shared sentence patterns. Use one target per topic, up to 20 per round. | Multiple choice or Explain |
| Dictionary example cards | Expand the daily word pool using local dictionary definitions and examples. This is a card source with no reviewed distractors. | Explain |

**Explain these methods** can give more detail inside Settings. Some matched study material was authored with AI in advance. Lattice assembles those questions from saved meaning groups and sentence patterns. It can also extract dictionary cards for explanations. All methods work offline without a running AI model. See the [question methods document](../QUESTION_METHODS.md) for the current method definitions and code map.

**Proposed starting settings** Use the Saved question bank, Explain and scheduled reviews, with the profile's daily target of three new words by default. The learner can change the answer format directly on the Vocabulary plan and change both the question method and answer format in Settings.

| Setting | Effect |
|---|---|
| Multiple choice | Pick one of three meanings or **Not sure**. Show accuracy and answer review at the end. Record hints without a point penalty. |
| Explain | Write an explanation, compare with the reference and rate it. With scheduling on, do this after each word. With scheduling off, collect all explanations first. |
| Scheduled reviews on | Present due words first. **New words per day** sets the daily target. Subtract words already introduced today. Self-ratings schedule the next review. |
| Scheduled reviews off | **Questions this round** sets the length. Save answers and results. Keep existing due dates. |
| Frequency | Offer a band filter where supported. Band 1 means most common. During scheduled learning the filter applies only to new words. |

**Proposed first release** Reuse the supported combinations below. Changing a source updates the visible plan before the learner starts. Show the reason for a fixed setting in place. Keep the learner's previous compatible settings when switching back.

- Saved question bank with Explain allows scheduling on or off. With Multiple choice, scheduling is off. For unscheduled rounds use the profile's round size, initially ten.
- Matched meaning builder allows Multiple choice or Explain and leaves review dates unchanged. Start with five questions. A learner can repeat a selection using an optional seed in Settings.
- Dictionary example cards use Explain with scheduling on. Previously introduced dictionary cards still appear when due, even if the new word source changes to Saved question bank.

Example after selecting Matched meaning builder and Multiple choice in Settings, with two scheduled reviews still pending.

```text
LATTICE  ›  English  ›  Vocabulary

Today                5 questions
Question method      Matched meaning builder
Answer               Multiple choice
Feedback             Score and answers at the end
Scheduled reviews    Off · 2 words still due today

  [ Learn today ]

  Settings    History    Look up a word    Back
```

## Session and results

1. Offer Create or Open when a profile is needed on first use or the saved location is unavailable. Return to the selected subject and submodule after setup.
2. Support clicks, number keys, arrows, Enter and Back. Keep Hint and Clear available when answering. Provide equivalent text prompts in small terminals and plain mode.
3. Show the selected method and progress during the session. Save one indexed JSON record per completed round. Back from Settings cancels edits. Leaving an unfinished round preserves earlier results.
4. Report what happened in the round, for example “8 of 10 meanings recognized” or “3 words reviewed · 2 due tomorrow”. Show self-ratings and hint use separately. These results cannot identify an overall vocabulary level. User-level grading is halted. See the [historical grading proposal](../VOCABULARY_LEVEL_TEST_PLAN.md#halted-grading-proposal).
5. Let the learner review answers and return to Vocabulary. If a predefined series has fresh questions, offer to use them in the next **Learn today** plan following the [continuation rules](TASK-ORDER_FOLLOW_UP_ROUNDS.md). Generated sets may repeat words. History can load a compatible prior series into the plan without typing an ID. Only **Learn today** starts the round.
6. When scheduled work is complete, show the next review date when available. Keep **Learn today** visible with an explanation if there are no words left. Settings can raise the daily target or change the source. Show available counts and avoid empty runs.

## Implementation sequence

1. **App navigation.** In [cli.py](../../vocabulary_machine/cli.py) and [terminal.py](../../vocabulary_machine/terminal.py), launch the subject selector when `lattice` runs interactively. Use a shared list of available subjects and submodules. Give each submodule one entry for **Learn today**. Keep vocabulary data loading inside Vocabulary. Print brief usage without prompting when input is redirected and no action was supplied.
2. **One learner command.** Route the on-screen action and the existing `learn today` invocation to the same guided workflow. If subject or submodule context is missing, obtain it through the selectors. Retire standalone interactive `test` and `practice` from learner menus, help and examples. For an old invocation, explain how to reach **Learn today** without silently starting a different session. Keep the [external JSON protocol](../CLI_PROTOCOL.md) and [question review tools](../OFFLINE/STUDY.md) available to their existing callers.
3. **Vocabulary delivery.** Use one session configuration for the displayed plan and the actual round. Route settings to the current word selection, [matched questions](TASK-ORDER_OFFLINE_QUESTION_GENERATION.md), scoring and scheduling functions. Avoid holding profile locks while waiting for input.
4. **Profiles and history.** Use one profile across subjects. Identify the subject and submodule in new records, alongside the target language where applicable. Keep progress scoped to the selected subject and submodule. Read existing English vocabulary history and review dates in place. Preserve run kinds, series IDs, underlying source credits, versions and seeds. Show an unknown source when older records lack evidence. Home history spans subjects. Submodule history opens filtered to that submodule.
5. **Documentation.** Lead the [README](../../README.md) and interactive help with the single launch command and the English → Vocabulary → Learn today path. Document the old command transition and put automation and contributor tools in their reference guides.

## Acceptance checks for implementation

- [ ] A new learner who knows only `lattice` can select English, open Vocabulary, see the method, complete **Learn today** and reopen the result.
- [ ] Each submodule has exactly one study action. No learner screen asks a user to choose between Test, Practice and Learn today. Changing settings never starts a round.
- [ ] A second subject with a sample submodule can use the same navigation without loading English vocabulary content or sharing vocabulary progress.
- [ ] Changing the question method and answer format updates the displayed plan and keeps the same **Learn today** action. Pending due dates survive.
- [ ] Two due words plus a daily target of three with one already introduced produce four prompts. A second visit after completion adds no duplicate daily words.
- [ ] History shows the source and answer format. Older profiles, series continuation, dictionary reviews, external JSON sessions and offline operation still work.
- [ ] Mouse, keyboard and plain prompts cover the same journey. Back, interrupted sessions, missing data and exhausted pools have clear outcomes.
- [ ] Observe a first-time learner using only the launch command. Before their first answer, check whether they can explain where the questions came from, how feedback works and whether review dates will change.
