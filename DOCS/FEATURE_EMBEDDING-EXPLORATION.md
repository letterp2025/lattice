# Feature: Embeddings for Exploratory Learning

**Status, 2026-12-29:** `relationship_builder.py` is the official offline builder for embedding-based OEWN sense-neighbor data. The local full pack has 107,535 source records ranked against the full 107,535-sense OEWN 2026 set. All records passed structural validation and connectivity was measured separately for each input method in the [relationship-data task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results). The remaining generated files are gitignored; three full-candidate examples are tracked. The generated neighbors are similarity-ranked candidates, not labeled or verified dictionary relationships. Learner-facing quality review remains open. Continuous page navigation will move between distinct map pages, with opening a word as a separate action.

## What an embedding is

An embedding model turns a piece of text into a list of numbers. In the current relationship builder, multilingual E5 small produces 384 numbers for a text such as an OEWN definition. The list is called a vector. Texts with similar patterns of meaning and use can produce vectors that score as similar.

Lattice compares normalized vectors with cosine similarity. The result is a ranked list: for one dictionary meaning, which other dictionary meanings scored closest in this candidate set? The score is a model similarity score. It is not a probability, a confidence that the entries are synonyms, or a judgment about what a learner knows.

An OEWN **synset ID** is the identity of a meaning node. A spelling can refer to many synsets. Keeping the sense ID lets the app distinguish, for example, the land beside a river from a financial institution even though both are spelled *bank*.

An embedding is not itself a graph, a relationship label, or a journey plan. A graph viewer can take ranked neighbors and arrange them on pages, but that placement is a display choice. In the current preview, the top 32 ranked senses are arranged over pages; the app is not plotting the whole dictionary as a 384-dimensional or 2D map.

## What Lattice has tried

The official offline relationship builder uses multilingual E5 small at the recorded revision in [`relationship_builder.py`](../relationship_builder.py). It creates vectors from OEWN 2026 senses, ranks candidate senses, and saves relationship records under `DATA/languages/en/vocabulary/relationships/oewn-2026/`. `--all` generated a full local pack; only three source records are tracked by Git. The model runs while preparing the data. The main canvas and `preview_neighbors.py` use the same shared reader to display the saved neighbors. Continuous route behavior remains tracked in the Explore Graph task orders.

## Data flow in the official relationship builder

This section describes the data that the official builder reads and writes. The model does not generate words, definitions, or JSON. It encodes text as vectors; Python compares those vectors and writes the ranked OEWN sense IDs.

### 1. OEWN supplies meaning records

[`packs.synsets()`](../vocabulary_machine/packs.py) reads OEWN records from the local OEWN 2026 archive. A record is for a specific meaning, identified by a synset ID such as `08455525-n`. Its data includes member spellings, a definition, optional example sentences, and dictionary relations. The ID identifies the meaning, so two meanings of the spelling *bank* have different IDs.

For example, OEWN sense `08455525-n` has members including `forest`, `wood`, and `woods`, and this definition:

```text
the trees and other plants in a large densely wooded area
```

### 2. `relationship_builder.py` makes three text variants

For each selected sense, the builder prepares these inputs:

| Study method | Text encoded for the forest sense |
|---|---|
| `definition` | `the trees and other plants in a large densely wooded area` |
| `example` | The definition followed by its first example sentence, when one exists; otherwise just the definition |
| `headword` | The first OEWN member spelling followed by the definition, such as `forest. the trees and other plants in a large densely wooded area` |

The script prefixes each input with `query: ` and sends the text to `intfloat/multilingual-e5-small`. The model returns a 384-number vector for each unique input text. The vectors are L2-normalized. A hashed `.npy` file under `build/canvas/` caches them so an unchanged build can reuse them instead of encoding the texts again.

### 3. The relationship builder ranks candidate sense IDs

The `--word` and `--sense-id` study paths select about 10,000 OEWN senses as their candidate set. `--all` compares every OEWN 2026 sense against all 107,535 senses. For each source sense and each of the three text methods, Python compares its vector with the candidate vectors using a dot product. Because the vectors are normalized, this is cosine similarity. It excludes the source sense, orders the other candidates by score, and keeps the first 32 IDs.

The score is used to order the IDs, but relationship files do not save the scores. Candidate definitions are read from OEWN when displayed.

### 4. One relationship JSON file stores each OEWN sense

The builder writes one file named `<OEWN sense ID>.json` per requested meaning. A spelling can have several meanings, so `--word forest` can write several files. Targeting `--sense-id 08455525-n` writes exactly that sense's file. `--all` creates or resumes the full pack. The repository default is `DATA/languages/en/vocabulary/relationships/oewn-2026/08455525-n.json`.

