# Task order 05 • Start a vocabulary session with one command

**Status** Proposed UX and implementation plan. No implementation or usability testing in this order yet.

## Creator direction

> I want one command. test vs learn today? why do we need to separate that

> I want to know what method test it is using clearly

> Can you design this properly so that the user does not need to remember hundreds of commands

> Rename the test... is test identifying what vocab level you are ? test and learn today is the same thing if you are going to look at it properly

## What the app can tell a learner

Today, `test`, `practice` and `learn today` all ask about word meanings. The commands bundle different decisions about word selection, how to answer and when to see feedback. Only daily learning updates review dates. The [current results](TASK-ORDER_READABLE_RESULTS.md) describe the words in a round. A correct fraction or a self-rating cannot establish a vocabulary level. The [grading proposal](../VOCABULARY_LEVEL_TEST_PLAN.md#proposed-grading-method) remains a separate decision.

## Proposed experience

Use **Vocabulary session** as the learner-facing name. Launch with `lattice`. A returning learner can start in one click or with Enter. The opening screen should answer three questions at a glance. Where did these words come from? What do I do with them? What will the app record?

Illustrative screen for a returning learner with two reviews due and three new words available.

```text
LATTICE     English vocabulary

Today's session                         5 words
2 due for review  ·  3 new
New words       Predefined questions
Your answer     Explain in your own words
Feedback        After each word, rate your answer
Reviews         On · Your ratings set the next dates

  1  Start session
  2  Change session
  3  History
  4  Look up a word
  5  Profile
  6  Exit
```

**Proposed default** Use the existing daily schedule, predefined words and Explain. Start with the profile's daily target, initially three new words, plus due reviews. The priority of Choose versus Explain is still open.

### Change session

Show these choices on one screen. Include the short explanations in both the mouse and text interfaces. Place the current choice first in focus and mark it visibly.

| Question source | What the learner sees | Available answers |
|---|---|---|
| Predefined | Questions written in advance. The English pack currently has 40. | Choose a meaning or Explain |
| Generated | Lattice builds questions offline from prepared groups of related meanings. One word per topic, up to 20 per round. | Choose a meaning |
| Predefined + dictionary | Add words with example sentences and definitions from the local English dictionary to the pool of new words. | Explain |

Below the source, show **Answer**, **Reviews** and the count. Label the count **New words per day** when reviews are on and **Questions this round** when off. Offer frequency band selection where supported. Label bands by frequency with Band 1 most common. Put the repeatable selection seed under optional settings for Generated. Show available counts from the loaded material.

An optional **How questions are made** view should explain that AI helped prepare material in advance. The generator assembles questions from saved meanings and sentence templates. Dictionary expansion draws on local definitions and examples. All three work offline without a running AI model.

- **Choose a meaning** scores one of three meanings or records **Not sure**. Show accuracy and answers after the round. Opening a hint is recorded and retains full credit for a correct answer.
- **Explain** accepts the learner's wording. The learner compares it with the reference and rates it. With reviews on, do this after each word. With reviews off, collect all explanations first.
- **Reviews on** includes due words and schedules the next review. Subtract words already introduced today from the daily target. A frequency filter only affects new words. Include due dictionary cards even if new words come from the predefined pack.
- **Reviews off** saves the result without changing review dates. Use the existing profile round size for predefined questions and five for generated questions by default.

**First release compatibility** Offer reviews on or off for Predefined with Explain. Generated and Predefined with Choose use reviews off. Predefined + dictionary uses reviews on. Explain any fixed settings where they appear. Show the resulting configuration before Start. Never discard due words from the schedule when changing sources.

For example, selecting Generated from the screen above returns to this summary. The learner can see what happens to today's reviews before starting.

```text
Vocabulary session                      5 questions
Source          Generated from related meanings
Your answer     Choose a meaning
Feedback        Score and answer review at the end
Reviews         Off · 2 words still due today

  1  Start session
  2  Change session
```

Keep the other home actions accessible. Back cancels edits. Apply changes only to this session. Returning home after completion refreshes today's counts. Avoid a second prompt asking the learner to pick a command or answer style again.

### From first launch to the next visit

1. Use the existing profile picker on first launch or when the saved location is unavailable. Offer Create and Open. Show the session screen immediately after selection.
2. Show the method and progress while answering. Support clicks, numbers, arrow keys, Enter, Back, Hint and Clear where applicable. Provide equivalent numbered text prompts for small terminals and plain mode.
3. Save one indexed JSON record on completion. Show the source and answer style in the summary and History. Use wording such as “8 of 10 meanings recognized” or “3 words reviewed · 2 due tomorrow”. Keep self-ratings, hint use and correct counts distinct. Avoid proficiency labels.
4. Offer **Review answers**, **Home** and **Exit**. Offer **Continue with fresh words** for eligible predefined rounds using the [existing continuation rules](TASK-ORDER_FOLLOW_UP_ROUNDS.md). For generated rounds offer **New set** and make clear that words may repeat.
5. Let History open prior results and resume eligible series without typing a run ID. Lookup accepts a word and returns to Home. Profile shows the active profile and offers Open or Create.
6. If today's work is complete, show the next review date when available and offer **Change session** for more questions. If the pool is exhausted, show the available count and offer a smaller set or another source. Never create an empty run.

## Implementation sequence

1. **Entry and navigation.** Update [cli.py](../../vocabulary_machine/cli.py) to open the guided screen on interactive launch without a subcommand. Add a plain text launch option. Keep existing direct commands as shortcuts, including the [JSON interface](../CLI_PROTOCOL.md). With redirected input and no command, print brief usage and return without waiting for input.
2. **Session setup.** In [terminal.py](../../vocabulary_machine/terminal.py), build the home screen and settings editor. Derive valid choices from the active language and available data. Describe unavailable sources in place. Load dictionary or generated material only when needed.
3. **Delivery.** Route the confirmed settings through the existing selection and scoring functions. Use the same prepared questions for the displayed count and the round. Preserve the [matched question rules](TASK-ORDER_OFFLINE_QUESTION_GENERATION.md), scheduled cards and series exclusions. Keep UI prompts outside profile locks.
4. **History and reporting.** Record source, answer style, scheduling, actual item origin, versions and any seed. Preserve existing run kinds and identifiers. Use stored facts for older results and show “Source unavailable” where the method cannot be determined. Preserve the generated material's source credit. Confirm old records open without a migration.
5. **Help and rollout.** Lead the [README](../../README.md) and CLI help with `lattice`. Keep shortcuts, reviewer tools and automation in the reference section. Link the guided workflow from the assessment plan when implemented.

## Acceptance checks for implementation

- [ ] A first-time learner can create a profile, identify the question method, finish a session and reopen the result using only `lattice`.
- [ ] A returning learner can start immediately. Two due words and one word already introduced against a target of three produce four prompts. A second visit after completion adds no duplicate daily words.
- [ ] A learner can select Generated, see its source, Choose format and schedule effect, finish a round and find it in History. Existing due dates survive.
- [ ] All supported settings work with mouse, keyboard and plain prompts. Back, interruption, unavailable data, excess counts and empty pools have clear outcomes. Cancelled sessions create no completed record.
- [ ] Saved summaries identify the method and report outcomes honestly. Continuing a series skips earlier items. Existing profiles, direct commands, external JSON sessions and offline use still work.
- [ ] Observe a new learner starting with only the word `lattice`. Before they answer, have them describe where the questions came from, how feedback works and whether review dates will change. Record any confusion separately from automated checks.
