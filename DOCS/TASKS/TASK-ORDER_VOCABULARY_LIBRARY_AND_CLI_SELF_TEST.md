# Task Order: Vocabulary Library Download and CLI Self-Test Plan

**Status:** Planning. The OEWN archive has been downloaded and recorded. The CLI design below is an AI suggestion; no software has been implemented.

## Creator request

The creator's wording is recorded here verbatim:

> Download the vocab library
>
> create codex guide at the root
>
> plan out on the task order on how the software will work. I think I want a CLI for ai or human to easily test one self and record a result.

## Goal

Download and keep a traceable English dictionary dataset, create repository guidance for Codex, and plan how a command-line program could let a human or an AI respondent take a word-meaning test and save the outcome.

This task order plans a self-check tool. It does not plan a high-stakes or proctored exam.

## Decisions and current evidence

- **Accepted dictionary source:** Open English Wordnet (OEWN), starting with the 2026 core edition. This is the creator's accepted project choice, recorded in [the vocabulary level test plan](../VOCABULARY_LEVEL_TEST_PLAN.md).
- **Downloaded archive:** [`english-wordnet-2026-json.zip`](../../DATA/dictionaries/oewn/2026/english-wordnet-2026-json.zip)
- **Download record and attribution:** [OEWN 2026 dataset record](../../DATA/dictionaries/oewn/2026/DATASET.md)
- **Upstream release count:** 136,018 words and 107,535 synsets for the 2026 core edition. These are OEWN release counts, not a count of every English word.
- **Archive shape checked:** the ZIP contains JSON files partitioned under `src/yaml/`. The archive does not include a licence notice.
- **Integrity record:** the downloaded archive opens as a ZIP; its byte size and SHA-256 are recorded in the dataset record.
- **Not decided:** a frequency list. OEWN provides lexical entries and senses, but does not by itself assign the frequency bands proposed for the assessment.

## AI suggestion: proposed CLI behavior

The CLI should have two ways to take the same kind of word-meaning test:

1. **Terminal interface for a person.** The program presents one item at a time, accepts a selected answer or “Not sure,” and keeps the session moving without requiring a web account.
2. **JSON interface for an AI or automation.** The program emits a versioned question session as JSON. The respondent returns question IDs with selected choice IDs or “Not sure.” The CLI validates those answers, scores them, and saves a result. This interface should not require a TTY, so an agent can call it and exchange files or standard input/output.

The terminal and JSON interfaces should use the same item IDs, answer rules, scoring rules, and result schema. Names below illustrate the shape; they are not accepted command names:

```text
vm test start --interface terminal --respondent human
vm test start --interface json --respondent ai --output session.json
vm test submit --session session.json --answers answers.json
vm results list
vm results show <result-id>
vm results export <result-id> --format json
```

For JSON mode, a session should contain the protocol version, test and item-bank versions, a session ID, respondent kind, and questions. Each question should have a stable question ID, prompt, and answer choices. It must not expose the scoring key in the question payload. The answer file should refer to question and choice IDs, rather than relying on answer text that could be mistyped.

### Result record

**AI suggestion:** save one separate result record for each completed session. A result should preserve:

- result and session IDs, completion time, test version, and item-bank version;
- dictionary dataset identifier and version, plus frequency-list identifier and version if a frequency list is later adopted;
- respondent kind (`human` or `ai`) and an optional label entered by the person running the test;
- each question ID, submitted choice or “Not sure,” correctness, and any score breakdown the selected assessment design supports;
- the number of items answered and the scoring rule used.

Store results locally by default and let the person explicitly export a result. Do not require a name or account just to take the test. A new attempt should create a new result rather than overwrite an earlier one.

### Human and AI results

An AI can answer questions through the JSON interface, but its score is a record of that AI response under the recorded conditions. It is not a human learner's vocabulary level. Keep `respondent_kind` visible in saved and displayed results, and do not combine human and AI results into one learner profile.

The first release is an unproctored self-check. The open-source CLI cannot establish that a respondent avoided dictionaries, internet search, other tools, or outside help. The result should state the interface and respondent kind and avoid implying that the session was controlled.

## Assessment behavior to carry forward

Use the construct and limits in [the vocabulary level test plan](../VOCABULARY_LEVEL_TEST_PLAN.md): sample English words and test recognition of a selected meaning, with a “Not sure” response. Keep the result descriptive; do not call it a complete vocabulary size, an overall English level, or a CEFR result.

Do not derive difficulty bands from OEWN itself. Before a frequency-band result is built, choose and document a separate frequency source and its reuse terms. Assessment questions, distractors, and explanatory examples should be original project material, not copied from a proprietary test bank.

The current test plan proposes showing the meaning and an explanation after an answer. Before implementation, decide whether feedback appears after each question or after the scored session, and keep that timing consistent across terminal and JSON interfaces. If practice and assessment need different feedback timing, make those modes explicit and keep their results distinguishable.

## Work breakdown

### Completed in this task

- [x] Download the official OEWN 2026 core JSON archive into the repository.
- [x] Record the download URL, version, size, SHA-256, archive layout, release counts, and upstream attribution/licence links.
- [x] Add the root `AGENTS.md` Codex guide.
- [x] Add this task order and list it in the task-order index.

### Pending planning and implementation work

- [ ] Inspect representative JSON records and document which fields can support the application's definition and sense display. Record gaps; do not assume every entry has learner-friendly examples.
- [ ] Choose a separately licensed frequency source and define the English variety or varieties it represents.
- [ ] Decide the first test length, sampling method, and whether the first CLI has practice mode, assessment mode, or both.
- [ ] Settle the CLI command names, JSON input/output contract, error handling, and how interrupted sessions resume or close.
- [ ] Choose the local result format and default storage location; document retention, export, and deletion behavior.
- [ ] Define the item-bank schema and an original, reviewed starter set of questions. Keep items separate from raw dictionary data.
- [ ] Implement the agreed CLI in a later task order.
- [ ] Evaluate the item set and result wording before making stronger claims about consistency or learner level.

## Completion criteria for the planned CLI

- A person can complete a session from a terminal and get a saved, readable result.
- An AI respondent can receive a JSON session and submit JSON answers without interactive terminal input.
- Both interfaces apply the same question and scoring rules.
- A saved result identifies the test, item bank, dictionary, and frequency source versions used.
- AI and human respondent records remain distinguishable.
- The program does not present an OEWN count or a sampled test score as the total number of English words, total personal vocabulary, overall English proficiency, or CEFR level.
- The user can find and export results locally without creating an online account.

## Scope limits

- This order does not implement the test or decide the programming language.
- It does not choose a frequency dataset or claim frequency bands are ready.
- It does not design an AI grader for free-form writing. The first planned construct is recognition of a word meaning.
- It does not add document/PDF scanning; that remains a later feature in the test plan.

## Sources

- [OEWN 2026 release and counts](https://github.com/globalwordnet/english-wordnet/releases/tag/2026-edition)
- [OEWN downloads](https://en-word.net/downloads)
- [OEWN upstream licence and attribution](https://github.com/globalwordnet/english-wordnet/blob/2026-edition/LICENSE.md)
- [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Vocabulary Level Test Plan](../VOCABULARY_LEVEL_TEST_PLAN.md)
