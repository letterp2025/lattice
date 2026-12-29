# Task Order: Explore Graph Canvas

**Status** The canvas is integrated into English → Vocabulary → Explore Graph and shares the official Explore Graph word, progress, Test and History panels. The all-meanings OEWN picker is implemented. `relationship_builder.py` is the official offline builder for embedding-based OEWN sense neighbors. The current candidate set is incomplete and its quality is uneven. The main canvas still uses explicit OEWN and authored topic links; the E5 preview remains separate today. **Creator direction accepted 2026-12-29:** use relationship JSON as the source for main-app E5 neighbors, present its candidates as emitted, and share one implementation with `preview_neighbors.py`. The implementation is pending in [Explore Graph JSON source](TASK-ORDER_EXPLORE-GRAPH-JSON-SOURCE.md). The current three files and 10,008-sense candidate pool are not a complete pack.

For an explanation of embeddings and the proposed journey direction, see [Embeddings for Exploratory Learning](../FEATURE_EMBEDDING-EXPLORATION.md).

The finite-page boundary and no-dead-end goal are recorded in [Continuous Explore Graph navigation](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md).

## Try the similarity preview

Run `relationship_builder.py --word forest` in the embedding-builder environment to create one JSON file for each OEWN sense of that spelling under `DATA/languages/en/vocabulary/relationships/oewn-2026/`, then run `preview_neighbors.py` in the app environment. Use `--sense-id ID` to build one meaning. The preview reads saved per-sense ranks from the repository default or the active profile's custom English/Vocabulary relationship folder. Click a word or use Tab and Enter to rebuild the local map around that meaning. Esc retraces your steps. Arrows change pages. T hides the definition.

- **P Next** cycles through 13 probes beginning with forest, river bank and bank building.
- **X Input** switches between Gloss, Example, Word and OEWN. Each starts on the central page.
- **V Shuffle** places the same 32 ranked senses at repeatable random positions. **V Rank** restores the closest suggestions to the inner grid cells. Distance from the current word approximates rank. Distance between two other words has no assigned meaning.

The E5 preview reads up to 32 ranked OEWN synset IDs for the current meaning and displays a member spelling from each. Long labels are clipped to the available canvas cell. Alternate meanings that share a spelling remain separate and receive a compact sense label. The fixed-page layout review below remains available.

## Word and definition source

**Verified 2026-12-29.** Every canvas node carries an OEWN synset ID. The visible spelling is a member of that exact synset, and the definition shown in the word panel is read from its OEWN record. The E5 file stores ranked synset IDs and scores. It does not author or replace definitions. Gloss, Example and Word are alternate E5 input variants; OEWN switches the preview back to dictionary links.

The word panel shows part of speech, meaning number and OEWN. For example, forest shows `noun · Meaning 1/3 · OEWN`. Bank meanings retain separate IDs and definitions. The sample's river-bank probe shows `Meaning 7/18` with the land definition. Its bank-building probe shows `Meaning 2/18` with the financial building definition. Opening a node follows its synset ID. When two graph nodes share a spelling, the canvas adds a compact part-of-speech and meaning number to each label.

The builder verifies the OEWN 2026 archive SHA-256 before embedding. The preview compares the sample's recorded archive hash with the installed dictionary before using the rankings.

## Multiple definitions for one spelling

**Creator proposal** “if we show a word we can show different definitions”.

**Implemented.** Press **M** or click **All N meanings** in the word card to open the spelling's OEWN meanings in place. The list shows part of speech, ordinal and glosses, marks the active meaning and scrolls with arrow keys, Page Up/Down or the mouse wheel. Enter or click opens that exact sense. The current graph node remains a separate OEWN synset. At ordinary terminal heights, the collapsed card previews up to four meanings; Test mode keeps every definition hidden until the learner requests comparison.

Showing the alternate meanings clarifies homographs such as bank. It does not make every suggested neighbor correct. Keep model suggestions distinct from OEWN-confirmed relations and retain the report path. Reluctant and unairworthy are two different entries. Their appearance requires ranking-quality work beyond showing reluctant's other meanings.

## Try the canvas

Run [preview_canvas.py](../../preview_canvas.py) from the repository root.

```powershell
.\.venv\Scripts\python.exe preview_canvas.py
```

The preview starts at *forest* on the middle page of a three-by-three map. Press an arrow key or click an edge arrow to change pages. Try going right to Camping and clicking *campfire*. The upper panel follows the open word while the map stays still. Tab and Shift+Tab select words, Enter opens the selection, Esc retraces your steps, R opens a random dictionary meaning and Q quits. T hides or reveals the definition. Full recall checks and saved history use the shared Explore Graph panels.

**Preview choices** The nine pages use 81 hand-picked noun meanings from OEWN 2026. Each page name seeds a different arrangement. Returning at the same terminal size restores the same positions. Compact terminals vary horizontal placement within three rows. Distance has no similarity score. The amber word is open and the small marks indicate keyboard focus. Direct preview runs use the active profile; automated captures use a temporary profile. The fixed-page layout loads no embedding model.

**Reviewed** The following command captures the terminal cells as HTML and text under the ignored `build/canvas/` folder.

