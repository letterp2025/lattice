# Task Order: Continuous Explore Graph Navigation

**Status, 2026-12-29** — The full local pack has been generated. The [pack check](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#check-the-local-pack) runs separately. The navigation design below is proposed for review. The canvas still has finite pages.

This order defines how complete sense-neighbor data and the canvas route work together. The [relationship-data task order](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) owns the embedding build and its coverage/quality report. This order owns page generation, gateways, transitions, repeats and fallback behavior.

## Creator direction

> right now we are stuck at the word "forest" and it leads to dead end.
>
> I want a continuous path where up and down and left and right will never be the end of it.

## Current behavior

The main app and E5 preview use the same `RelationshipNeighbors` and `CanvasPanel`. Opening a candidate already follows its exact OEWN sense ID. A clean checkout contains three examples. The full pack is local.

In the creator's forest screenshot, “Page 3/4” is the center. `arrange()` places eight neighbors around forest, nine to the east, nine to the west and six to the north. That exhausts its 32 IDs. `adjacent()` computes the next coordinate, but `act()` and `render()` require it to exist in the current page dictionary. This explains the absent down arrow even with a full pack.

## Proposed first route

Use one sense as the center of each map location. A **gateway** is a visible neighbor that becomes the center after crossing an edge. Keep the opened word in the upper panel while the learner browses the lower map. Show the map center and the arrival cue in the lower panel.

The following steps use actual IDs from the local `headword` lists. They illustrate the proposed controls. The UI walkthrough remains open.

| Action | Center | Source of the next eight labels |
|---|---|---|
| Start | forest n1/3 | `08455525-n.json`, ranks 1–8 |
| Right via wooded | wooded | `02583261-a.json`, ranks 1–8 |
| Right via grass-covered | grass-covered | `00211373-s.json`, ranks 1–8 |
| Left | wooded | Restore its previous group and selection |
| Left | forest n1/3 | Restore the original view |

### Controls and route rules

1. **Keep all 32 candidates accessible.** Use four groups of eight around the same center. Replace “Page 3/4” with “1–8/32” and clickable previous/next controls, also bound to `[` and `]`. Preserve the current slot order and the explicit Shuffle/Rank toggle. Changing groups stays at the same coordinate.
2. **Follow a visible ID.** For a fresh move take the neighbor in the matching edge slot. In ranked group one, Up uses rank 1 (forest n2/3), Left rank 2 (dendrology), Right rank 3 (wooded), Down rank 4 (wood n4/4). Mark the destination before moving. Avoid an immediate bounce on a fresh exit by marking the next visible unused candidate in stored order if necessary. Keep every label and rank intact. Allow revisits when alternatives run out.
3. **Load one destination on demand.** Read the gateway's own file using the same input method. Show its center and first eight neighbors with an arrival cue such as “forest → wooded”. Keep the previous sense out of the candidate list unless the JSON includes it. For example, forest occurs at rank 14 under wooded. Never manufacture the reverse link.
4. **Remember the map.** Store the first center assigned to each coordinate, its group and selection, and the traversed edges. A return arrow restores the previous location even if the reverse ID is absent. When two routes meet an existing coordinate, label that exit as a map return with its destination. Preserve the existing page. A return is navigation history and makes no similarity claim. Changing groups or shuffling cannot redirect an established exit.
5. **Separate browsing and opening.** Arrow keys and edge clicks pan. Pause the opened word's timer during browsing. Tab selects. Enter or a node click opens that exact sense, updates the upper panel, resumes normal progress tracking and starts its map. Esc retraces map steps before word history. Preserve Search, Random, Test, History and the meaning picker.
6. **Handle unavailable data visibly.** Show a missing, empty or invalid record at its own center. If there is no usable outgoing ID, label the forward exit “New area” and choose a stable OEWN inventory entry, preferring an unopened spelling. Keep the jump outside the E5 list. Continue to offer return, Search, Random and explicit OEWN mode. No automatic switch to topic groups, dictionary links or a different E5 method.

### Implementation sequence

1. Let the shared `RelationshipNeighbors` resolve links for a supplied center without changing `tree.pos`. Reuse the existing ID, spelling and input-method handling. Defer scanning the entire folder for **P Next** until requested.
2. Add a shared route object in `vocabulary_machine` for both launchers. Scope it to the starting sense, input method, dictionary and pack versions. Keep a session map of coordinates and a Back stack. Record the chosen exits because different first paths can reach the same coordinate. Use stable placement from the seed and coordinate. Keep decoded records in a bounded cache. Leave cross-session route persistence open.
3. Wire `CanvasPanel` rendering and input to the same move operation. Give the text menu equivalent choices. Connect timer pause/resume in `explore.py`. Keep route state out of relationship JSON.
4. Review the example above, repeated moves in each direction, a square loop, group changes, input changes, ambiguous senses and a three-file checkout. Check saved order, selected node, timers and open counts on return, including keyboard, mouse, compact and plain modes.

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
6. **Proposed for review.** The [first route](#proposed-first-route) defines gateway rules, page contents, session state, return behavior and inventory fallback.
7. **Implement deterministic on-demand pages.** Use the accepted source-selection rules to create all four adjacent pages, maintain continuity, avoid immediate repeats and use the inventory continuation where no acceptable semantic route exists.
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
