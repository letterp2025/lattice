# METHOD-JUST-CREATE-IT-ONE-BY-ONE coverage

- Generated: 2026-12-28
- OEWN source: `english-wordnet-2026-json.zip`
- OEWN archive SHA-256: `126d271824ccfb57a991bbdfdf4d73b2662bda54b461a010b1aed83eb2a04597`
**Question datasets checked:** `en-oewn-predefined.jsonl.gz`

> Multiple-choice-ready means exactly one complete, non-draft, non-blocked item maps to an exact OEWN word/POS/synset and has one meaning plus two distinct distractors. The checker does not establish that choices are plausible or unambiguous. Review metadata is counted only when an item has `reviewed: true` or `review_status: reviewed|approved`.

## Multiple-choice coverage

- OEWN inventory: **136,018** word/POS records
- Multiple-choice-ready items: **41 / 136,018 (0.0301%)**
- Remaining: **135,977 (99.9699%)**
- Items without a unique, complete multiple-choice set: **135,977**
- Multiple-choice items with explicit review metadata: **1**
- Explain/reference data present: **136,018 / 136,018 (100.0000%)**; this does not count toward multiple-choice coverage
- Draft items: **0**
- Blocked items: **0**
- Invalid items: **0**
- Duplicate item IDs: **0**
- Duplicate source mappings: **0**

## Coverage by frequency band

| Band/group | Inventory | MC-ready | MC remaining | % remaining | Explain/reference data |
|---|---:|---:|---:|---:|---:|
| 1 | 1,459 | 8 | 1,451 | 99.4517% | 1,459 |
| 2 | 1,230 | 8 | 1,222 | 99.3496% | 1,230 |
| 3 | 1,154 | 8 | 1,146 | 99.3068% | 1,154 |
| 4 | 1,998 | 8 | 1,990 | 99.5996% | 1,998 |
| 5 | 40,681 | 8 | 40,673 | 99.9803% | 40,681 |
| unranked | 89,496 | 1 | 89,495 | 99.9989% | 89,496 |

## Data issues

- No malformed or unmapped dataset rows detected. Missing multiple-choice items are counted above.

## Next source item

- `'tween` (adverb; OEWN POS `r`)

The checker compares the full OEWN inventory internally and keeps this report concise.
Regenerate the static bank with `python -m vocabulary_machine.oewn_predefined`.
Refresh this report with `python -m vocabulary_machine.oewn_coverage`.