Each file identifies its learning scope using stable IDs (`english`, `vocabulary`, and `en`), records the OEWN version and hash, records the builder and model version, and stores the candidate-set identity. Its `methods` object maps each input variant to an ordered list of OEWN sense IDs. This excerpt shows four neighbors per method; the generated arrays contain up to 32:

```json
{
  "schema": 1,
  "learning_scope": {
    "subject_id": "english",
    "submodule_id": "vocabulary",
    "language_id": "en"
  },
  "source": {
    "dictionary_id": "oewn",
    "dictionary_version": "2026",
    "sense_id": "08455525-n"
  },
  "methods": {
    "definition": ["15124679-n", "01619197-v", "08456468-n", "13186625-n"],
    "example": ["15124679-n", "08456468-n", "13186625-n", "09306921-n"],
    "headword": ["09306921-n", "92418615-n", "01261392-v", "13124818-n"]
  }
}
```

The first array item is the highest-ranked candidate for that method; later items have lower similarity scores. The listed IDs are still OEWN meanings, not generated labels. Their suffixes identify parts of speech, for example `-n` for a noun and `-v` for a verb. The file name is the source sense ID, so meanings of the same spelling stay separate.

The builder's default folder is in the repository. `--relationship-dir PATH` can place relationship files elsewhere. When that option is used, the builder saves the path in the selected profile at `data_paths.relationships.english.vocabulary`; the preview reads that profile setting. `--profile PATH` selects the profile explicitly. Without an override, the repository folder remains the default and no user-specific path is stored.

### 5. `preview_neighbors.py` resolves the IDs for display

The preview chooses the relationship folder from the active profile or the repository default. When a word meaning is open, it uses that meaning's OEWN synset ID to open the matching JSON file. It verifies the file's OEWN archive hash and learning scope, then looks up each neighbor ID in OEWN, obtains a member spelling, and passes the resulting word-and-sense links to the shared canvas renderer. The renderer shows the selected sense's OEWN definition.

The preview does not call the embedding model. It only reads the saved per-sense ID rankings and OEWN data. If a sense has no relationship file, the preview reports the missing record; it does not silently fall back to dictionary or authored links. Cycling to the `OEWN` input explicitly selects dictionary links. The model's `.npy` vectors and the separate `evaluation.json` report remain local under ignored `build/canvas/`; they are not the relationship records.

In short:

```text
OEWN meaning record
  → prepared text
  → embedding vector
  → Python similarity ranking
  → ranked OEWN sense IDs in one file named for the source sense ID
  → preview resolves those IDs through OEWN and displays them
```

The study compared these inputs:

- the sense definition;
- the definition with its first available example;
- the first OEWN member spelling with the definition.

It also compared them with token overlap on definitions as a simple baseline. It evaluated whether an OEWN-linked sense appeared among the first eight results. This is a useful check against dictionary links, but it is not a direct measure of a learner’s sense of discovery or enjoyment.

The latest comparison used 10,008 candidate senses and 906 query senses. First-member spelling plus definition found a linked OEWN sense in the first eight for 469 queries, with 215 at rank one. Definition alone did so for 293, definition plus example for 299, and the overlap baseline for 124. A separate no-shared-spelling check found an OEWN link in the first eight for 454 of 895 eligible queries with the first-member-plus-definition variant.

