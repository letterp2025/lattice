# Task Order: Continuous Explore Graph Navigation

**Status, 2026-12-29** — Generate pages during exploration. The [navigation feature guide](../FEATURE_NAVIGATION.md) covers the configurable builder, dashboard and existing profile records. The prototype is available for review. Runtime evaluation and learner integration remain open. See the [pack check](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results) for connectivity.

This order defines how complete sense-neighbor data and the canvas route work together. The [relationship-data task order](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) owns the embedding build and its coverage/quality report. This order owns page generation, gateways, transitions, repeats and fallback behavior.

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

The precise rule for choosing page contents, placing gateways, and deciding what each arrow targets remains open. In particular, do not infer that an arrow should choose the visible neighbor in that direction as the new active word. First define how the page route connects relationship lists while retaining separate page movement and word opening.

### Proposed reverse lookup

The [pack check](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results) shows that every sense is reachable if every link can be followed in either direction. One option is to build a separate index for each input method. When A lists B, the index lets a page for B find A as an incoming link. Preserve the original JSON rankings and identify incoming links separately. This proposal leaves the arrow controls and page layout open. Full coverage through the canvas still needs verification.

### Implementation sequence

1. Define the page data contract: page identity, coordinate, seed, source sense IDs, selected JSON method and data versions. Specify how adjacent pages receive distinct words and retain gateway continuity without changing the active word.
2. Define how arrow exits get their destinations, how loops and revisits work, and how the same seed restores page contents and selection. Keep route state separate from relationship records.
3. Define missing-record and inventory continuation behavior. Keep a new-area label separate from JSON candidates.
4. Implement the shared page-navigation behavior for the main app and `preview_neighbors.py`. Keep keyboard arrows and mouse edge clicks equivalent. Keep node selection and word opening separate from panning. Provide the same page navigation in plain mode.
5. Review four directions, return, loops, repeated routes, input changes, ambiguous senses, and missing records. Check that page movement does not open words or switch the active word.

## Goal

The learner can keep moving up, down, left and right through generated adjacent pages. Each page offers meanings to open, and opening a meaning can lead into its own neighborhood. Pages preserve a visible route through shared gateway meanings or another clear transition cue. When a semantic connection is not suitable, a clearly labeled new-area continuation keeps navigation available without pretending the fallback is a relationship.

The dictionary is finite. “Never the end” means that navigation has no terminal edge; it does not promise infinitely many unique meanings. Repeats are allowed after exploration, with profile-backed exposure making revisits visible.

## Two separate layers

### 1. Sense-neighbor data

- Use an OEWN synset ID as the identity of a meaning, not its spelling. This keeps homographs such as the river and financial meanings of *bank* distinct.
- Keep one versioned relationship record per source sense. Each record contains ordered neighbor sense IDs produced offline by the chosen embedding method, with dictionary/model/version provenance and the English/Vocabulary scope.
- Link records by sense ID. When a learner opens a neighbor, load that neighbor's own record; do not merge meanings by spelling or store canvas coordinates in the relationship record.
- Build against the full OEWN 2026 sense set with `--all`. The separate single-word and single-sense study paths use a 10,008-sense subset.
- Build the pack in batches with reusable encoded vectors and a resumable process. Benchmark exact ranking on the full set; choose an approximate index only if measured runtime or memory requires it.
- Preserve candidate order. If route rules depend on score ranges, retain the score with the candidate and review the cutoff behavior; raw scores must not be treated as universal semantic truth.

Full records are necessary for following model links from one meaning to the next. They do not, by themselves, guarantee that all meanings form one connected graph or that each suggestion is useful.

### 2. Canvas route and page state

- Generate page contents on demand from a stable map seed, page coordinate, active meaning and recorded dictionary/relationship-data versions.
- Keep a page's contents and selection stable when returning to it with the same map state.
- Make every arrow open a distinct adjacent page. Up, down, left and right are canvas movement directions; they do not imply four relationship types.
- Carry one or more shared gateway meanings across adjacent pages, or show an equally clear transition marker, so a page change feels connected.
- Keep page coordinates and route history separate from the versioned per-sense relationship records.

## Exploration trajectory and connection sources

The learner should have nearby choices to follow and occasional routes into a different area. A weaker model rank is not automatically a useful bridge. The rule for choosing a farther step needs review before the UI presents it as an exploration route.

Keep these sources identifiable in the data and experience:

1. **OEWN relation:** a named relation recorded by the dictionary.
2. **Model suggestion:** an offline-precomputed E5 neighbor. It is a similarity candidate, not a verified synonym, category, cause or other named relationship.
3. **Exploration bridge:** a deliberately looser step chosen to lead into another area. Its selection and review rules are still to be defined.
4. **Inventory continuation:** an honest new-area fallback used when no suitable semantic continuation exists. It must not invent a relationship.

