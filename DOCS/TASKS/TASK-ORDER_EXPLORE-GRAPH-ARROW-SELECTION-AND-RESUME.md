# Explore Graph — Arrow selection and resume

**Implemented · Runtime review open**

The creator confirmed that resume works in main Explore. The [main app](../../vocabulary_machine/vocabulary.py) passes the active profile to Explore. The interactive dashboard is retired. `lattice english vocabulary explore` calls the same `open_graph` function as the English → Vocabulary menu. Only scripted captures use temporary profiles. The [navigation guide](../FEATURE_NAVIGATION.md#what-the-learner-profile-already-remembers) describes the saved state. The detailed checks below remain open.

## Select words before changing pages

- While the canvas has focus, Up, Down, Left and Right select the nearest word in that direction. Skip empty slots. Prefer the same row or column, then the closest available slot in that direction.
- When no word remains in that direction, the same keypress moves one page in that direction through the [continuous navigation builder](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md). Do not wrap within the page.
- Moving the highlight or changing pages leaves the opened meaning unchanged. Enter opens the selection. Keep Tab cycling, clickable page arrows and Back. Update the control hints.

## Remember the open meaning and cursor independently

- Save the exact open spelling and sense alongside the latest visible page, map context and selected slot in the active profile. Update the cursor on arrows, Tab, mouse selection, page changes and Back without requiring Enter.
- On return, including after restarting Lattice, restore the open meaning in the upper panel and the cursor on its last page. The open meaning may be absent from that page. Moving the cursor does not count as opening a word.
- Reuse the continuous navigation map state. Coordinates alone cannot reconstruct a generated page. If the saved location is unavailable, reopen the saved sense where possible, otherwise use the normal start.

## Acceptance checks

- [ ] In all four directions, select within a full or sparse page before crossing its edge. Only a page crossing adds a Back step.
- [ ] Leave forest open, move to (1, 0), select another word off center and quit without Enter. Restart and confirm forest stays open above the same page with the cursor on that other word.
- [ ] Move only the cursor, restart, then use Back and restart again. Confirm each latest position returns without opening the highlighted word.
- [ ] Check two meanings of the same spelling, separate profiles, missing saved data and a resized terminal.
- [ ] The menu and shortcut use one shared canvas implementation in `vocabulary_machine/canvas_panel.py`. Confirm keyboard and mouse opening save the same position.