The scores show that adding a headword can help retrieve dictionary links in this sample. They do not establish that the neighbors are all useful. River-bank queries can retrieve financial-bank senses; the spelling itself can pull both senses together. The current UI keeps those senses identifiable, but that does not resolve a bad recommendation. See the full [embedding and relationship study](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#larger-withheld-link-study).

## Can we reach every meaning?

**Starting at forest n1/3 in Word mode, 245 meanings are unreachable by following saved suggestions alone.** Even if you could try every possible path through all 32 suggestions at every step, you would reach 107,290 of the 107,535 OEWN meanings, including the starting meaning. A spelling such as *forest* can have several meanings.

The files show why direction matters. *Wooded* (`02583261-a`) lists *boughed* (`01417325-s`) sixth in Word mode. Boughed's own list omits wooded. You can go directly from wooded to boughed. Getting back by following suggestions would require another path. This illustrates one link's direction. Both meanings are reachable from forest.

The [pack check](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results) measured each method separately from the same starting sense (`08455525-n`).

| Input method | Reachable from forest using outgoing links | Unreachable from forest | Reachable from any start using both directions |
|---|---:|---:|---:|
| Gloss (definition) | 107,286 | 249 | 107,535 |
| Example (definition plus example) | 107,035 | 500 | 107,535 |
| Word (headword plus definition) | 107,290 | 245 | 107,535 |

If we also let a learner follow a link backwards, the link above would allow travel from boughed back to wooded. Applying that rule to every link connects **all 107,535 meanings from any starting meaning**. The [checker](../check_relationships.py) confirmed this for each method. The [dashboard stress test](FEATURE_NAVIGATION_ALGORITHM.md#baseline-stress-test) found that the current page algorithm can expose at most 102,787 meanings from forest in ranked Word mode.

### Proposed reverse lookup for continuous pages

For each input method, build an index of the senses that point to each destination. When A lists B, looking up B in the index would also reveal A as an incoming link. The original JSON remains the source of truth. Its 32 ranked neighbors keep their exact IDs and order, and incoming links stay identifiable separately.

The [navigation proposal](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md#proposed-reverse-lookup) would let the app use those connections to populate adjacent pages. Pressing an arrow would show a different page of words while the upper panel keeps the current meaning open. The reverse index and page construction rules are still under discussion.

## Potential problems

1. **Similar does not name the relationship.** Two entries can score similarly because they share a topic or appear in similar contexts. They might be related ideas, opposites, or a poor match. The vector does not tell the app “synonym,” “part of,” “causes,” or “next step.”
2. **A lower score is not automatically a good surprise.** A distant result may be a useful bridge to another subject, or it may feel arbitrary. The model score alone does not distinguish those outcomes.
3. **Polysemy can bend the path.** Adding the spelling to a definition can pull unrelated senses together. Sense-level vectors and sense labels help keep identities separate; they do not guarantee that a sense’s nearest neighbors make sense.
4. **Scores depend on the setup.** Input wording, examples, model version, dictionary edition and candidate pool can all change the ranking. E5’s query/passage prefix choices have not yet been compared for this symmetric meaning-to-meaning task. A score cutoff or “weak” band should not be assumed to work across languages or parts of speech.
5. **Dictionary-link recovery is an incomplete quality test.** OEWN contains useful explicit relations, but it does not encode every valuable association. A model could suggest an engaging cross-sector step without matching an OEWN edge. Conversely, reproducing an OEWN edge does not prove that it creates a satisfying learning path.
6. **Full data does not establish useful suggestions or routes.** The earlier 10,008-candidate evaluation is a sample, not the full OEWN pack. The full pack has now been generated locally and passed structural validation. Semantic review and page fallback behavior remain open. Every spelling must remain reachable even when it has no good embedding neighbor.
7. **“Sector” needs a meaning in the product.** A semantic cluster could group a useful area, mix several areas, or shift when the model changes. Any visible area name or transition should be checked against the words it contains.
8. **Language support will vary.** A multilingual model can encode several languages, but its quality may differ by language. It still needs a dictionary and sense data for each supported language, and its results need language-specific review.

## Creator note

> I actually want weak matches or something that would make the user explore different sector so that it feels like a journey.

## Exploration trajectory

### Direction recorded

The creator wants the learner to sometimes leave the closest neighborhood and enter a different sector, so exploration feels like a journey. The intent recorded here is to make room for looser, surprising steps when they lead somewhere interesting. It does not make arbitrary or misleading suggestions useful by default.

### AI interpretation for discussion

An embedding could help offer more than one kind of next move:

- **Stay nearby:** a close meaning or an explicit OEWN relation gives the learner a grounded next step.
- **Follow an association:** a less direct but still understandable connection leads to a neighboring idea.
- **Step into another sector:** a deliberate bridge leads into a different topic area, then gives the learner words to explore there.

For example, a possible authored journey could move from *forest* to *wood*, then *paper*, then *writing* and *story*. That is a design sketch, not a claim that the current E5 rankings produce or validate that path. Each step needs an understandable reason or a clearly modest label.

The journey may work better as a sequence of different kinds of moves than as one list sorted from highest to lowest cosine score. A lower-ranked suggestion can be surfaced as an exploratory bridge only when it is still worth showing. The app should make its source and exploratory character visible without presenting it as a verified dictionary relation.

## Decisions still open

- What makes a looser connection worth following: human review, topic membership, learner reports, a second model signal, or some combination?
- Does the learner choose a direction or sector, or does Lattice occasionally offer a bridge while the learner follows words?
- Should the interface show one local set, separate “nearby” and “step outward” choices, or a longer optional path?
- How should the app explain why a bridge was offered when no precise dictionary relation exists?
- How should repeated, misleading, or unhelpful suggestions be reported and reviewed?
- What evidence would show that a path is enjoyable and leads to useful exploration, beyond retrieval of known OEWN links?

## Current boundary

The main app remains usable without an embedding model or service. OEWN definitions and explicit dictionary relations remain identifiable. `relationship_builder.py` is the official source for preparing embedding-based candidate neighbors; the candidates are not labeled as verified dictionary relationships. The [Explore Graph Canvas task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CANVAS.md) tracks UI integration and the full neighbor pack; the [relationship-data task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) records candidate quality and coverage; the [continuous-navigation task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) records the no-dead-end journey direction.
