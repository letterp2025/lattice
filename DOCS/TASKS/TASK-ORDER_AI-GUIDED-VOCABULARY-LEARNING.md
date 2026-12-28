# Task order: AI-GUIDED-VOCABULARY-LEARNING

**Status: Proposed.** The creator wants Lattice to use AI during learning and form questions as the learner progresses through a language or subject. The first subject is English vocabulary. The main design problem is deciding which words are useful to teach next.

The static all-word authoring attempt was too large to prepare reliably. Questions will be developed carefully along the learning path. The reusable test bank should support contributions from other community authors, with eventual full coverage as a long-term goal.

## Goal

Build a learning path that introduces useful words, checks what the learner understands, and uses their activity to choose what to teach and review next. Generate the question for the selected word during the learning session. Do not require a finished static multiple-choice question for every dictionary entry.

## What OEWN supplies

Use the local OEWN 2026 data for English spellings, parts of speech, senses, definitions and available examples. Treat a learning target as a specific word, part of speech and sense. Keep that source identity in the learner's history so the app can avoid presenting a different sense as if it were the same item.

OEWN definitions can help the AI draft wording. The app must preserve the source sense and should not present an invented definition as dictionary text. For other languages or subjects, use an appropriate source adapter rather than assuming OEWN fields apply.

## Decide which words to teach

Design and evaluate a selection method that can consider:

- frequency and everyday usefulness
- words related to the learner's stated interests, goals and encountered reading or writing
- what the learner has already seen, answered correctly or missed
- words that are prerequisites for or useful alongside recently learned words
- review timing and the learner's available session length
- different parts of speech and senses, without treating every rare dictionary entry as equally worth teaching

Explain why a word was selected in terms the learner can understand. Keep selection inputs visible and adjustable where practical. Frequency is useful evidence, but it does not by itself define the best next word. Do not claim that a word inventory or coverage percentage measures the learner's complete vocabulary.

## Learning structure and enjoyment

Discuss and decide how Lattice should make vocabulary learning enjoyable and easy to follow. The creator raised these directions for that discussion:

- Introduce common words through familiar themes such as **Place**, **Greeting**, **People**, **Food** and **Job**, in a guided progression like Duolingo's topic-based lessons.
- **Cluster by root & mutation (families, not entries): A single root (rupt, spec, tend, duct) turns one memorization task into a network. You stop learning isolated labels and start recognizing the plumbing underneath.** Evaluate how word families, roots, affixes and changes of form can connect useful vocabulary. Verify each relationship for the target language instead of assuming every similar-looking word shares a root.
- **Follow etymological detours (one word per walk): Pick one word from a scene—say threshold, reverie, or lattice—and trace where it crossed borders, drifted, or turned metaphorical.** Explore this as an optional path that connects a word's history and changing meaning to a learner's current interests.
- Let a learner provide a PDF or text document. Extract its words, map forms to dictionary entries, and show how common each word is by the chosen frequency source and band. Help the learner choose words from the document for study. Define document parsing, ambiguous word senses, privacy and whether document text is sent to an AI service.

Treat these as design directions to evaluate. Decide how topic lessons, word families, etymological walks and personal documents can work together without making a session feel like a disconnected list or overwhelming the learner with unfamiliar material.

### Selectable learning ways

These are different ways to learn vocabulary. Make each one selectable by the user and give each a stable internal ID. Keep its learner-facing name separate from the ID so names and descriptions can change without breaking saved preferences or progress.

| Stable ID | Learning way | Main activity |
|---|---|---|
| `topic_group` | Topic group | Choose a themed group such as Place, Greeting, People, Food, Job or Romance and love. |
| `word_family` | Word family | Explore a root, affixes and related forms together inside a group. |
| `etymology_walk` | Etymology walk | Follow one selected word through its history and changes in meaning. |
| `document_words` | Words from my document | Explore words found in a user-provided PDF or text and see their frequency bands. |

The selected learning way must be saved with the learner's settings and recorded in each session and result. It determines how Lattice selects the next word and frames the learning activity. AI question generation can support each way while preserving the selected word and sense.

The user also wants to see words grouped and choose a group to explore. Keep the learning-way ID separate from the chosen group ID. For example, the user can choose `topic_group` and then the German group `de.topic.romance_love`. A word-family group could use an ID such as `de.family.lieb`. Keep IDs stable when display labels or descriptions change.

The German Romance and love group can contain words connected by topic, including **Liebe** (love), **lieben** (to love), **sich verlieben** (to fall in love), **verliebt** (in love), **Liebesbrief** (love letter), **Zuneigung** (affection) and **Beziehung** (relationship). Within it, the `lieb` family connects forms such as *Liebe*, *lieben*, *verlieben*, *verliebt* and *Liebesbrief*. Words such as *Zuneigung* and *Beziehung* belong to the topic group without being members of that same word family. Duden's children's dictionary groups words under “Liebe und Gefühle” and gives related examples including *lieben*, *sich verlieben* and *Liebe*.[^duden-love]

