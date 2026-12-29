# Task Order: Use relationship JSON as the Explore Graph source

**Closed for implementation, 2026-12-29.** [Vocabulary](../../vocabulary_machine/vocabulary.py#L473) and [navigation_dashboard.py](../../navigation_dashboard.py) both construct CanvasPanel with RelationshipNeighbors. This code review confirms shared wiring. Runtime parity across entry points, sizes and plain mode remains unverified and moves to [continuous navigation](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md). Relationship JSON supplies the original candidate IDs and ranks. Authored topics stay separate.

Only three source-sense records are tracked in the repository. The full pack is present in the current working copy but is not distributed through Git. The 10,008-sense candidate set remains in the separate study and ordinary `--word` / `--sense-id` builder paths; the local full-pack records identify their 107,535-sense candidate universe as complete. The [full local pack passed structural validation](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-pack-check-results).

## Creator direction

- The official `Lattice → English → Vocabulary → Explore Graph` journey should show the same JSON-backed candidates as the neighbor preview.
- The main app and dashboard should call one shared implementation. Do not copy the neighbor-source logic into a second module.
- Plain and small-terminal interaction must use the same relationship source and candidate list through text controls.
- Read the candidate sense IDs from the selected method in the relationship JSON and resolve each ID to that exact OEWN meaning.
- Present the candidates as stored. Do not suppress a candidate because a reviewer considers it weak or misleading, and do not silently substitute authored topic links.
- Keep the source label clear. An E5 candidate is a model-suggested neighbor, not an OEWN-confirmed synonym or relation.

## Current implementation

- [`navigation_dashboard.py`](../../navigation_dashboard.py) reads per-sense relationship JSON, starts with the `headword` method, lets the reviewer cycle through `definition`, `example`, `headword` and `dictionary`, and passes the candidates to the shared canvas panel.
- [`relationship_builder.py`](../../relationship_builder.py) writes up to 32 ordered sense IDs for each of the three E5 text methods. The current JSON stores order, not cosine scores.
- [`vocabulary.py`](../../vocabulary_machine/vocabulary.py) opens the main Explore Graph with the shared `RelationshipNeighbors` source.
- The legacy tree comparison uses manually assembled topic groups with AI-authored member lists. Those branches are separate from relationship JSON and do not feed the main canvas's E5 neighbor list.
- When a sense has no relationship file, the shared source reports missing data. Search and Random remain available; the user can explicitly switch to OEWN relations.

## Execution order

1. Extract the neighbor-source behavior into one package module that both the main app and `navigation_dashboard.py` use. Keep `navigation_dashboard.py` as a thin preview launcher.
2. Wire the main Explore Graph to the shared JSON-backed source and use the same default input method and controls as the preview.
3. Preserve each candidate's exact OEWN sense identity and stored order. Show a spelling from that sense with enough POS/meaning detail to distinguish homographs. Layout or shuffle may change positions, but must not change the candidate set.
4. Keep relationship JSON as the source of E5 candidates. Do not merge authored topic links into that list. If a separate OEWN-relations view remains available, label it as its own source and show only explicit OEWN relations in that view.
5. When a source sense has no relationship JSON, make the missing data visible and keep Search and Random available. Do not silently present authored topic links as though they came from the relationship JSON. The later continuous-navigation task owns complete-pack routing and inventory fallback.
6. State the distribution boundary accurately: the repository tracks three example source records, while a complete local pack can be generated with `relationship_builder.py --all`. Do not describe the separate 10,008-sense study as the candidate universe of the full pack.
7. Review both entry points at compact and wide terminal sizes. Confirm the main app and dashboard show the same JSON candidates for the same sense and input method.

## Original acceptance criteria

The closure above identifies checks carried forward to other orders.

- The main Explore Graph and `navigation_dashboard.py` use one shared JSON-backed neighbor-source implementation.
- For a sense with a relationship record, every valid candidate from the selected JSON method is available in the canvas with its exact OEWN sense ID. Candidate order is retained; no relevance-based filtering or reranking is applied.
- Opening a candidate opens the exact OEWN meaning recorded by its ID, including for spellings with multiple meanings.
- Shuffling changes only placement and is reversible to the stored order.
- Authored topic links are not merged into, or silently substituted for, the JSON-backed candidate list.
- A missing relationship record is reported as missing. Search and Random remain available.
- Help distinguishes the three tracked example records from a complete local pack and identifies the candidate-set size stored in each record.
- The preview and main app remain offline and do not load the embedding model at learner runtime.
- Plain and small-terminal interaction shows the same candidates and source choices as the canvas view.

## Related task orders

- [Explore Graph Canvas](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md) owns the integrated canvas and shared panels.
- [Explore Graph relationship data](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md) owns generation, provenance, full-pack coverage, connectivity and quality reporting.
- [Continuous Explore Graph navigation](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) owns gateways, deterministic connected pages and inventory fallback after a complete relationship pack is available.
