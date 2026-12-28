# METHOD-JUST-CREATE-IT-ONE-BY-ONE coverage

- Generated: 2026-12-28
- OEWN source: `english-wordnet-2026-json.zip`
- OEWN archive SHA-256: `126d271824ccfb57a991bbdfdf4d73b2662bda54b461a010b1aed83eb2a04597`
**Question datasets checked:** `en-oewn-predefined.jsonl.gz`

> Multiple-choice-ready means exactly one complete, non-draft, non-blocked item maps to an exact OEWN word/POS/synset and has one meaning plus two distinct distractors. The checker does not establish that choices are plausible or unambiguous. Review metadata is counted only when an item has `reviewed: true` or `review_status: reviewed|approved`.

## Multiple-choice coverage

- OEWN inventory: **136,018** word/POS records
- Multiple-choice-ready items: **1,041 / 136,018 (0.7653%)**
- Remaining: **134,977 (99.2347%)**
- Items without a unique, complete multiple-choice set: **134,977**
- Multiple-choice items with explicit review metadata: **1,001**
- Explain/reference data present: **136,018 / 136,018 (100.0000%)**; this does not count toward multiple-choice coverage
- Draft items: **0**
- Blocked items: **0**
- Invalid items: **0**
- Duplicate item IDs: **0**
- Duplicate source mappings: **0**

## Coverage by frequency band

| Band/group | Inventory | MC-ready | MC remaining | % remaining | Explain/reference data |
|---|---:|---:|---:|---:|---:|
| 1 | 1,459 | 82 | 1,377 | 94.3797% | 1,459 |
| 2 | 1,230 | 72 | 1,158 | 94.1463% | 1,230 |
| 3 | 1,154 | 73 | 1,081 | 93.6742% | 1,154 |
| 4 | 1,998 | 135 | 1,863 | 93.2432% | 1,998 |
| 5 | 40,681 | 674 | 40,007 | 98.3432% | 40,681 |
| unranked | 89,496 | 5 | 89,491 | 99.9944% | 89,496 |

## Data issues

- No malformed or unmapped dataset rows detected. Missing multiple-choice items are counted above.

## Next source item

- `'tween decks` (adverb; OEWN POS `r`)

The checker compares the full OEWN inventory internally and keeps this report concise.
Regenerate the static bank with `python -m vocabulary_machine.oewn_predefined`.
Refresh this report with `python -m vocabulary_machine.oewn_coverage`.
