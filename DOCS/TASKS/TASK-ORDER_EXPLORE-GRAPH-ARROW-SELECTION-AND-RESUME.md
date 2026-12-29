# Explore Graph — Arrow selection and resume

**Implemented · Runtime review open**

The [navigation guide](../FEATURE_NAVIGATION.md#what-the-learner-profile-already-remembers) describes the profile database and replay rules. Main Explore uses the active profile. The dashboard uses a temporary profile for each launch. The checks below remain unverified.

## Select words before changing pages

- While the canvas has focus, Up, Down, Left and Right select the nearest word in that direction. Skip empty slots. Prefer the same row or column, then the closest available slot in that direction.
- When no word remains in that direction, the same keypress moves one page in that direction through the [continuous navigation builder](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md). Do not wrap within the page.
- Moving the highlight or changing pages leaves the opened meaning unchanged. Enter opens the selection. Keep Tab cycling, clickable page arrows and Back. Update the control hints.

## Remember the last opened word

- Save the exact opened sense, map context, page coordinates and word slot in the active profile. Capture the position on the page where the user opened the word.
- On returning to Explore Graph, including after restarting Lattice, restore that page with the same meaning open and highlighted in its saved slot. Highlighting another word or paging alone must not overwrite the saved opening.
- Reuse the continuous navigation map state. Coordinates alone cannot reconstruct a generated page. If the saved location is unavailable, reopen the saved sense where possible, otherwise use the normal start.

## Acceptance checks

- [ ] In all four directions, select within a full or sparse page before crossing its edge. Only a page crossing adds a Back step.
- [ ] Open a word away from the center on a generated page, highlight another word, close and restart. Confirm the original sense, page contents and slot return.
- [ ] Check two meanings of the same spelling, separate profiles, missing saved data and a resized terminal.
- [ ] Main Explore and the dashboard use one shared canvas implementation in `vocabulary_machine/canvas_panel.py`. Confirm keyboard and mouse opening save the same position.
