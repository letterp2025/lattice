# Task Order: Continuous Explore Graph Navigation

**Algorithm prototype stress tested; iteration continues.** The [current algorithm](../FEATURE_NAVIGATION_ALGORITHM.md) reached every OEWN sense in three extended walks. The [previous algorithm](../RETIRED/FEATURE_NAVIGATION_ALGORITHM.md) is retired. Learner experience review is tracked separately. Profile-aware repetition, saved map state and integration checks remain open.

## Algorithm feature definition

Read [How Explore builds a page](../FEATURE_NAVIGATION_ALGORITHM.md) for the current rule, example, coverage bound and measured baseline. The [navigation guide](../FEATURE_NAVIGATION.md) covers dashboard controls, the builder interface and profile records. The [relationship-data task order](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results) owns the validated input pack.

Generate only the pages requested during exploration. Use one adjustable builder in `vocabulary_machine` and the shared JSON reader. Store page coordinates, selection and routes outside the relationship JSON. Keep sense identity, source and rank visible during review.

## Test plan

| Check | Procedure | Evidence required |
|---|---|---|
| Data and reachability | Validate the complete pack. Traverse all 32 links and the ranks the builder can expose for each input. Separate outgoing, incoming and inventory steps. | Count meanings against 107,535. Distinguish an exhaustive bound from words displayed on a sample route. |
| Discovery and repetition | Build the [incoming index](../FEATURE_NAVIGATION_ALGORITHM.md#reproduce-the-comparison), then run `.\.venv\Scripts\python.exe stress_navigation.py`. Compare identical starts, directions, route lengths and settings across revisions. | Record unique senses, spellings and layouts, pages without a new spelling, longest runs without discovery and examples of cycles. |
| Continuity | Try each arrow, its inverse, a square, two routes to one coordinate, long straight paths, Back and changing input. | Restore exact contents and selection on return. A shared meaning connects each measured crossing. The opened word stays fixed during panning. |
| Sparse data | Use a temporary three-record folder plus empty, malformed and missing records. | No silent topic substitution. Show the cause and clearly label any inventory jump. Search, Random and Back remain usable offline. |
| User progress | Use fresh and previously explored temporary profiles. Compare database state before and after panning, selecting, opening and returning. | Page movement adds no opens, exposure or viewing time. Explicit opens and recall checks retain existing behavior. |
| Runtime behavior | Run the full local pack through straight, square, random and return routes. Compare page-generation latency and memory with the bounded reader cache. | Record route counts, slow transitions, cache limits and behavior when the reverse index is absent or incompatible. |
| Learner usefulness | Tracked in the [separate learner experience order](TASK-ORDER_EXPLORE-GRAPH-LEARNER-EXPERIENCE.md). | Learner judgments do not block automated algorithm experiments. |

Do not infer mastery from an open count or from the number of words displayed. Keep learner observations in the separate learner experience order. The current stress script verifies incoming references, permits all 32 ranks and requires every fresh page in the extended walks to introduce a new sense until coverage is complete.

## Creator direction

> right now we are stuck at the word "forest" and it leads to dead end.
>
> I want a continuous path where up and down and left and right will never be the end of it.

## Current behavior

The main app and E5 preview use the same `RelationshipNeighbors` and `CanvasPanel`. Opening a candidate already follows its exact OEWN sense ID. A clean checkout contains three examples. The full pack is local.

The former Page 2/4 view is available through L. The default JSON map now shares the dashboard builder across the app and dashboard. Explicit OEWN relations retain their own pages.

## Navigation contract

- The current controls pan immediately. The [arrow selection and resume task](TASK-ORDER_EXPLORE-GRAPH-ARROW-SELECTION-AND-RESUME.md) changes keyboard arrows to select words first and pan at the edge. Clicking a page arrow still pans directly. Panning keeps the active meaning in the upper panel.
- Each new page must visibly connect to the previous page through one or more shared gateway words or a clear transition marker. Page contents may include new words from relationship JSON. Opening a word is a separate action.
- Tab or clicking a word selects it. Enter or clicking the selected word opens its exact OEWN sense and changes the active meaning. Search and Random remain explicit ways to change it.
- Back returns to the prior canvas page and restores its contents and selection. Returning to a page does not alter relationship JSON.
- Generate pages from the selected relationship JSON method and versioned map state. Preserve the IDs and stored rank order in the source lists. Do not hand-edit, quality-filter, rerank or substitute topic links.
- A missing record or exhausted continuation must show its state. Any inventory continuation is labeled as a new area and does not imply a relationship.

## Execution order

### 1. Preview navigation

**Partly tested.** Simulated panel checks on forest and both bank senses at 60x9 and 100x27 canvas sizes exercised Right, Down, Left, Up and Back. All four arrow targets and nine nodes were present. The open meaning stayed fixed and the square restored its page and selection. The dashboard now uses the main Explore screen and its centered layout; native terminal review is tracked separately.

Temporary three-file, empty-list, malformed and missing-record cases each completed 100 Right moves and 100 Back steps. All restored the initial page. The three-file case entered a labeled inventory page on move 13 after using available branches. The other three cases did so on move one.

### 2. Adjust page generation

**Implemented and measured.** The builder checks all 32 ranks, uses session history to avoid repeating meanings and resumes earlier branches. The [study](../FEATURE_NAVIGATION_ALGORITHM.md#dashboard-study) includes all 24 shared-word and batch settings. Learner-facing settings review is tracked separately.

### 3. Review continuity

**Mechanically verified.** New coordinates share a meaning with each existing adjacent page. The 216,000 default moves had zero crossings without a shared meaning. Square routes restored the original selection. Whether learners can explain transitions is tracked separately.

### 4. Implement reverse lookup

**Implemented for the default complete pack.** [Build instructions and measurements](../FEATURE_NAVIGATION_ALGORITHM.md#reproduce-the-comparison) cover the local incoming index and fallback. It stores no map coordinates. The stress test checked all incoming references against validated source lists. Custom directories use outgoing lists only.

### 5. Handle repetitions

The dashboard tracks displayed senses for the current pass. It reads no learner visits. Use [existing spelling visits and sense checks](../FEATURE_NAVIGATION.md#what-the-learner-profile-already-remembers) alongside session page history. Distinguish an intentional return from a fresh coordinate that repeats an old page. Compare a preference for unopened spellings with the baseline. Keep suggested ranks intact and allow revisits when choices run out. Never mark a displayed word as opened.

### 6. Preserve map state

Save enough profile state to reproduce the first path to a coordinate, page contents, selection, input and Back history. Decide whether to store exact pages or a replayable generation log. Include layout and pack versions. Verify reopening, switching profiles and invalidation after a pack change. A coordinate alone cannot reproduce the current path-dependent layout.

### 7. Measure algorithm behavior

**[Automated comparison complete](../FEATURE_NAVIGATION_ALGORITHM.md#dashboard-study).** Continue comparing discovery, repetition, continuity and route cost as the builder changes. Learner preference, comprehension and retention belong to the separate learner experience order. A successful long walk alone does not establish learner value.

### 8. Integrate into Explore Graph

**Integrated, runtime verification pending.** Retired the separate neighbor launcher and dashboard screen. The dashboard now supplies initial settings and temporary progress to Explore. Both use the [same controls](../FEATURE_NAVIGATION.md#try-and-adjust-the-builder). Verify G/B replay, X across OEWN, Z reset, I details and hidden definitions in Test mode. The shared canvas uses the relationship source's map factory by default. Plain mode uses the same route. Verify page movement, Back, mouse selection, the timer, stored lists and profile isolation in both entry points. Saved maps remain open.

## Acceptance checklist

- [x] Define the prototype algorithm and its source of truth.
- [x] Record a reproducible baseline for discovery, repetition, connectivity and settings.
- [x] Verify continuous movement, a shared-sense crossing rule and stable returns in automated routes.
- [x] Verify access to deeper ranks and incoming links, with exact coverage claims supported by evidence.
- [ ] Verify progress, profile isolation and restored maps.
- [ ] Compare the main app and dashboard at 60x16, 104x34 and in plain mode. Check the same sense and method against JSON IDs and ranks, including ambiguous spellings, shuffle reset, missing records and explicit OEWN selection.
- [ ] Confirm equivalent behavior across app, dashboard and plain mode offline.

## Decisions still open

- Should map generation use learner exposure to prefer unseen meanings, and how should it keep JSON source order and ranks visible?
- What profile data is required to reproduce pages, selection and Back history after a restart?
- What should the app do when relationship files or the reverse index change while a saved map exists?
- What are acceptable page-generation latency and memory limits for the full pack?

## Related records

- [Embeddings for Exploratory Learning](../FEATURE_EMBEDDING-EXPLORATION.md)
- [Explore Graph Canvas](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md)
- [Explore Graph relationship data](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md)
- [`relationship_builder.py`](../../relationship_builder.py)
- [`canvas_panel.py`](../../vocabulary_machine/canvas_panel.py)
- [`word_tree.py`](../../vocabulary_machine/word_tree.py)
