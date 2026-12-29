# Codex Guide

## Project context

Lattice is a public learning app connected to the Language Journey channel. The current focus is vocabulary. The creator wants to use this same app for broader language learning and eventually other subjects. The logo concept is lettuce, a play on the similarity between the two words.

Keep vocabulary features in the existing `vocabulary_machine` package. Keep the vocabulary workflow language-neutral and provide language-specific dictionaries, frequency lists, and language processing as separate data or capability packs. OEWN is the current English dictionary pack.

The planned learning and assessment features help someone work with word meanings. Keep assessment results descriptive; do not claim they measure a person's complete vocabulary, overall proficiency, or CEFR level.

Read [the vocabulary level test plan](DOCS/VOCABULARY_LEVEL_TEST_PLAN.md) and the active task order before changing project direction or adding behavior.

## Creator direction

Keep the creator's wording and stated intent intact. The creator asked for a CLI “for ai or human to easily test one self and record a result,” wants the project applicable to any language, wants a way to learn new vocabulary every day, and wants respondents to be able to explain a word in their own words.

The creator agreed to include a JSON interface for external AI/automation use. This means the CLI exchanges structured question and answer data; it does not mean the application includes or calls an AI model.

Keep vocabulary question generation, delivery and Choose scoring independent of AI and usable offline. Follow [task order 04](DOCS/TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md) when generating and evaluating distractors.

Ask until the creator accepts them. Always git commit at every turn

## Current data decision

- The accepted English dictionary source is Open English Wordnet (OEWN), starting with its 2026 core edition.
- The downloaded source archive and its attribution record are under `DATA/dictionaries/oewn/2026/`.
- OEWN is a dictionary resource, not a frequency list. Frequency sources and word-frequency groupings remain separate decisions.
- OEWN's reported word count describes that release and its counting rule. It is not the total number of English words.
- Keep dictionary data, frequency data, and original assessment questions as separately sourced material.
- Preserve upstream attribution and licence information when copying, transforming, or redistributing OEWN data. Do not describe third-party data as the project's own.

## Assessment boundaries

- The starting assessment plan covers recognition of a sampled word meaning. The creator also requires a respondent-authored explanation mode; its priority and scoring are still open.
- Keep choice-mode scores, free-response self-ratings, and daily-learning progress distinguishable.
- Do not infer total vocabulary size, general language proficiency, or CEFR level from these results.
- A human learner's result and an AI respondent's result must be labeled separately and must not be combined or compared as the same kind of proficiency result.
- Record the target language and enough test, item, and data version information to explain how each result was produced.
- The human terminal screen should support mouse input where available and keep equivalent keyboard controls.

## User profiles and result files

- The accepted direction is a profile-first local data model. Use the operating system's standard app-data area for a small registry that records the active profile location.
- The user profile is the central home for that user's settings, per-run JSON records, and learning progress. Keep profile data outside the source repository by default.
- Each completed run creates its own JSON record inside the active profile and is indexed by the profile's central manifest.
- On first interactive use, ask the user to locate an existing profile or create one. If a saved profile path no longer works, ask the user to locate it or choose to create another; do not silently replace it.
- A non-interactive run must use a configured profile or an explicit profile path and must not wait for an interactive prompt.
- Keep exact file layout and registry format in the active task order until the creator accepts those details.

## Working in this repository

- Before changing behavior, search the whole repository for existing implementations, callers, settings, validation and user-facing labels. Read the owner and its callers before adding code.
- Give each behavior one reusable, callable owner. Route the main app, previews, dashboards, builders, audits and CLI through it. Keep only interface-specific input, display and explicitly supplied configuration in callers.
- Do not copy or independently reimplement business rules, validation, option limits, candidate selection, path traversal, or display labels. Put shared choices and validation in the owning module, then use that API everywhere.
- When replacing an implementation, search all references and remove the obsolete code and commands if they have no intended caller. Keep an older implementation only when it serves a documented, callable comparison or study; keep it out of the live app path and label its purpose.
- After changing an owner, search again for the old implementation, constants and user-facing wording. Review the complete touched modules and every caller for drift, then update the active task order with what changed and what still needs runtime review.

- Keep durable plans, decisions, and task orders in Markdown under `DOCS/`.
- Name every task order under `DOCS/TASKS/` with the `TASK-ORDER_` prefix, and keep the task index named `TASK-ORDER_INDEX.md`.
- Update the relevant source-of-truth document when a decision changes; link to it instead of creating duplicate explanations.
- State whether a workflow finding is proposed, tested, accepted, or retired. Do not call an idea tested unless it was run and reviewed.
- Do not add secrets, personal contact details, or generated caches.
- Do not implement outside the scope of the active task order. Keep unresolved choices visible.
