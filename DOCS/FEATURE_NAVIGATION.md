# Explore Graph navigation

**Decision** — Generate a page when the learner moves there. Defer building a permanent map of the dictionary until we know which layouts help people explore.

**Prototype** — The [navigation dashboard](../navigation_dashboard.py) plugs a configurable builder into the shared canvas. The main app and `preview_neighbors.py` still use the original finite layout. The [continuous navigation task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) tracks integration and review.

## What happens when you press Right?

With *forest* open, Right changes the lower canvas from (0, 0) to (1, 0). Forest and its definition stay in the upper panel. The next page shows a group of words. Left restores the first page and its selection. Opening a node explicitly starts a map for that meaning.

The prototype tries the following page construction rule. Its defaults are experimental.

1. Place the opened sense and the first eight saved neighbors on the starting page.
2. On a new coordinate, carry up to two words from the outgoing edge to the opposite edge of the next page. For Right, these are the middle and top cells on the right. They appear on the left of the new page.
3. Read those words' own JSON lists. Take one candidate per list in turn, keeping each list's order. Skip a sense already on this page and stop when the nine slots are full. Selecting a node shows its source word and original rank. A map page samples the lists. The shared JSON reader still exposes every saved candidate.
4. If the sources supply no additional senses, show **New area** and fill from the dictionary inventory. Inventory entries carry no suggestion rank. A missing or invalid source is reported on the dashboard.
5. Reuse an existing coordinate when paths meet. The first path to a coordinate determines its contents. A later approach from a different direction may have no shared word. This needs review before rollout.

## Try and adjust the builder

Run from the checkout in a terminal at least 60 columns wide and 16 rows tall.

```powershell
.\.venv\Scripts\python.exe navigation_dashboard.py --word forest --method headword --overlap 2 --batch 1
```

| Control | Effect |
|---|---|
| Arrow or edge click | Move one page |
| Tab / Shift+Tab | Inspect the next or previous word and its source |
| Enter or click the selected word | Open its exact meaning |
| Esc | Retrace a page step, then go back through opened words |
| G | Carry one, two or three shared words across an edge |
| B | Read one to eight candidates from each source before switching lists |
| X | Cycle Word, Gloss and Example |
| R / Q | Reset the map for the open meaning / quit |

Changing G, B or X replays the current path from the opened sense. Try Right twice and Down once, then change G. Compare how many words repeat and whether you can see how the pages connect. Reset discards cached pages. The dashboard uses no learner progress database.

### Plug the builder into a canvas

```python
from functools import partial
from vocabulary_machine.canvas_panel import CanvasPanel
from vocabulary_machine.navigation_map import MapSettings, build_map
from vocabulary_machine.relationship_neighbors import RelationshipNeighbors

factory = partial(build_map, settings=MapSettings(overlap=2, batch=1))
canvas = CanvasPanel(RelationshipNeighbors(), map_factory=factory)
```

- [MapSettings and NavigationMap](../vocabulary_machine/navigation_map.py) own the experimental layout, generated pages and movement history. Change the algorithm here. The builder receives a starting link, an ordered neighbor reader and an inventory iterator.
- [RelationshipNeighbors.links_for](../vocabulary_machine/relationship_neighbors.py#L122) resolves a source meaning without opening it. It uses the same JSON reader as Explore and the preview.
- [CanvasPanel](../vocabulary_machine/canvas_panel.py#L80) accepts a map factory. The dashboard supplies settings and handles comparison controls. Page generation stays outside the dashboard.

## What the learner profile already remembers

Explore stores progress in `<profile>/learning/explore-en-oewn-2026.sqlite3`. [Explore opens the store](../vocabulary_machine/explore.py#L494) for that profile. The [database path](../vocabulary_machine/explore_progress.py#L18) and [table definitions](../vocabulary_machine/explore_progress.py#L42) are in `explore_progress.py`.

| Question | Existing code and meaning |
|---|---|
| Has this person opened *forest*? | [Store.exposure_status](../vocabulary_machine/explore_progress.py#L177) looks for a `words` row by spelling. The [canvas](../vocabulary_machine/canvas_panel.py#L239) uses this for New/Seen colors. |
| How often and for how long? | [Store.show](../vocabulary_machine/explore_progress.py#L116) records first and last opening times and open count. [checkpoint and pause](../vocabulary_machine/explore_progress.py#L99) track cumulative seconds. Switching between meanings of the current spelling shares the visit. |
| Which specific meaning did they check? | [Store.rate](../vocabulary_machine/explore_progress.py#L137) updates `meanings` by spelling and sense ID and saves each explanation and rating in `attempts`. [Store.history](../vocabulary_machine/explore_progress.py#L157) reads them back. |
| How many words have they opened? | [Store.coverage](../vocabulary_machine/explore_progress.py#L170) counts distinct spellings in `words`. It cannot tell which of the three forest meanings were viewed individually. |

The profile has no history of pages passed or every node displayed. A word appearing on screen must not count as an opening. [Explore dispatch](../vocabulary_machine/explore.py#L189) calls `show` when the opened position changes. The existing timer can continue while panning. Before learner rollout, pause it during map browsing and verify that page movement adds neither opens nor viewing time. Keep any future map persistence separate from spelling visits and recall history.

## Can the learner get everywhere from forest?

With **Word** selected, following every possible sequence of saved links from forest n1/3 reaches **107,290 of 107,535 meanings**. That leaves **245** outside those paths. Each meaning has 32 outgoing suggestions, so even a meaning that nobody points to can still lead somewhere.

For example, *wooded* (`02583261-a`) lists *boughed* (`01417325-s`) sixth. Boughed's own 32 suggestions omit wooded. A reverse lookup could tell us that wooded points to boughed, letting us travel back along that same link. This example shows a one-way link. It does not imply that boughed is among the 245.

The [full graph check](FEATURE_EMBEDDING-EXPLORATION.md#can-we-reach-every-meaning) found that allowing every link to be traversed in either direction connects all 107,535 meanings. Reverse lookup is planned. The [dashboard stress test](FEATURE_NAVIGATION_ALGORITHM.md#baseline-stress-test) found a tighter limit. Every page starts reading at rank one and fills before rank nine. From forest in Word mode, this leaves at least 4,748 meanings unreachable. Moving Right 10,000 times yielded only 43 distinct spellings.
