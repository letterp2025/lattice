# Task Order: Code Duplication Review

**Fixes implemented. Runtime verification remains open.**

The static review scanned all 48 tracked Python files (8,843 lines) at `7db012d` on 2026-12-29. This pass applied the findings below and inspected the changed modules and callers. No application or pack runtime checks were run.

## Behavior fixes

1. **Selected meaning.** [CanvasPanel](../../vocabulary_machine/canvas_panel.py) now exposes one selected-link accessor used by canvas opening, map inspection and Details. Details follows the visible canvas selection. Test mode still hides definitions.
2. **Back history.** Canvas opening now goes through one operation that skips the current word/sense. Plain neighbor selection uses that operation too, so selecting the starting sense does not add a self-entry to Back history. Canvas labels share one formatter between plain and graphical views.
3. **Resuming generation.** [relationship_pack.py](../../vocabulary_machine/relationship_pack.py) owns complete-record validation. Both generation resume and the pack checker use it, including exact metadata, candidate membership, count, duplicate and self-link checks. Partial runtime packs retain their separate availability behavior.
4. **Question method names.** CLI help and migration messages use the labels from [reports.py](../../vocabulary_machine/reports.py). Vocabulary settings and loading messages use the same learner-facing wording. Stored source IDs are unchanged.

## Consolidated owners

| Area | Owner and callers |
|---|---|
| OEWN relationship links | `dictionary_links` in [canvas_panel.py](../../vocabulary_machine/canvas_panel.py) handles deduplication and optional topic inclusion. `dictionary_pages` and [RelationshipNeighbors](../../vocabulary_machine/relationship_neighbors.py) call it. The unused `oewn_pages` wrapper was removed. |
| Map settings | [MapSettings](../../vocabulary_machine/navigation_map.py) owns valid choices and cycling. The capture tool, relationship controls and stress study read those choices. |
| Complete pack setup | `load_validated_relationship_graphs` in [check_relationships.py](../../check_relationships.py) owns dictionary loading, scan configuration and complete-pack acceptance. Index building and navigation stress study call it. The audit CLI retains its report-on-failure path. |
| Profile relationship paths | [profile.py](../../vocabulary_machine/profile.py) uses one nested-path helper. Reading is non-creating; saving opts into creation. |
| Non-scheduled rounds | `plan_round` in [vocabulary.py](../../vocabulary_machine/vocabulary.py) owns follow-up creation, available counts and amount text after each source filters eligible items. Daily scheduling stays separate. |

## Retained comparison tools

[preview_graph.py](../../preview_graph.py) keeps its explicit `--layouts` and `--compare` historical layout-study commands. They are separate studies, not callers of the live continuous map. Its normal run and `--capture` use the shared Explore screen. [preview_canvas.py](../../preview_canvas.py) remains the fixed-scene capture helper used by [scripted navigation captures](../../capture_navigation.py). These commands were kept because they still have explicit purposes and callers.

## Verification state

Code and caller consolidation is complete by source inspection. Runtime behavior, native terminal interaction and full relationship-pack resume/audit behavior still need their relevant task-order reviews. No test suite was added or run in this pass.
