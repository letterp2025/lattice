# Codex Guide

## Project context

Vocabulary Machine is a public software project connected to the Language Journey channel. Its first planned assessment is meant to help someone see which English word meanings they recognize. The current plan does not claim to measure a person's complete vocabulary, overall English proficiency, or CEFR level.

Read [the vocabulary level test plan](DOCS/VOCABULARY_LEVEL_TEST_PLAN.md) and the active task order before changing project direction or adding assessment behavior.

## Creator direction

Keep the creator's wording and stated intent intact. The creator asked for: “I think I want a CLI for ai or human to easily test one self and record a result.”

Label new design choices as **AI suggestion** or **proposed** until the creator accepts them. Do not turn a proposal into a project decision by repeating it as settled fact.

## Current data decision

- The accepted dictionary source is Open English Wordnet (OEWN), starting with its 2026 core edition.
- The downloaded source archive and its attribution record are under `DATA/dictionaries/oewn/2026/`.
- OEWN is a dictionary resource, not a frequency list. Frequency bands and their source remain undecided.
- OEWN's reported word count describes that release and its counting rule. It is not the total number of English words.
- Keep dictionary data, frequency data, and original assessment questions as separately sourced material.
- Preserve upstream attribution and licence information when copying, transforming, or redistributing OEWN data. Do not describe third-party data as the project's own.

## Assessment boundaries

- The first planned construct is receptive recognition of a sampled word meaning.
- Keep results descriptive. Do not infer total vocabulary size, general English level, or CEFR level from this test.
- A human learner's result and an AI respondent's result must be labeled separately and must not be combined or compared as the same kind of proficiency result.
- Record enough version and item information to explain how a result was produced.
- Keep local result storage as a proposal until its format and location are agreed in a task order.

## Working in this repository

- Keep durable plans, decisions, and task orders in Markdown under `DOCS/`.
- Name every task order under `DOCS/TASKS/` with the `TASK-ORDER_` prefix, and keep the task index named `TASK-ORDER_INDEX.md`.
- Update the relevant source-of-truth document when a decision changes; link to it instead of creating duplicate explanations.
- State whether a workflow finding is proposed, tested, accepted, or retired. Do not call an idea tested unless it was run and reviewed.
- Do not add secrets, personal contact details, or generated caches.
- Do not implement outside the scope of the active task order. Keep unresolved choices visible.