Authored topic groups belong to the legacy tree comparison. The proposed E5 map follows only the selected JSON list for relationship steps.

## Finite dictionary, repeats and fallback

- Prefer suitable meanings the learner has not opened when choosing fresh local or bridge candidates.
- Avoid immediate repeats when other suitable candidates exist. Allow and visibly identify revisits after the finite inventory has been explored.
- Use profile exposure records for seen/unseen state and retain the existing rule that moving pages does not count as opening a word or add to its viewing timer.
- Keep search and Random able to reach any OEWN spelling independently of the current route.
- If a meaning has no acceptable OEWN or model continuation, use a stable inventory continuation with an explicit new-area label. Do not use unrelated random words while implying a semantic link.

## Execution order

1. **Record the current boundary.** Review the main canvas at a high-link meaning, a low-link meaning and one with no relationship JSON. Capture which arrows currently stop, confirm missing-record behavior, and verify that authored topic groups are not silently substituted for JSON neighbors.
2. **Finalize the relationship-pack contract.** In the relationship-data task order, define record/version fields, full-candidate semantics, score/rank storage, reproducible builder settings and the expected file for each OEWN sense.
3. **Pass the sample quality gate.** Review common/rare, concrete/abstract, ambiguous and varied-part-of-speech meanings. Record close, useful-loose and misleading results. Choose the learner-facing input method and neighbor count, and decide how a farther candidate may be considered as a bridge. Do not infer a universal “weak” cutoff from cosine scores alone. Do not use a full pack as learner-facing data until this review supports the selected method.
4. **Completed locally, 2026-12-29.** `relationship_builder.py --all` encoded and ranked against the full OEWN 2026 sense set, reused a vector cache, and wrote 107,535 per-sense records. The full output is gitignored except for the three tracked examples.
5. **Checker implemented.** Review the [pack report](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#check-the-local-pack) for missing records, unresolved IDs and directed reachability. Keep learner exposure and semantic quality separate.
6. **Open for discussion.** Consider the [reverse lookup](#proposed-reverse-lookup) when defining page contents, gateways, return behavior and fallback.
7. **Prototype available.** Compare the [on-demand page settings](../FEATURE_NAVIGATION.md#try-and-adjust-the-builder) before choosing defaults. Review repeated words, routes that meet from different directions, missing records and inventory continuation.
8. **Integrate without regressing Explore Graph.** Preserve word opening, search, Random, Back, New/Seen colors, accumulated viewing time, definitions, Test mode and History. Page movement alone must not increment word opens or the timer.
9. **Walk routes and measure the experience.** Navigate all four directions from forest, bank, abstract meanings, low-link meanings and other distinct areas. Measure unique senses/spellings, repeated nodes, sector transitions and the source used for each transition. Review whether the route feels connected and whether farther steps are understandable.
10. **Review compact and wide TUI layouts.** Check mouse and keyboard navigation, gateways, labels, fallback notices and progress behavior at 60x16 and 104x34. Save reviewed captures and update the README after the implementation is accepted.

## Acceptance criteria

- The full relationship pack declares the complete OEWN candidate universe and has one valid source record per OEWN sense, or a report explicitly accounts for each missing record.
- The representative sample quality gate is recorded before a full pack is used for continuous routes. Existing sample JSON stays visible as emitted and is not quality-filtered.
- Every stored neighbor ID resolves to a meaning in the exact recorded OEWN release. Pack coverage and candidate-set completeness are reported separately from semantic quality.
- Opening a model-suggested sense can load its own relationship record and continue the path without a model or network call.
- Every page exposes working up, down, left and right navigation to a distinct adjacent page, including when the current meaning has no suitable semantic neighbor.
- Adjacent pages share a gateway meaning or a reviewed visible transition cue.
- OEWN relations, model suggestions, exploration bridges and inventory continuations are distinguishable and never mislabeled as one another.
- Reopening a page with the same map seed and data versions restores its contents and selection.
- Suitable unseen meanings are favored; revisits are allowed and visible after the finite inventory is exhausted.
- Search and Random remain able to open any OEWN spelling regardless of current page.
- Page movement does not count as opening a word or increase the user's viewing timer.
- The learner can continue offline. Prepared embedding data is optional at runtime and versioned.
- Reviewed route walkthroughs show no dead ends at required terminal sizes and include high-link, low-link, ambiguous and weak-connection cases.

## Decisions still open

- Which embedding input method and neighbor count should the learner-facing pack use?
- Does full-set exact cosine ranking meet measured build-time and storage targets, or is an approximate index needed?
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
