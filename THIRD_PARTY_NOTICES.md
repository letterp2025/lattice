# Third-party notices

The root MIT license applies to original Lattice software and project-authored
materials. It does not replace a license or attribution requirement attached to
third-party material.

## Open English Wordnet

The OEWN 2026 archive is included at
[`DATA/dictionaries/oewn/2026/english-wordnet-2026-json.zip`](DATA/dictionaries/oewn/2026/DATASET.md).
OEWN is licensed under Creative Commons Attribution 4.0 International and is
derived from Princeton University WordNet. The underlying Princeton WordNet
license terms also apply. Credit both the Open English Wordnet team and
Princeton University when redistributing or adapting the data. Keep the
[`WNDB_License.txt`](DATA/dictionaries/oewn/2026/WNDB_License.txt) notice with
copies. The repository's release, archive hash and attribution details are in
the [dataset record](DATA/dictionaries/oewn/2026/DATASET.md).

The tracked and locally generated files under
`DATA/languages/en/vocabulary/relationships/oewn-2026/` contain OEWN sense
IDs, member spellings and definitions. Their embedded attribution and license
fields refer to the same OEWN and Princeton terms; the root MIT license does
not relicense that content.

## English frequency data

`vocabulary_machine/packs/en.txt` is derived from Peter Norvig's Google Books
word-count list. The project records the source and use attribution in
[`DOCS/FREQUENCY_DATA.md`](DOCS/FREQUENCY_DATA.md). Credit Google Books and
Peter Norvig when reusing those ranks.

## Dependencies

Python packages listed in `pyproject.toml` and any optional build tools retain
their own licenses.
