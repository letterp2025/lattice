# How Explore builds a page

**Current dashboard algorithm.** Generate one page when a learner enters a new coordinate. Preserve the active meaning in the upper panel. The [dashboard guide](FEATURE_NAVIGATION.md) covers controls and the [task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) tracks learner review and integration.

## Why we replaced the previous algorithm

The [retired builder](RETIRED/FEATURE_NAVIGATION_ALGORITHM.md) repeatedly filled nine slots from the beginning of the same lists. It never reached rank nine. From forest, 10,000 moves to the right produced 43 distinct spellings. The last 9,990 moves introduced none.

Three experiments isolated the problem. Each used the same forest sense, ranked Word lists and default settings. The first two were development trials. The final version is reproducible with the study below.

| Rule used for a fresh page | Distinct spellings after 10,000 Right moves | What happened |
|---|---:|---|
| Prefer senses the map has yet to display | 3,930 | Ran out of local options at move 644 |
| Also resume an earlier branch when stuck | 49,923 | Continued discovery, but outgoing links alone cannot reach every meaning |
| Also follow verified incoming references | 50,794 | Reached all 107,535 meanings by move 18,606 |

## Walk one page from forest

The first page shows the opened meaning in the center with ranks 1 through 8 around it. In Word mode the middle-right slot is *wooded* and the upper-right slot is *tropical rain forest*. Press Right to select *wooded*, then Right again to change pages. Those two meanings cross to the left edge of the next page. Forest stays open in the upper panel.

The next page includes *timbered*, *rain forest*, *grass-covered*, *rainy season* and *forested*. Crossing another page to the right reaches words including *rain* and *monsoon*. The learner can go back to exactly the same forest page. Selecting a node shows the source of the suggestion, its rank and the selected definition.

## Rules for a fresh coordinate

1. **Keep the edges connected.** [NavigationMap.move](../vocabulary_machine/navigation_map.py) transfers G meanings from the departing edge, middle first. For each other existing adjacent page, include one facing meaning if the pages would otherwise have none in common. This handles a square approached from two directions. Previously built pages keep their contents and selection.
2. **Read each source in order.** The original crossing words supply candidates. Take B available entries per source in turn. Each source uses its own saved rank order. Skip senses already displayed during this pass. Keep separate meanings of one spelling distinct. The map never rewrites the relationship files.
3. **Allow the opposite direction.** Once a source has no unused outgoing suggestion, try incoming links. If *wooded* lists *boughed* sixth, a page expanding from *boughed* can include *wooded* with the original direction and rank. Incoming links are ordered by their rank in their respective source files, then by source ID. The dashboard marks them as incoming.
4. **Resume an earlier branch.** If the edge supplies no fresh sense, go back through previously displayed sources, newest first, until one has an unused link. Place that source on the page and show where the branch resumed. Keep the shared page edge. When 128 or fewer meanings remain, periodically check the remaining meanings' links to skip exhausted sources faster.
5. **Fill spare slots.** If the page has some new meanings but too few to fill the grid, reuse earlier outgoing suggestions without duplicating a sense on that page. If usable links run out, start another pass marked as a revisit. With missing data and no usable suggestions, label an inventory continuation as **New area**. It has no suggestion rank.
6. **Remember the result.** The first route to a coordinate determines its contents. Back and reverse movement reuse that page. A map pass records displayed sense IDs in memory. Learner progress records actual visits by spelling. The dashboard leaves that profile database untouched.

## Why new pages keep discovering meanings

For a complete, unchanged pack and matching reverse index, think of the meanings already displayed as a set. As long as something remains outside it, at least one link crosses the boundary because the [pack is connected in both directions](FEATURE_EMBEDDING-EXPLORATION.md#can-we-reach-every-meaning). The builder remembers every displayed source until it has exhausted both directions. If the current edge has no new meaning, the list of unfinished sources still contains a way across.

This reasoning applies to fresh coordinates on one continuing map. Walking around the same square, changing inputs or opening a different word can revisit pages or restart the map. The number of meanings is different from the number of spellings. One sense can have several names and one spelling can represent several senses.

## Reproduce the comparison

Run these commands from the checkout with the complete local JSON pack.

```powershell
.\.venv\Scripts\python.exe build_navigation_index.py
.\.venv\Scripts\python.exe stress_navigation.py
```

[build_navigation_index.py](../build_navigation_index.py) validates all files before writing a local 42,584,452-byte index under ignored `build/canvas/navigation-incoming.zip`. It stores source IDs and ranks for three methods. It contains no pages. The dashboard loads one method at a time. It checks the pack identity, directory modification time and the original JSON rank before using an incoming edge. Rebuild after editing or regenerating the pack because in-place edits can leave the directory timestamp unchanged. Custom directories and missing or incompatible indexes run in **Outgoing only** mode.

[stress_navigation.py](../stress_navigation.py) validates the local pack again, checks reverse references against the original lists and runs the actual builder with those lists in memory. It writes `build/canvas/navigation-v2.json`. The checkout contains only three example records. A full study requires the [local build](TASKS/TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md#local-full-pack-generation-2026-12-29).

## Dashboard study

The fixed comparison uses the [same 398,800 moves](RETIRED/FEATURE_NAVIGATION_ALGORITHM.md#baseline-stress-test) as before. It includes 12 starts, three inputs, four straight routes, a spiral and a seeded random walk. The 24 G/B combinations were compared in Word mode. Three additional walks from forest ran until every sense appeared. Inventory was empty for all study runs. A new coordinate that stalled before full coverage would fail the extended walk.

| Method | Right moves to display all 107,535 senses | Different spellings displayed | Incoming placements | Resumed branches |
|---|---:|---:|---:|---:|
| Gloss | 18,485 | 78,114 | 10,696 | 1,732 |
| Example | 18,570 | 78,080 | 11,675 | 1,823 |
| Word | 18,606 | 77,936 | 11,039 | 1,827 |

In the default Word comparison, 35 of 65,244 fresh pages added no new spelling (0.05%), down from 61,816 (94.75%). Intentional returns are excluded. The 1,000-move routes averaged 5,162 distinct spellings, up from 125. No measured crossing in the default runs lost every shared meaning. The previous Word version lost continuity on 362 crossings.

A separate Word walk used the real local JSON reader with a bounded 2,048-record cache. It reached the same 107,535 senses after 18,606 moves. Most moves were fast on this machine (95th percentile 2.6 ms), but the slowest took about 0.53 seconds. The first move after coverage took 40 ms. These timings exclude terminal drawing. An earlier trial took over ten seconds on that transition before the remaining-source optimization.

## Learner assessment

The dashboard is suitable for a learner walkthrough. The first few forest pages show a recognizable shift from woodland to rainfall. They can also show multiple *timbered*, *tropical* or *rain* meanings on one page. Near the end of the extended Word walk, some runs of up to six pages introduced no new spelling despite showing new meanings. Returning to an old branch can change topic abruptly.

Keep two shared words and one suggestion per turn for the first review. One shared word gave more variety on short runs, but offered only one point of continuity. Ask learners to explain the transition, find unfamiliar words and return to a prior page. Check delayed recall separately. The tests establish discovery and continuity on the measured routes. Learner preference, comprehension and retention remain open.
