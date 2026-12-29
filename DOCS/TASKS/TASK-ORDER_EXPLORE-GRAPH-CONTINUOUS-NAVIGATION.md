# Task Order: Continuous Explore Graph Navigation

**Status:** Proposed. The current canvas has a finite page set and can stop at its edge. This order defines a no-dead-end navigation experience; implementation has not started.

## Creator direction

> right now we are stuck at the word "forest" and it leads to dead end.
>
> I want a continuous path where up and down and left and right will never be the end of it.

## Current behavior

The main app builds a finite set of canvas pages from the current OEWN meaning's dictionary links and Lattice topic links. `CanvasPanel.adjacent()` moves only when the target coordinate is already present in `self.pages`. The page set is created from the current word's finite links. If a neighboring coordinate has no page, that arrow does nothing. The fixed layout preview is also a finite set of nine pages. The E5 preview has a larger but still finite sample of ranked neighbors.

So the app can show a two-dimensional arrangement, but the map is not currently continuous. Moving around forest's available pages eventually reaches a boundary. A word with fewer links can reach that boundary sooner.

## Goal

From every canvas page, the learner can move up, down, left or right to another page. The next page is created when needed, so the map has no terminal edge. The learner can keep opening words, follow connections and move into other areas without returning to the first page or searching for a new starting word.

Navigation direction describes movement across the canvas. The interface should not claim that “up” means broader, “down” means narrower, or any direction has a fixed semantic meaning unless that is deliberately designed and tested later.

## Proposed map model

**AI proposal for review:** Represent the map as an unbounded grid of page coordinates. Generate page contents on demand from a stable map seed, the active meaning, the page coordinate and the recorded dictionary/data version. Keep page generation deterministic for a given map state so redraws and returning to a page do not reshuffle its words.

Each page should have a path through to all four neighboring pages. Adjacent pages share one or more gateway meanings, or another visible continuity marker, so crossing a page boundary feels like continuing a route rather than opening an unrelated screen. A page can contain local meanings and a farther exploratory connection that opens a route into a different sector.

Use a distinct source label for each kind of connection:

1. **OEWN relation:** a relation recorded in the dictionary, such as a same-meaning, broader, narrower, part or member link.
2. **Model suggestion:** an offline-precomputed E5 neighbor. It is a similarity candidate, not an asserted dictionary relation.
3. **Exploration bridge:** a deliberately looser connection selected to help the learner enter another area. Its selection method and explanation remain open; it must not be presented as a verified OEWN relation.
4. **Inventory continuation:** a reliable fallback that keeps navigation open when a meaning has no suitable relation or model neighbor. It should identify itself as a new-area or discovery step rather than inventing a relationship.

This order does not require a model at learner runtime. E5, if selected after quality review, supplies prepared data. The app still needs an inventory fallback because the vocabulary is finite and some meanings may have no acceptable neighbor.

## Finite dictionary and repeats

OEWN contains a finite set of meanings. Lattice cannot offer infinitely many unique dictionary words from it. “Never the end” therefore means that page movement and exploration can continue; eventually a word or meaning may recur. The map should avoid immediate repeats, favor meanings not yet opened when suitable, and allow a learner to recognize a revisit. Profile exposure colors and saved viewing totals already provide part of that signal.

The map must not use an endless stream of unrelated random words to imitate continuity. A fallback page needs an honest label and a stable, understandable way to reach another area. The quality and source of that fallback need review before implementation.

## Exploration trajectory

The creator's [embedding feature note](../FEATURE_EMBEDDING-EXPLORATION.md) says the learner should sometimes leave the closest neighborhood and explore a different sector so the experience feels like a journey. This task connects that direction to navigation across pages.

**AI proposal for review:** Keep some nearby choices to ground the learner, then let a gateway choice open a farther sector. For example, a journey might move from *forest* to *wood*, then *paper*, then *writing* and *story*. This is a design example, not a path currently generated or validated by the model. A farther step needs to be interesting enough to follow and labeled according to its actual source.

The four arrow keys need not correspond to four relationship types. A route can emerge from generated adjacent pages and gateway meanings, while word selection and opening remain separate actions.

## Execution order

1. **Inspect and record the current boundary.** Capture the main canvas at forest, a word with many links, a word with few links and a meaning with no usable outgoing links. Confirm which arrows currently stop.
2. **Review the map-state design.** Decide how the map seed, page coordinates, active sense, Back history and stable page contents work together. Confirm that moving among pages does not change the profile's word-opening count or viewing timer.
3. **Choose the page continuation sources.** Specify how OEWN relations, reviewed E5 data, exploration bridges and the inventory fallback are selected and labeled. Define repeat avoidance and the behavior when a sector has no reviewed bridge.
4. **Implement on-demand page generation.** Make all four directions available from every page. Keep adjacent pages connected, deterministic on return, and separate from selection of an individual word.
5. **Preserve existing Explore Graph behavior.** Keep search, random, word opening, Back, New/Seen colors, total viewing time, Test mode, definitions and History working across generated pages.
6. **Review the experience.** Walk in all four directions through forest and several very different meanings. Check that the route introduces unfamiliar areas without looking arbitrary, gives every page a continuation, and allows sensible revisits.
7. **Measure coverage and repetition.** Record unique spellings and senses visited, repeat frequency, sector transitions, and how often each source type supplies a page. Do not call the map semantically complete because it can keep paging.
8. **Check compact and wide TUI layouts.** Review clickable arrows, keyboard arrows, node selection, page continuity, Test mode and Back at 60×16 and 104×34. Update the README and captures after the design is accepted.

## Acceptance criteria

- Every page has visible, working up, down, left and right navigation.
- An arrow always opens a distinct adjacent page, including for meanings with no OEWN links.
- Neighboring pages retain a clear continuity path through shared gateway meanings or another reviewed transition cue.
- Revisiting a page with the same map seed and data versions restores its contents and selection.
- Words and meanings can recur after the finite inventory has been explored; the map marks revisits through existing profile exposure information.
- OEWN relations, model suggestions, exploration bridges and inventory continuations are distinguishable by source.
- A weak or exploratory connection is not described as a verified synonym, cause, part or category without supporting data.
- Search and Random can still open any OEWN spelling independently of page location.
- Page movement preserves the learner's profile timer and does not count as opening a word.
- The learner can keep exploring offline without a model or network service. Prepared embedding data is optional and versioned.
- Captures and walkthroughs show no dead ends at the required terminal sizes and include both high-link and low-link meanings.

## Decisions still open

- What is the exact rule for choosing a gateway meaning and preserving continuity across all four directions?
- Should any direction encourage a different kind of exploration, or should all directions be equivalent ways to pan?
- How should the map define and identify a “sector”: a model cluster, an authored topic group, a dictionary relationship neighborhood, or a combination?
- What makes a looser bridge good enough to offer, and who reviews it?
- How should inventory fallback pages keep the learner oriented when no semantic bridge is available?
- How often may a spelling or sense recur before the map should offer a fresh area?
- Should generated map state be saved in the user profile, or can a stable seed and route history reconstruct it?

## Related records

- [Embeddings for Exploratory Learning](../FEATURE_EMBEDDING-EXPLORATION.md)
- [Explore Graph Canvas](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md)
- [Explore Graph relationship data](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md)
- [`canvas_panel.py`](../../vocabulary_machine/canvas_panel.py)
- [`word_tree.py`](../../vocabulary_machine/word_tree.py)