```powershell
.\.venv\Scripts\python.exe preview_canvas.py --capture build\canvas
```

At 104×34 the words are staggered. At 60×16 the preview uses three compact rows. The walkthrough used clicks and arrow keys to move in all four directions and opened *campfire*. The word card stayed fixed while paging. All 81 spelling and meaning pairs were checked against the local dictionary. The collapsed definition is clipped to its row; **M** opens the scrollable meanings list.

## Goal

Let a learner explore words visually, open a word to learn its meaning, and keep moving through dictionary links or to another area of the dictionary. The integrated canvas is the main-app layout. The tree remains a comparison, and both views share profile progress and Test mode. The E5 neighbor source stays optional until its suggestions pass the quality review.

## Accepted direction

- Show words as nodes on a two-dimensional terminal canvas.
- Place semantically close dictionary meanings near one another using precomputed embedding similarity. Do not assign semantic meaning to arbitrary random positions. A stable, small layout adjustment may separate labels that collide.
- Use a dictionary meaning as the node identity, with the word spelling and part of speech as the visible label. OEWN currently supplies 107,535 synsets and 128,063 distinct spellings; report these as different counts where relevant.
- Let the learner move the visible canvas page with up, down, left and right controls. Provide matching keyboard and clickable controls. Opening a word focuses it and shows its definition and details.
- Keep direct Search so a learner can jump to any spelling. Provide a way to reach unopened dictionary words without requiring a semantic edge.
- Keep similarity-based neighbors as suggestions. Retain OEWN's explicit relations and Lattice-authored topic groups as separately identified data. Topic groups remain optional named records with associated properties and members; they are not the full-coverage mechanism.
- Use concise, fixed prompt text where a prompt is needed, such as **Related meanings**. Embeddings do not write conversational copy. No generative model or network service is needed while learners use the app.
- Reuse the existing profile records for New/Seen color, time viewed and recall checks. Preserve Test mode and its definition-hiding behavior when transitioning to the canvas.

## Relationship data

The graph has three distinguishable sources:

1. **OEWN dictionary relations**, such as same-meaning members, broader and narrower categories, and part or member links.
2. **Precomputed similarity neighbors**, produced from sense-level text and shown as model-suggested proximity.
3. **Authored topic-group membership**, where a named group has properties and links to particular meanings.

Do not present a similarity neighbor as a verified synonym, cause, part, category or topic. Preserve the source and model/version for generated neighbor data. Use the model to prepare the data offline; the packaged app reads the prepared data without loading the model.

The [relationship-data task order](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) records the embedding candidates, quality risks and coverage questions. Use it for the data-generation and quality-report work.

## Canvas behavior to prototype

- Start with the current word centered in the visible area. Show a manageable local set of nearby nodes; do not try to print all 107,535 meaning nodes at once.
- In a later comparison, place similar meanings closer to the current meaning and compare that arrangement with random placement. The first visual preview skips embeddings.
- Keep a clear current-word focus, selected-node indicator, readable labels, and a way to reveal a node's definition without crowding the whole canvas.
- Directional buttons and arrow keys move to the adjacent canvas page. Show which direction has more canvas and preserve the selected word while panning where practical.
- Enter or click a word node to center/open that word. Search jumps to a matching word. Random selects a word independently of the canvas coordinates.
- Avoid unexplained crossing lines and label collisions. A visible edge or proximity should have an understandable source; spatial closeness alone is a similarity suggestion.
- Keep canvas navigation distinct from word selection so arrows do not unexpectedly change both the page and selected word.

## Shared panel implementation

**Implemented and captured.** The active Explore Graph screen composes small callable TUI modules instead of keeping the tree, canvas and model preview's word cards separate:

- [`graph_header.py`](../../vocabulary_machine/graph_header.py) renders title, coverage and navigation.
- [`word_panel.py`](../../vocabulary_machine/word_panel.py) renders the open spelling, OEWN meaning status, profile-backed total viewing time and active glosses.
- [`definitions_panel.py`](../../vocabulary_machine/definitions_panel.py) expands and scrolls every OEWN meaning for the current spelling.
- [`recall_panel.py`](../../vocabulary_machine/recall_panel.py) renders inline Test, answer and self-rating controls.
- [`history_panel.py`](../../vocabulary_machine/history_panel.py) renders saved recall history.
- [`tree_panel.py`](../../vocabulary_machine/tree_panel.py) renders the existing branch tree.
- [`canvas_panel.py`](../../vocabulary_machine/canvas_panel.py) renders and navigates the 2D canvas.
- [`graph_ui.py`](../../vocabulary_machine/graph_ui.py) holds shared styles, clipping, framing and wrapping.

`explore.py` coordinates these panels and the profile store. `preview_graph.py`, `preview_canvas.py` and `preview_neighbors.py` use that same screen, so their word and status panels use the selected OEWN sense and saved exposure totals. The main Vocabulary route opens the canvas; `preview_graph.py` remains the tree comparison. E5 remains optional preview data, not a dependency of the main app.

