# Task Order: Continuous Explore Graph Navigation

**Status, 2026-12-29:** The full local relationship pack has been generated with 107,535 source senses and a complete 107,535-sense candidate universe. File-integrity and connectivity reporting remain pending. Continuous page generation, route rules, gateway continuity and inventory fallback remain unimplemented.

This order defines how complete sense-neighbor data and the canvas route work together. The [relationship-data task order](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) owns the embedding build and its coverage/quality report. This order owns page generation, gateways, transitions, repeats and fallback behavior.

## Creator direction

> right now we are stuck at the word "forest" and it leads to dead end.
>
> I want a continuous path where up and down and left and right will never be the end of it.

## Current behavior

The main app and E5 preview both read saved relationship JSON and show at most 32 candidate senses per input method for a meaning with a source record. A missing record is visible and does not silently substitute an authored topic list. `CanvasPanel.adjacent()` still moves only when the target coordinate already exists in `self.pages`; at a missing coordinate, that arrow does nothing. The app does not call the model at learner runtime. The complete pack currently exists only in this working copy; Git retains three tracked full-candidate examples.

The current relationship records connect by OEWN sense ID: a record lists other sense IDs, and opening one of those senses can load its own record. The three forest records prove the data shape, not full dictionary coverage or a continuous journey.

## Goal

The learner can keep moving up, down, left and right through generated adjacent pages. Each page offers meanings to open, and opening a meaning can lead into its own neighborhood. Pages preserve a visible route through shared gateway meanings or another clear transition cue. When a semantic connection is not suitable, a clearly labeled new-area continuation keeps navigation available without pretending the fallback is a relationship.

The dictionary is finite. “Never the end” means that navigation has no terminal edge; it does not promise infinitely many unique meanings. Repeats are allowed after exploration, with profile-backed exposure making revisits visible.

## Two separate layers

### 1. Sense-neighbor data

- Use an OEWN synset ID as the identity of a meaning, not its spelling. This keeps homographs such as the river and financial meanings of *bank* distinct.
- Keep one versioned relationship record per source sense. Each record contains ordered neighbor sense IDs produced offline by the chosen embedding method, with dictionary/model/version provenance and the English/Vocabulary scope.
- Link records by sense ID. When a learner opens a neighbor, load that neighbor's own record; do not merge meanings by spelling or store canvas coordinates in the relationship record.
- Build against the full OEWN 2026 sense set as both query and candidate universe. The current builder uses a fixed 10,008-sense subset, so running it for more target words alone will not provide full candidate coverage.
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

Topic groups may supply deliberate connections when useful, but complete navigation must not depend on manually assigning every meaning to a topic group.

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
4. **Completed locally, 2026-12-29.** `relationship_builder.py --all` encoded and ranked against the full OEWN 2026 sense set, reused a vector cache, and wrote 107,535 per-sense records. The full output is gitignored except for the three tracked examples. Independent validation is still pending.
5. **Create a compact pack report.** Report target-sense count and denominator, written/valid/missing records, candidate universe and completeness, unresolved neighbor IDs, isolated meanings and connected-component counts. Keep pack coverage separate from learner exploration coverage and semantic quality.
6. **Define map state and gateway rules.** Specify how seed, coordinates, active meaning, page contents, Back history and profile persistence interact. Define how the same gateway remains visible across each page boundary and what happens when the map crosses into another area.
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
