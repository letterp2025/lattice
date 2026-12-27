# Open English Wordnet 2026 Core Dataset

## Download record

- **Dataset:** Open English Wordnet (OEWN), 2026 core edition
- **Upstream release:** [`2026-edition`](https://github.com/globalwordnet/english-wordnet/releases/tag/2026-edition), released 11 December 2026
- **Download page:** [Open English Wordnet downloads](https://en-word.net/downloads)
- **Direct archive:** <https://en-word.net/static/english-wordnet-2026-json.zip>
- **Downloaded:** 2026-12-27
- **Local file:** `english-wordnet-2026-json.zip`
- **Archive size:** 9,392,609 bytes
- **SHA-256:** `126d271824ccfb57a991bbdfdf4d73b2662bda54b461a010b1aed83eb2a04597`
- **Upstream release counts:** 136,018 words and 107,535 synsets

The release page describes the core edition as common nouns, verbs, adjectives, and adverbs. Its counts describe this dataset and its counting rule; they are not the total number of English words.

## Archive inspection

The downloaded ZIP opened successfully. It contains JSON files partitioned under `src/yaml/`, including lexical-entry files (`entries-*.json`) and files grouped by part of speech or lexicographer file. The archive does not include a licence notice. The [offline evaluation](../../../../DOCS/OFFLINE/EVALUATION.md) records how Lattice selected and grouped examples and definitions for an ungraded draft batch. Keep the bundled licence notice with copies.

Representative lexical entries map a headword to parts of speech, each with a sense list and synset IDs. For example, the adjective entry for "ancient" links to both 01732846-s and 01649289-s. Synset files group records by ID and contain members, definitions and sometimes examples. Examples can be plain strings or objects with text and attribution. The [English adapter](../../../../vocabulary_machine/packs.py) scans synset files in the ZIP for lookup and optional daily practice. Daily expansion uses only plain string examples. Assessment prompts are separately authored. Coverage evaluation is pending.

## Attribution and licence

OEWN states that the resource is derived from Princeton University WordNet and further developed under the Creative Commons Attribution 4.0 International licence. Its upstream licence says that redistribution and adaptation must attribute both Princeton WordNet and the Open English Wordnet team; the underlying Princeton WordNet licence terms also apply to the underlying data.

Keep this dataset's licence and attribution separate from Lattice's own licence. Refer to the [upstream OEWN licence](https://github.com/globalwordnet/english-wordnet/blob/2026-edition/LICENSE.md) and the [CC BY 4.0 licence text](https://creativecommons.org/licenses/by/4.0/legalcode) when distributing or adapting the data. The project should include suitable attribution wherever it redistributes the archive or derived data.

The [bundled upstream notice](WNDB_License.txt) comes from the [2026 release](https://raw.githubusercontent.com/globalwordnet/english-wordnet/2026-edition/WNDB_License.txt) with trailing whitespace removed.

Attribution for this unmodified archive

> Open English Wordnet 2026 core, by the Open English Wordnet team, derived from Princeton University WordNet. Licensed under CC BY 4.0, with the underlying Princeton WordNet licence terms applying. Source: https://en-word.net/ and https://github.com/globalwordnet/english-wordnet/releases/tag/2026-edition.

## Use in Lattice

OEWN is the project's dictionary source for lexical entries and senses. It is not the frequency source and does not determine test bands. Keep raw OEWN data distinct from any transformed lookup index and from original assessment items. If a later task creates transformed files, record their generation method, source archive hash, and any fields removed or changed.
