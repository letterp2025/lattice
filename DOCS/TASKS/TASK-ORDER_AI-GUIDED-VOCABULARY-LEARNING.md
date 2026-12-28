# Task order: AI-GUIDED-VOCABULARY-LEARNING

**Status: Proposed.** The creator wants Lattice to use AI during learning and form questions as the learner progresses through a language or subject. The first subject is English vocabulary. The main design problem is deciding which words are useful to teach next.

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

## Build the question during learning

For a selected target, give the AI the exact source word, part of speech, sense, definition and suitable context. Ask it to prepare a clear learner-facing prompt, an example or context when needed, a useful hint, and an answer activity in the learner's saved format.

For multiple choice, require one answer that matches the selected sense and wrong options that are plausible but clearly incorrect in the given context. Check the proposed content for duplicate wording, more than one defensible answer, unrelated options, grammar or length clues, and disagreement with the source sense. If the response fails those checks, ask for a revision or choose another word. Do not silently save a failed draft as a valid question.

Keep the question, source sense, model/provider identifier where available, generation time, validation result, answer, hint use and learner response in the session record. Decide which generated items can be reused and what learner evidence is needed before treating them as reliable saved questions.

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

1. Define the learner information and progress events needed to choose the next word. Keep collection limited to information the feature needs.
2. Propose a word-selection rule using frequency, learner goals, prior exposure, answer history and review need. Describe how unknown and unranked words are handled.
3. Define the runtime AI request and response format, service configuration, failure behavior and privacy boundary.
4. Build question generation around a specific source sense and answer format. Add checks for ambiguous or invalid output and a clear retry or skip path.
5. Connect generated learning to the existing Learn today flow and saved user profile.
6. Evaluate usefulness of selected words, question clarity, distractor quality, progress updates and learner experience.
7. Update the method guide, task index and coverage reporting to reflect the accepted runtime method. Retire static data only when the new flow has been implemented and its migration impact is understood.

## Acceptance criteria

- [ ] The app can use a configured AI service during Learn today to build a question for a selected word.
- [ ] Each English target maps to an exact OEWN word, part of speech and sense where available.
- [ ] The next-word selection has documented reasons and uses learner progress together with useful word evidence.
- [ ] Multiple-choice output has one defensible answer and two plausible, contextually incorrect alternatives, or the app retries or skips it.
- [ ] The learner can see the word's meaning, answer, hint and feedback in a clear flow.
- [ ] Learner history records exposure, answers, hint use and review state for the selected word and sense.
- [ ] AI service configuration, errors and data handling are documented.
- [ ] Word-selection usefulness and question quality are evaluated as separate outcomes.