This lets a learner first pick the subject they enjoy, then notice roots and word-form changes among words in that group. A topic group and a word family are related organizing tools, with different boundaries.

These IDs identify the learning activity. They do not decide which activity the learner should do next. Keep selection and progress data suitable for future recommendations, but leave the recommended order of learning ways undecided until a later design and evaluation step. The learner remains able to choose a learning way directly.

## Build the question during learning

For a selected target, give the AI the exact source word, part of speech, sense, definition and suitable context. Ask it to prepare a clear learner-facing prompt, an example or context when needed, a useful hint, and an answer activity in the learner's saved format.

For multiple choice, require one answer that matches the selected sense and wrong options that are plausible but clearly incorrect in the given context. Check the proposed content for duplicate wording, more than one defensible answer, unrelated options, grammar or length clues, and disagreement with the source sense. If the response fails those checks, ask for a revision or choose another word. Do not silently save a failed draft as a valid question.

Keep the question, source sense, model/provider identifier where available, generation time, validation result, answer, hint use and learner response in the session record. Decide which generated items can be reused and what learner evidence is needed before treating them as reliable saved questions.

## Report a question

Show a **Report this question** action on each question during a test or learning session. Let the learner explain what they believe is wrong. Useful report details can include an incorrect or unclear definition, context that does not fit, more than one answer that seems correct, an implausible distractor, a spelling or grammar problem, or a hint that gives away the answer. Keep the learner's explanation as free text too.

Save the report with the exact word, part of speech, sense, prompt, options, hint, and generation metadata needed to reproduce and review the item later. Keep the answer key and internal validation details in the private report record. Give the learner a simple confirmation and let them return to the question. Define storage location, export, privacy and retention before implementation.

## Continue when prepared data runs out

The current static bank has 41 prepared multiple-choice items. The rejected 1,000-item batch briefly raised the structural count to 1,041, but those entries were removed because their quality was questionable. Treat 41 and 1,041 as historical counts, not quality thresholds.

When a learner reaches the end of the currently usable prepared items, tell them the set is exhausted and that they need to call an AI to develop more data. Explain how to request more questions through the AI authoring CLI. The CLI must verify that a proposed item targets an uncovered or explicitly requested word and sense, then validate the content before adding it to the learner's usable question set. Do not quietly label an unreviewed draft as ready.

## AI authoring CLI

Provide a command-line interface that an external AI can call repeatedly to create a test entry for an uncovered word. It must give the AI a clear structured contract and return structured results. The CLI should be able to:

- list or select the next uncovered target with its exact dictionary identity and source definition
- accept an AI-proposed question, context, hint, correct answer and distractors as JSON
- check schema, word/POS/sense mapping, duplicates, choice count, answer overlap, missing fields and source conflicts
- report rejected or review-needed content with specific reasons
- save accepted entries with stable IDs, provenance, timestamps, validation status and links to the source sense
- report current usable coverage and the remaining work without dumping the full inventory

Make repeated calls resumable and safe. Do not overwrite a reviewed item silently. Allow a correction to target an existing item by ID, preserve revision history, and make it possible to inspect or roll back an AI-created change. Keep API credentials outside the CLI data files and result records. The CLI itself can validate structure and source mapping, but must not claim that those checks prove a question is unambiguous or enjoyable.

## Community authored test data

Prepare the reusable question data for contributions from other people. Every contributed entry must record who authored it and how it was authored. The official stable authoring method ID for an accepted shared-bank entry is `community_authored`. Keep that ID stable in item records and public data. Store contributor identity in a stable `author_id` and a clear display attribution. A pseudonymous contributor identity can be used when the author does not want a public name.

Record the exact source word, part of speech and sense, plus the entry's context, choices, hint, status, review history and revisions. Record whether AI assisted separately from the authoring method ID, so AI support does not erase who takes responsibility for a contribution. Draft, review-needed, approved, rejected and retired states must remain distinguishable. Only approved contributions enter the shared usable bank.

Support careful growth toward eventual full word coverage through community contributions. Coverage is a long-term accounting goal. It does not require every OEWN entry to receive a question before learners can use the app. The authoring CLI must show which words and senses already have approved entries so contributors can fill gaps without creating duplicate or conflicting items.

## Learner progress

Create an understandable state for each learned target. It should distinguish words that are new, currently being learned, due for review, understood in a recent answer, and still uncertain. Define how an answer and hint use change that state. Keep multiple senses distinct where the learner has encountered them separately.

Use this history to balance new words and review. A learner should not receive an endless stream of new words while previously missed words disappear. Let the learner change daily amount, answer format and relevant learning interests without losing saved progress.

## AI runtime and app behavior

