# Task Order: Code Duplication Review

**Open.** The static review is complete. Fixes and consolidation remain pending.

Static review, 2026-12-29. Scanned all 48 tracked Python files (8,843 lines) at `7db012d` for repeated blocks and definitions. Reviewed matching code and related callers. No runtime checks or pack inspection were performed. These are proposed changes.

## Fix behavior first

1. **Selected meaning.** [Details](../../vocabulary_machine/explore.py#L557) reads the active tree branch even when the canvas is visible. Tab changes [canvas selection](../../vocabulary_machine/canvas_panel.py#L201) independently. D can therefore describe an unrelated word or authored topic. Give CanvasPanel one selected-link accessor for opening, inspection and Details. Keep definitions hidden in Test mode.
2. **Back history.** [Plain mode](../../vocabulary_machine/explore.py#L458) offers the current node and opens it unconditionally at line 543. [CanvasPanel](../../vocabulary_machine/canvas_panel.py#L204) skips the current word and sense. Choosing forest on its starting page in plain mode can push forest onto its own Back history. Route both through one open operation and reuse the sense label formatter currently duplicated at explore.py:417 and canvas_panel.py:301.
3. **Resuming generation.** [complete_record](../../relationship_builder.py#L182) accepts 32 known IDs even with duplicates or a self link. [validate](../../check_relationships.py#L21) rejects those and checks builder metadata. A resume can keep a record that fails the subsequent audit. Move full-record validation into relationship_pack.py and use it for both paths. Retain separate requirements for partial packs at runtime. This finding describes a code path, not evidence of damaged local data.
4. **Question method names.** [CLI migration messages](../../vocabulary_machine/cli.py#L205) still use Generated and Predefined. Use the [report labels](../../vocabulary_machine/reports.py#L10) in help, migration messages and [settings](../../vocabulary_machine/vocabulary.py#L166). Preserve stored IDs.

## Consolidate next

| Area | Repeated responsibility | Proposed owner |
|---|---|---|
| OEWN links | [dictionary_pages and oewn_pages](../../vocabulary_machine/canvas_panel.py#L31) and [RelationshipNeighbors.links](../../vocabulary_machine/relationship_neighbors.py#L129) deduplicate branch links. No tracked caller uses oewn_pages. | One link iterator with explicit topic inclusion only for the legacy comparison. Remove the unused wrapper. |
| Settings | [MapSettings](../../vocabulary_machine/navigation_map.py#L24), [launcher](../../navigation_dashboard.py#L18) and [key handling](../../vocabulary_machine/relationship_neighbors.py#L185) each define the ranges. | MapSettings supplies choices and cycling. |
| Pack checks | [Index build](../../build_navigation_index.py#L8) and [stress study](../../stress_navigation.py#L149) repeat complete-pack setup, scan options and acceptance checks. | One validated graph loader with configurable worker count and status interval. |
| Profile paths | [Read and save](../../vocabulary_machine/profile.py#L169) walk and validate the same nested keys. | One helper with explicit create-on-write behavior. |
| Sessions | [Vocabulary planning](../../vocabulary_machine/vocabulary.py#L244) repeats follow-up creation, available counts and summary text at line 287. | One round planner after source-specific filtering. Keep daily scheduling separate. |

## Existing comparisons

[preview_graph.py](../../preview_graph.py#L357) uses the shared screen normally. Its --layouts and --compare flags still invoke an independent Explorer with dictionary indexing, input handling and rendering. Retiring it would remove those commands. [preview_canvas.py](../../preview_canvas.py#L59) still provides capture support to the dashboard. Keep that helper available if retiring fixed scenes.

The app and dashboard already share [NavigationMap](../../vocabulary_machine/navigation_map.py#L47). The stress study injects in-memory data into that builder. It does not implement a second page algorithm.
