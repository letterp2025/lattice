# Feature: Embeddings for Exploratory Learning

**Status:** The embedding method has been studied in an offline prototype. This document records a proposed learning direction; no embedding-based path recommendation or “weak match” mode has been accepted for implementation.

## What an embedding is

An embedding model turns a piece of text into a list of numbers. In this prototype, multilingual E5 small produces 384 numbers for a text such as an OEWN definition. The list is called a vector. Texts with similar patterns of meaning and use can produce vectors that score as similar.

Lattice compares normalized vectors with cosine similarity. The result is a ranked list: for one dictionary meaning, which other dictionary meanings scored closest in this candidate set? The score is a model similarity score. It is not a probability, a confidence that the entries are synonyms, or a judgment about what a learner knows.

An OEWN **synset ID** is the identity of a meaning node. A spelling can refer to many synsets. Keeping the sense ID lets the app distinguish, for example, the land beside a river from a financial institution even though both are spelled *bank*.

An embedding is not itself a graph, a relationship label, or a journey plan. A graph viewer can take ranked neighbors and arrange them on pages, but that placement is a display choice. In the current preview, the top 32 ranked senses are arranged over pages; the app is not plotting the whole dictionary as a 384-dimensional or 2D map.

## What Lattice has tried

The offline study uses multilingual E5 small at the recorded revision in [`study_canvas.py`](../study_canvas.py). It creates vectors from OEWN 2026 senses, ranks candidate senses, and saves a local preview data file. The model runs while preparing the data. A learner opening the main app does not need the model: the current main canvas uses OEWN links and authored topic links, and the E5 results remain in a separate comparison preview.

The study compared these inputs:

- the sense definition;
- the definition with its first available example;
- the first OEWN member spelling with the definition.

It also compared them with token overlap on definitions as a simple baseline. It evaluated whether an OEWN-linked sense appeared among the first eight results. This is a useful check against dictionary links, but it is not a direct measure of a learner’s sense of discovery or enjoyment.

The latest comparison used 10,008 candidate senses and 906 query senses. First-member spelling plus definition found a linked OEWN sense in the first eight for 469 queries, with 215 at rank one. Definition alone did so for 293, definition plus example for 299, and the overlap baseline for 124. A separate no-shared-spelling check found an OEWN link in the first eight for 454 of 895 eligible queries with the first-member-plus-definition variant.

The scores show that adding a headword can help retrieve dictionary links in this sample. They do not establish that the neighbors are all useful. River-bank queries can retrieve financial-bank senses; the spelling itself can pull both senses together. The current UI keeps those senses identifiable, but that does not resolve a bad recommendation. See the full [embedding and relationship study](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#larger-withheld-link-study).

## Potential problems

1. **Similar does not name the relationship.** Two entries can score similarly because they share a topic or appear in similar contexts. They might be related ideas, opposites, or a poor match. The vector does not tell the app “synonym,” “part of,” “causes,” or “next step.”
2. **A lower score is not automatically a good surprise.** A distant result may be a useful bridge to another subject, or it may feel arbitrary. The model score alone does not distinguish those outcomes.
3. **Polysemy can bend the path.** Adding the spelling to a definition can pull unrelated senses together. Sense-level vectors and sense labels help keep identities separate; they do not guarantee that a sense’s nearest neighbors make sense.
4. **Scores depend on the setup.** Input wording, examples, model version, dictionary edition and candidate pool can all change the ranking. E5’s query/passage prefix choices have not yet been compared for this symmetric meaning-to-meaning task. A score cutoff or “weak” band should not be assumed to work across languages or parts of speech.
5. **Dictionary-link recovery is an incomplete quality test.** OEWN contains useful explicit relations, but it does not encode every valuable association. A model could suggest an engaging cross-sector step without matching an OEWN edge. Conversely, reproducing an OEWN edge does not prove that it creates a satisfying learning path.
6. **A full dictionary is much larger than the study.** The current 10,008-candidate evaluation is a sample, not all OEWN senses. A full pack needs measured build time, storage, coverage, version compatibility and fallback behavior. Every spelling must remain reachable even when it has no good embedding neighbor.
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

The main app remains usable without an embedding model or service. OEWN definitions and explicit dictionary relations remain identifiable. Embedding output is a local, experimental source of candidate paths. The [Explore Graph Canvas task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CANVAS.md) tracks the UI and integration; the [relationship-data task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) records the model study and quality gate; the [continuous-navigation task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) records the no-dead-end journey direction.
