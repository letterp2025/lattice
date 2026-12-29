# Explore Graph navigation

**Decision** — Generate a page when the learner moves there. Defer building a permanent map of the dictionary until we know which layouts help people explore.

**Shared navigation** — The English → Vocabulary → Explore Graph menu and `lattice english vocabulary explore` call [open_graph](../vocabulary_machine/vocabulary.py) with the same profile and saved position. Press I for controls and selected source details. Press L to inspect the full stored list and L again to start a fresh map. Plain mode offers the same choices. Explicit OEWN relations use fixed pages. Shuffle disables incoming lookup. The [continuous navigation task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) tracks algorithm work and integration; the [learner experience task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-LEARNER-EXPERIENCE.md) tracks learner review.

## What happens when you press Right?

From the center of the *forest* Word map, Right selects *wooded*. Right again crosses to (1, 0). Forest stays open above the map. Esc restores the previous page and selection. Opening a new word starts its own map. Quit with *forest* still open and another word highlighted on (1, 0). Reopening Explore restores *forest* above that page with the cursor on the highlighted word.

The [current algorithm](FEATURE_NAVIGATION_ALGORITHM.md) remembers which meanings have already appeared. It carries words across page edges, uses deeper ranks from their saved lists, follows verified incoming references and resumes an earlier branch if local choices run out. When a new page meets an existing one, both pages share at least one meaning.

## Try and adjust the builder

Run from the checkout in a terminal at least 60 columns wide and 16 rows tall. For a complete local pack, run `.\.venv\Scripts\python.exe build_navigation_index.py` once after generation or a pack change. The details panel displays **Both directions** when a compatible index loads. Otherwise it uses **Outgoing only**. Missing records can lead to a labeled inventory continuation.

```powershell
.\.venv\Scripts\lattice.exe english vocabulary explore
```

| Control | Effect |
|---|---|
| U or click the view button | Cycle through Word → User Record → My Writing → Word |
| Arrow key | Select a word in that direction, crossing one page at the edge |
| Click an edge arrow | Move one page immediately |
| Tab / Shift+Tab | Inspect the next or previous word and its source |
| Enter or click the selected word | Open its exact meaning |
| Esc | Retrace a page step, then go back through opened words |
| G | Carry one, two or three shared words across an edge |
| B | Read one to eight candidates from each source before switching lists |
| X | Cycle Word, OEWN, Gloss and Example |
| Z / R / Q | Reset the map / open a random meaning / quit |

Changing G, B or X replays the current path from the opened sense. Click the right edge twice and the bottom edge once, then change G. Compare how many words repeat and whether you can see how the pages connect. Reset discards cached pages. Use `lattice --plain english vocabulary explore` for text controls. Developers can run `python capture_navigation.py --capture build/neighbors` for simulated captures with temporary profiles. Compact screens show as many detail rows as fit.

### Plug the builder into a canvas

```python
from vocabulary_machine.canvas_panel import CanvasPanel
from vocabulary_machine.navigation_map import MapSettings
from vocabulary_machine.relationship_neighbors import RelationshipNeighbors

canvas = CanvasPanel(RelationshipNeighbors(settings=MapSettings(overlap=2, batch=1)))
```

