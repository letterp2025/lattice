# Task Order: Continuous Explore Graph Navigation

**Status — Dashboard baseline tested.** The current algorithm repeats pages and cannot reach every meaning. Keep the main app and neighbor preview on their existing shared layout during evaluation. The next experiment is to advance through the stored ranks when building a fresh page.

## Algorithm feature definition

Read [How Explore builds a page](../FEATURE_NAVIGATION_ALGORITHM.md) for the current rule, example, coverage bound and measured baseline. The [navigation guide](../FEATURE_NAVIGATION.md) covers dashboard controls, the builder interface and profile records. The [relationship-data task order](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results) owns the validated input pack.

Generate only the pages requested during exploration. Use one adjustable builder in `vocabulary_machine` and the shared JSON reader. Store page coordinates, selection and routes outside the relationship JSON. Keep sense identity, source and rank visible during review.

## Test plan

| Check | Procedure | Evidence required |
|---|---|---|
| Data and reachability | Validate the complete pack. Traverse all 32 links and the ranks the builder can expose for each input. Separate outgoing, incoming and inventory steps. | Count meanings against 107,535. Distinguish an exhaustive bound from words displayed on a sample route. |
| Discovery and repetition | Run `.\.venv\Scripts\python.exe stress_navigation.py`. Compare identical starts, directions, route lengths and settings across revisions. | Record unique senses, spellings and layouts, pages without a new spelling, longest runs without discovery and examples of cycles. |
| Continuity | Try each arrow, its inverse, a square, two routes to one coordinate, long straight paths, Back and changing input. | Restore exact contents and selection on return. A shared meaning or clear transition cue explains each crossing. The opened word stays fixed during panning. |
| Sparse data | Use a temporary three-record folder plus empty, malformed and missing records. | No silent topic substitution. Show the cause and clearly label any inventory jump. Search, Random and Back remain usable offline. |
| User progress | Use fresh and previously explored temporary profiles. Compare database state before and after panning, selecting, opening and returning. | Page movement adds no opens, exposure or viewing time. Explicit opens and recall checks retain existing behavior. |
| Terminal controls | Compare 60×16 and 104×34 keyboard and native mouse use, then plain mode. | Check long labels, ambiguous senses, all four edges, selection, keyboard equivalents and readable controls. Keep simulated and native results distinct. |
| Learner usefulness | Compare baseline and candidate layouts on equivalent starting topics, alternating order between participants. Ask people to find three unfamiliar words, explain one transition and return to an earlier page without help. | Record completion, navigation mistakes, unhelpful repeats, confusing transitions and which words people chose to open. Ask for explanations again after a delay before drawing conclusions about retention. |

Do not infer mastery from an open count or from the number of words displayed. Record learner observations separately from simulated routes. The current stress script enforces the baseline eight-rank bound. When evaluating a new rule, retain the baseline and update the bound and rank checks for that rule.

## Creator direction

> right now we are stuck at the word "forest" and it leads to dead end.
>
> I want a continuous path where up and down and left and right will never be the end of it.

## Current behavior

The main app and E5 preview use the same `RelationshipNeighbors` and `CanvasPanel`. Opening a candidate already follows its exact OEWN sense ID. A clean checkout contains three examples. The full pack is local.

In the creator's forest screenshot, “Page 3/4” is one finite page in the current canvas. The current implementation splits forest's 32 candidates over those four pages. The arrows only work when an adjacent page already exists in that same fixed collection.

## Navigation contract

- Pressing an arrow or clicking a page arrow loads a **different canvas page with different words**. It pans the graph. It does not open the word nearest that arrow or change the active meaning in the upper word panel.
- Each new page must visibly connect to the previous page through one or more shared gateway words or a clear transition marker. Page contents may include new words from relationship JSON. Opening a word is a separate action.
- Tab or clicking a word selects it. Enter or clicking the selected word opens its exact OEWN sense and changes the active meaning. Search and Random remain explicit ways to change it.
- Back returns to the prior canvas page and restores its contents and selection. Returning to a page does not alter relationship JSON.
- Generate pages from the selected relationship JSON method and versioned map state. Preserve the IDs and stored rank order in the source lists. Do not hand-edit, quality-filter, rerank or substitute topic links.
- A missing record or exhausted continuation must show its state. Any inventory continuation is labeled as a new area and does not imply a relationship.

## Execution order

### 1. Preview navigation