**Reviewed captures** were regenerated under ignored `build/review-shared-tree/`, `build/review-shared-canvas/` and `build/review-shared-e5/` at 104×34 and 60×16. The bank walkthrough displays the selected river meaning (7/18), scrolls through all meanings, and opens the financial institution meaning (4/18) by its OEWN ID. The compact layout also marks repeated spellings such as `bank n4/18` and `bank v15/18` separately.

## Execution order

1. **Done.** Build a separate TUI canvas preview using OEWN meanings. Review label density, focus and page navigation. Vary positions across pages and keep them stable on return.
2. **Done.** Generate multilingual E5 input variants from OEWN 2026.
3. **Done for an initial broader study; not accepted for learner use.** The [new quality findings](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#larger-withheld-link-study) compare a 10,008-sense candidate pool, 906 queries and a lexical-overlap baseline. Results remain uneven and polysemy needs sense-aware labels.
4. **Available for learner review.** Ranked, shuffled, dictionary, gloss, example and headword-input pages share the official Explore Graph UI.
5. Generate and version the full neighbor data with the official relationship builder after the quality gate is met. Measure output size, generation time, runtime lookup and coverage.
6. **Done for the dictionary-backed canvas.** Integrate the canvas with search, profile progress, Test, history, Back and OEWN meaning selection. E5 data is still a separate preview source.
7. **Done for simulated terminal captures.** Capture and review tree, fixed canvas and E5 preview at 60×16 and 104×34. Native terminal mouse review remains open.
8. Verify offline packaging, coverage and missing-neighbor fallback after a full pack exists. Record its licence, rebuild instructions and limitations. Preserve `preview_graph.py` as the tree comparison.

## Model storage for the proposed offline build

Use a configurable shared model directory outside the checkout. The [encoder](../../build_canvas_sample.py) checks `intfloat/multilingual-e5-small/onnx/model.onnx` and `intfloat/multilingual-e5-small/tokenizer.json` under the supplied root against revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`. Set the local model root in the shell. The following commands use a separate builder environment with Python 3.12.7, numpy 2.5.5, onnxruntime 1.32.0 and tokenizers 1.0.1.

```powershell
.\build\embedding-prototype-venv\Scripts\python.exe relationship_builder.py --word forest --model-root $env:LATTICE_MODEL_ROOT
.\build\embedding-prototype-venv\Scripts\python.exe relationship_builder.py --sense-id 08455525-n --model-root $env:LATTICE_MODEL_ROOT
.\build\embedding-prototype-venv\Scripts\python.exe relationship_builder.py --word forest --relationship-dir $env:LATTICE_RELATIONSHIP_DIR --profile $env:LATTICE_PROFILE --model-root $env:LATTICE_MODEL_ROOT
.\.venv\Scripts\python.exe relationship_builder.py --evaluate --model-root $env:LATTICE_MODEL_ROOT
.\.venv\Scripts\python.exe preview_neighbors.py --capture build\neighbors
```

The builder writes `<OEWN sense ID>.json` files with English/Vocabulary scope metadata. A custom `--relationship-dir` is saved to `profile.json` at `data_paths.relationships.english.vocabulary`; `--profile` selects which profile owns that override. The embedding vectors and evaluation report stay under ignored `build/canvas/`. The current neighbor candidate pool is a 10,008-sense sample, not all OEWN meanings. For a full release, use bounded batches or a search index and report candidate-set coverage.

## Acceptance criteria

- A learner can open any dictionary spelling, whether or not it has authored topic-group membership or a dictionary relation.
- The canvas uses prepared similarity data to place nearby meanings, and clearly distinguishes model-suggested proximity from explicit dictionary or authored relations.
- Users can page in four directions using both visible buttons and matching keyboard controls.
- The current meaning remains identifiable and can be opened; definitions and details remain available without making the canvas unreadable.
- The installed application needs no model download, outside service or network connection for canvas exploration.
- Profile-backed New/Seen status, viewing time, recall history and Test mode continue to work.
- The preview includes reviewed evidence that similarity-based placement is more useful than arbitrary random placement. Misleading neighbor results are visible in the evaluation record.
- Coverage reports distinguish dictionary inventory, learner exploration and relationship data; they do not claim that every possible semantic relationship has been mapped.

## Not decided

- Exact canvas projection, layout algorithm, and collision strategy.
- Number of visible nodes and what information appears on a node before it is opened.
- Whether the canvas opens at a single-word neighborhood or a larger global map.
- Whether one or several similarity-distance bands should be shown.
- Final embedding model and neighbor count.
- Model/data redistribution details for each language pack.
- Future ordering or recommendations for topic groups and other learning ways.

## Related implementation

- [Current Explore Graph tree](TASK-ORDER_EXPLORE-GRAPH.md)
- [Relationship data and embeddings](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md)
- [`word_tree.py`](../../vocabulary_machine/word_tree.py)
- [`explore.py`](../../vocabulary_machine/explore.py)
- [`en-topics.json`](../../vocabulary_machine/packs/en-topics.json)
- [`en-branch-prompts.json`](../../vocabulary_machine/packs/en-branch-prompts.json)
- [`explore_progress.py`](../../vocabulary_machine/explore_progress.py)