- [MapSettings and NavigationMap](../vocabulary_machine/navigation_map.py) own the experimental layout, generated pages and movement history. Change the algorithm here. The builder receives a starting link, an ordered neighbor reader and an inventory iterator.
- [RelationshipNeighbors.links_for](../vocabulary_machine/relationship_neighbors.py#L127) resolves a source meaning without opening it. It uses the same JSON reader as Explore and the preview.
- [CanvasPanel](../vocabulary_machine/canvas_panel.py#L80) uses the source map factory and handles comparison controls for the menu and shortcut.

## What the learner profile already remembers

**User Record** lists opened spellings by most recent visit. The [record panel](../vocabulary_machine/user_record_panel.py) shows opens, viewing time, total checks and the last visit date. Wider screens also show the first visit date. Looking through the list pauses the word timer.

**My Writing** reads the active profile's latest saved English vocabulary scan. The [writing panel](../vocabulary_machine/writing_panel.py) shows uses and file counts. Press **F** to change the [common word filter](FEATURE_COURSE_MANIFESTS.md#writing-analysis-v1), **/** to search all forms and **F** to clear a search. Forms without an exact dictionary spelling stay visible with **No entry**. Scanning again replaces the displayed sample. Older snapshots remain available in Session history.

Both lists use the [same navigation and timer controls](../vocabulary_machine/record_panel.py). Click an available spelling or use ↑/↓ and Enter to open it on the Word canvas. Another spelling opens at its first dictionary meaning. The current spelling keeps its active meaning. Scroll with the wheel, page with PgUp and PgDn, or jump with Home and End. Press Esc in either list to return without changing the map. Plain mode offers both lists by name.

Explore stores progress in `<profile>/learning/explore-en-oewn-2026.sqlite3`. [Explore opens the store](../vocabulary_machine/explore.py#L494) for that profile. The [database path](../vocabulary_machine/explore_progress.py#L18) and [table definitions](../vocabulary_machine/explore_progress.py#L42) are in `explore_progress.py`.

| Question | Existing code and meaning |
|---|---|
| Has this person opened *forest*? | [Store.exposure_status](../vocabulary_machine/explore_progress.py#L177) looks for a `words` row by spelling. The [canvas](../vocabulary_machine/canvas_panel.py#L239) uses this for New/Seen colors. |
| How often and for how long? | [Store.show](../vocabulary_machine/explore_progress.py#L116) records first and last opening times and open count. [checkpoint and pause](../vocabulary_machine/explore_progress.py#L99) track cumulative seconds. Switching between meanings of the current spelling shares the visit. |
| Which specific meaning did they check? | [Store.rate](../vocabulary_machine/explore_progress.py#L137) updates `meanings` by spelling and sense ID and saves each explanation and rating in `attempts`. [Store.history](../vocabulary_machine/explore_progress.py#L157) reads them back. |
| How many words have they opened? | [Store.coverage](../vocabulary_machine/explore_progress.py#L170) counts distinct spellings in `words`. It cannot tell which of the three forest meanings were viewed individually. |

The `graph_resume` row stores the last opened spelling and sense separately from visits and ratings. [CanvasPanel](../vocabulary_machine/canvas_panel.py) saves the map origin, source settings, visible page coordinates, contents and selected slot whenever the cursor or page changes. The open meaning can be absent from the visible page. [NavigationMap](../vocabulary_machine/navigation_map.py) replays moves and Back steps with their departure selections, including side trips. Explore checks the reconstructed page before restoring the highlight. If it changed, Explore starts a fresh map for the saved meaning. If the meaning is gone, Explore uses its normal start. Browsing updates the saved view without recording a visit to the highlighted word.

A word appearing on screen must not count as an opening. [Explore dispatch](../vocabulary_machine/explore.py#L189) calls `show` when the opened position changes. Page movement now pauses the timer. Verification of profile counts and elapsed time remains open.

## Can the learner get everywhere from forest?

With **Word** selected, following every possible sequence of saved links from forest n1/3 reaches **107,290 of 107,535 meanings**. That leaves **245** outside those paths. Each meaning has 32 outgoing suggestions, so even a meaning that nobody points to can still lead somewhere.

For example, *wooded* (`02583261-a`) lists *boughed* (`01417325-s`) sixth. Boughed's own 32 suggestions omit wooded. A reverse lookup could tell us that wooded points to boughed, letting us travel back along that same link. This example shows a one-way link. It does not imply that boughed is among the 245.

The [dashboard study](FEATURE_NAVIGATION_ALGORITHM.md#dashboard-study) reached all 107,535 meanings by continuing Right from forest in each input method with the local reverse index. Word mode took 18,606 moves and displayed 77,936 different spellings. Sense coverage does not guarantee exposure to all alternate spellings. Changing the input or opening a word starts a different map.