Lattice will need an available AI service to generate questions during learning. Define the supported provider connection, model configuration, credentials, network requirements, user-facing service errors and data handling before implementation. Keep API keys out of profiles and result files. Do not describe runtime generation as offline.

Make Learn today a single clear entry point. Show the selected word, sense-aware question and answer format. After answering, give feedback and a short explanation from the reference sense. Save the result and update progress. Keep AI generation, word selection and progress updates out of presentation-only screen code so those parts can be reviewed separately.

## Evaluation

Before using generated items as scored assessment questions, review samples across frequency, parts of speech, senses and learner backgrounds. Check whether independent reviewers identify exactly one correct answer and can explain why each wrong option is tempting and wrong. Collect learner evidence separately from automated checks. Track regenerated, skipped and ambiguous questions.

Evaluate word selection separately from question quality. Ask whether introduced words were useful to learners, whether their reasons for choosing a word were clear, whether review brought back uncertain words at useful times, and whether repeated or unhelpful selections occurred. Do not use correct-answer rate alone as proof that a word is valuable to teach.

## Work order

1. Discuss the learning structure, including topic lessons, common words, word families, etymology and words taken from a learner's documents.
2. Define the learner information and progress events needed to choose the next word. Keep collection limited to information the feature needs.
3. Propose and evaluate a word-selection rule using frequency, learner goals, prior exposure, answer history and review need. Describe how unknown and unranked words are handled.
4. Define the runtime AI request and response format, service configuration, failure behavior and privacy boundary.
5. Build question generation around a specific source sense and answer format. Add checks for ambiguous or invalid output and a clear retry or skip path.
6. Add a report action to each question and a review flow that stores enough information to reproduce the reported item.
7. Build the external AI authoring CLI with a resumable uncovered-word workflow, structured validation and safe save or revision behavior.
8. Define community attribution, the official `community_authored` method ID, review states, revision history and how approved contributions enter the shared bank.
9. Connect generated learning to the existing Learn today flow and saved user profile. Add a clear message and authoring instructions when the usable prepared set is exhausted.
10. Define PDF and text import, frequency-band reporting, word-form mapping, privacy handling and AI data boundaries.
11. Evaluate usefulness of selected words, question clarity, distractor quality, report usefulness, progress updates and learner experience.
12. Register the learning ways under stable IDs, let the learner select one, and store the selected ID in preferences and learning records.
13. Keep automatic recommendations for the order of learning ways as a later task. Use evidence from learner progress and evaluations before recommending a sequence.
14. Update the method guide, task index and coverage reporting to reflect the accepted runtime method. Retire static data only when the new flow has been implemented and its migration impact is understood.

## Acceptance criteria

- [ ] The app can use a configured AI service during Learn today to build a question for a selected word.
- [ ] Each English target maps to an exact OEWN word, part of speech and sense where available.
- [ ] The next-word selection has documented reasons and uses learner progress together with useful word evidence.
- [ ] Multiple-choice output has one defensible answer and two plausible, contextually incorrect alternatives, or the app retries or skips it.
- [ ] The learner can see the word's meaning, answer, hint and feedback in a clear flow.
- [ ] Learner history records exposure, answers, hint use and review state for the selected word and sense.
- [ ] AI service configuration, errors and data handling are documented.
- [ ] Word-selection usefulness and question quality are evaluated as separate outcomes.
- [ ] Each question has a report action that records what the learner says is wrong and preserves the item for later review.
- [ ] When usable prepared questions run out, Lattice tells the learner how to call AI to add more.
- [ ] An external AI can use the CLI to create, validate, revise and safely save entries for uncovered words.
- [ ] An accepted shared-bank entry records its contributor and uses the stable official authoring method ID `community_authored`.
- [ ] Community contributors can add reviewed entries over time, with provenance, review states, revision history and duplicate checks supporting eventual full coverage.
- [ ] The learning design evaluates topic paths, common words, word families, etymological walks, and learner-provided documents.
- [ ] Each learning way has a stable ID, a separate learner-facing name, and can be selected directly by the learner.
- [ ] Each group under a learning way has its own stable ID. The learner can browse and choose groups independently of the learning-way ID.
- [ ] The selected learning way is saved in preferences and recorded in session and result data.
- [ ] Any future recommended order of learning ways is based on learner evidence and remains separate from direct user selection.
- [ ] Document import can identify words and report their source-based frequency bands with documented privacy behavior.
- [ ] User-level grading remains halted unless the creator explicitly reopens and accepts a grading task. Existing item-level right/wrong feedback does not assign an overall vocabulary grade.

[^duden-love]: [Duden, Grundschulwörterbuch: “Liebe und Gefühle”](https://cdn.duden.de/public_files/2019-12/GSWB_9783411060689_Sachwortschatz.pdf#page=3). The list includes a semantic group of feelings and actions. [Duden, “sich verlieben”](https://www.duden.de/rechtschreibung/verlieben) identifies it as a verb meaning to fall in love.
