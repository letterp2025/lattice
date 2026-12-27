# Task order 02 • Readable results and answer review

**Status**  Implemented. Runtime review pending. See [user controls](../../README.md#review-or-continue) and the [shared report formatter](../../vocabulary_machine/reports.py).

## Goal

Give a learner the result at a glance and put the full answer history one action away. The same summary should work for the first saved run and future runs.

## Work

- Show accuracy and counts for Choose, with a compact bar and sample size for each sampled band. Preserve the original JSON and the existing scoring rules.
- Distinguish correct responses with and without a hint. A hint opening records an interaction. It cannot tell us why someone opened the hint. Put only mistakes and uncertainty in the Choose revisit list.
- Label Explain and daily results as self-ratings. Include the next review dates for daily practice.
- Offer clickable Review and Exit controls with keyboard equivalents. Provide a readable plain transcript and a command to inspect the latest result or a specific ID.
- Collapse matching choice and reference text in review. Show the original sentence, response, reference and hint status where relevant.

## Completion criteria

Existing records open without migration. The report identifies language, respondent, version and sample size. Detailed text is available on demand. JSON clients receive no terminal decoration. Describe the evidence limits without assigning a learner level.

See the [assessment plan](../VOCABULARY_LEVEL_TEST_PLAN.md) and [follow-up rounds](TASK-ORDER_FOLLOW_UP_ROUNDS.md).
