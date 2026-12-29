# Task Order: Explore Graph Canvas

**Status** Canvas direction accepted. The offline sample and ranked layout were reviewed. Neighbor quality is uneven. Full generation and integration are pending. The tree remains available in Lattice and in [preview_graph.py](../../preview_graph.py).

## Try the similarity preview

Run `.\.venv\Scripts\python.exe preview_neighbors.py` after building the sample once. It reads saved ranks using the normal app environment and temporary progress. Click a word or use Tab and Enter to rebuild the local map around that meaning. Esc retraces your steps. Arrows change pages. T hides the definition.

- **P Next** cycles through 13 probes beginning with forest, river bank and bank building.
- **X Input** switches between Context, Definition and Example. Each starts on the central page.
- **V Shuffle** places the same 80 neighbors at repeatable random positions. **V Rank** restores the closest suggestions to the inner grid cells. The exact label spacing varies for readability. Distance from the current word approximates rank. Distance between two other words has no assigned meaning.

The sample shows the first distinct ASCII spellings up to 11 characters from 240 candidates, using the first member of each synset. This makes the compact comparison possible but excludes valid words and alternate spellings. A production version needs full label support. The original hand-placed preview below remains available.

## Word and definition source

**Verified 2026-12-29.** Every canvas node carries an OEWN synset ID. The visible spelling is a member of that exact synset, and the definition shown in the word panel is read from its OEWN record. The E5 file stores ranked synset IDs and scores. It does not author or replace definitions. Definition, Example and Context are alternate inputs for ranking neighbors.

The word panel shows part of speech, meaning number and OEWN. For example, forest shows `noun · Meaning 1/3 · OEWN`. Bank meanings retain separate IDs and definitions. The sample's river-bank probe shows `Meaning 7/18` with the land definition. Its bank-building probe shows `Meaning 2/18` with the financial building definition. Opening a node follows its synset ID.

The builder verifies the OEWN 2026 archive SHA-256 before embedding. The preview compares the sample's recorded archive hash with the installed dictionary before using the rankings.

## Multiple definitions for one spelling

**Creator proposal** “if we show a word we can show different definitions”.

**AI suggestion** Let the word card reveal the spelling's OEWN meanings as a selectable list. Mark the active meaning and keep its part of speech, ordinal and definition visible. Each meaning stays a separate graph node, so selecting a meaning opens its own neighborhood. This gives a learner access to every OEWN sense without blending their embedding vectors. Decide how the list expands and scrolls in compact terminals during the next TUI review. This is not yet implemented.

Showing the alternate meanings clarifies homographs such as bank. It does not make every suggested neighbor correct. Keep model suggestions distinct from OEWN-confirmed relations and retain the report path. Reluctant and unairworthy are two different entries. Their appearance requires ranking-quality work beyond showing reluctant's other meanings.

## Try the canvas

Run [preview_canvas.py](../../preview_canvas.py) from the repository root.

```powershell
.\.venv\Scripts\python.exe preview_canvas.py
```

The preview starts at *forest* on the middle page of a three-by-three map. Press an arrow key or click an edge arrow to change pages. Try going right to Camping and clicking *campfire*. The upper panel follows the open word while the map stays still. Tab and Shift+Tab select words, Enter opens the selection, Esc retraces your steps, R opens a random sample word and Q quits. T hides or reveals the definition. Full recall checks and saved history remain in the tree.

**Preview choices** The nine pages use 81 hand-picked noun meanings from OEWN 2026. Each page name seeds a different arrangement. Returning at the same terminal size restores the same positions. Compact terminals vary horizontal placement within three rows. Distance has no similarity score. The amber word is open and the small marks indicate keyboard focus. The preview uses a temporary progress store that disappears on exit. It loads no embedding model.

**Reviewed** The following command captures the terminal cells as HTML and text under the ignored `build/canvas/` folder.

```powershell
.\.venv\Scripts\python.exe preview_canvas.py --capture build\canvas
```

At 104×34 the words are staggered. At 60×16 the preview uses three compact rows. The walkthrough used clicks and arrow keys to move in all four directions and opened *campfire*. The definition stayed in place while paging. All 81 spelling and meaning pairs were checked against the local dictionary. The preview limits the definition to two lines, so long entries may be shortened.

## Goal

Let a learner explore words visually, open a word to learn its meaning, and keep moving through nearby meanings or to another area of the dictionary. The current tree is the working implementation and the reference for profile progress and Test mode. This task order replaces the tree as the target layout for Explore Graph.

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

## Execution order

1. **Done for layout review.** Build a separate TUI canvas preview using a sample of dictionary meanings. Review label density, word focus and page navigation. Vary positions across pages and keep them stable on return.
2. **Sample complete.** Generated three input variants with multilingual E5 small from OEWN 2026.
3. **Reviewed, improvements needed.** See the [sample findings](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#first-offline-sample). Compare a larger, less biased candidate pool and a dictionary baseline before choosing a model or building the full pack.
4. **Comparison available.** Review ranked and shuffled placement with the learner before settling on a layout and page strategy.
5. Generate and version the full neighbor data for the chosen dictionary release. Measure the output size, generation time, runtime lookup and coverage.
6. Integrate the canvas with Explore Graph search, profile progress, Test mode, history, Back and word-details behavior.
7. Capture and review the TUI at compact and wide terminal sizes. Check keyboard and mouse page navigation, node selection, open, search, Back and Test mode.
8. Check offline installation, coverage and the fallback for missing neighbors. Record the review results, pack licence, rebuild instructions and limitations. Preserve the tree preview for comparison when switching the app to the canvas.

## Model storage for the proposed offline build

Use a configurable shared model directory outside the checkout. The [builder](../../build_canvas_sample.py) checks `intfloat/multilingual-e5-small/onnx/model.onnx` and `intfloat/multilingual-e5-small/tokenizer.json` under the supplied root against revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`. Set the local model root in the shell. The following commands use a separate builder environment with Python 3.12.7, numpy 2.5.5, onnxruntime 1.32.0 and tokenizers 1.0.1.

```powershell
.\build\embedding-prototype-venv\Scripts\python.exe build_canvas_sample.py --model-root $env:LATTICE_MODEL_ROOT
.\.venv\Scripts\python.exe preview_neighbors.py --capture build\neighbors
```

The builder computes the complete sample score matrix in memory. For a full release, use bounded batches or a search index.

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