**Partly tested.** Run [the dashboard](../../navigation_dashboard.py) on forest and both bank senses. A simulated panel check at 60×9 and 100×27 canvas sizes exercised Right, Down, Left, Up and Back. All four arrow targets and nine nodes were present. The open meaning stayed fixed and the square restored its page and selection. Full terminal and learner walkthroughs remain open.

### 2. Adjust page generation

**Baseline measured.** All 24 shared-word and batch combinations still repeated heavily. Try advancing through each source's ordered list on fresh coordinates. Keep existing pages stable. Check that ranks 9–32 can appear, record when lists are exhausted and rerun the same routes. Compare one rule change at a time.

### 3. Review continuity

**Issue reproduced.** Cached pages reached from another direction can share no meaning with the previous page. Inspect the arrival edge on every crossing. Try an explicit transition cue where the pages cannot share a word without changing their saved contents. Review whether a learner can explain the connection.

### 4. Implement reverse lookup

Build a reusable incoming-link index per method and pack version. Keep it separate from the page map. Measure index build time, size, startup and page latency. Verify each incoming reference against its original outgoing record. Preserve offline operation and handle an absent or stale index visibly.

#### Proposed reverse lookup

When A lists B, let B discover A through an incoming reference. Keep incoming references distinct from B's ranked list. The [full pack analysis](../FEATURE_EMBEDDING-EXPLORATION.md#can-we-reach-every-meaning) establishes that following every edge in either direction connects the graph. Verify which of those edges are actually accessible through the page controls.

### 5. Handle repetitions

Use [existing spelling visits and sense checks](../FEATURE_NAVIGATION.md#what-the-learner-profile-already-remembers) alongside session page history. Distinguish an intentional return from a fresh coordinate that repeats an old page. Compare a preference for unopened spellings with the baseline. Keep suggested ranks intact and allow revisits when choices run out. Never mark a displayed word as opened.

### 6. Preserve map state

Save enough profile state to reproduce the first path to a coordinate, page contents, selection, input and Back history. Decide whether to store exact pages or a replayable generation log. Include layout and pack versions. Verify reopening, switching profiles and invalidation after a pack change. A coordinate alone cannot reproduce the current path-dependent layout.

### 7. Measure effectiveness

**[Baseline results recorded](../FEATURE_NAVIGATION_ALGORITHM.md#baseline-stress-test).** Repeat the automated and learner tests above. Require the candidate to escape the documented forest cycle, improve discovery across the fixed routes and explain disconnected crossings. Report remaining unreachable senses and limitations. Review actual learner feedback before choosing settings. A successful long walk alone cannot prove complete coverage.

### 8. Integrate into Explore Graph

Once a builder is accepted, use the same factory in the main app and `preview_neighbors.py`. Preserve the exact ordered candidate list, explicit OEWN mode, meanings, search, Random, Test and History. Check timers, Back, keyboard, mouse and plain controls against the test plan. Record the accepted defaults, remaining limitations and reviewed captures in the navigation guide and README.

## Acceptance checklist

- [x] Define the prototype algorithm and its source of truth.
- [x] Record a reproducible baseline for discovery, repetition, connectivity and settings.
- [ ] Demonstrate continuous movement with understandable transitions and stable returns.
- [ ] Verify access to deeper ranks and incoming links, with exact coverage claims supported by evidence.
- [ ] Verify progress, profile isolation and restored maps.
- [ ] Review learner observations and agree on defaults.
- [ ] Confirm equivalent behavior across app, preview and plain mode offline.

## Decisions still open

- Which embedding input method and neighbor count should the learner-facing pack use?
- What qualifies as a useful farther exploration bridge, and who reviews it?
- How should the map identify a “sector”: an embedding neighborhood, authored topic group, dictionary neighborhood or combination?
- What is the precise gateway rule for all four page directions?
- How should inventory fallback pages keep the learner oriented without implying a semantic relation?
- How much should route selection avoid words the learner has already opened, and when may a sense recur?
- Which map state belongs in the profile, and which state can be reconstructed from a stable seed and route history?

## Related records

- [Embeddings for Exploratory Learning](../FEATURE_EMBEDDING-EXPLORATION.md)
- [Explore Graph Canvas](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md)
- [Explore Graph relationship data](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md)
- [`relationship_builder.py`](../../relationship_builder.py)
- [`canvas_panel.py`](../../vocabulary_machine/canvas_panel.py)
- [`word_tree.py`](../../vocabulary_machine/word_tree.py)
