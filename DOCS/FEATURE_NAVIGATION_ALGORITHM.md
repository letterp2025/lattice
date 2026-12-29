# How Explore builds a page

**Prototype under evaluation.** The [dashboard](FEATURE_NAVIGATION.md) builds one page at a time. It uses the [same saved sense lists](../vocabulary_machine/relationship_neighbors.py) as Explore. The [task order](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md) owns the test plan and rollout.

## Starting page

Each page has nine slots. The center holds the opened sense on the first page only. The eight numbers below are ranks in its saved list. This is the logical grid before the renderer adjusts label positions.

| Left | Middle | Right |
|---|---|---|
| 5 | 1 | 6 |
| 2 | Open word | 3 |
| 7 | 4 | 8 |

For forest n1/3 in Word mode, rank 3 is *wooded* and rank 6 is *tropical rain forest*. These two meanings supply the first page to the right under the default settings.

## Moving one page

1. [NavigationMap.move](../vocabulary_machine/navigation_map.py) changes the coordinate by one. An existing coordinate immediately returns its saved page and selection. The first route to a coordinate determines its contents.
2. For a new coordinate, copy **G** edge meanings to the opposite edge. Take the middle first, then the top and bottom for horizontal moves or the left and right for vertical moves. With G = 2, Right copies the middle-right and top-right nodes to middle-left and top-left.
3. [NavigationMap._fill](../vocabulary_machine/navigation_map.py) reads each copied meaning's outgoing list for the chosen input. It takes **B** entries per list in turn, starting with the middle source. A duplicate sense on the page consumes a turn but occupies no extra slot. Different meanings with the same spelling can appear together.
4. Fill the empty slots in reading order. Record the source and original rank for each new meaning. Stop when full or when all lists run out. With G = 2 and B = 1 the first two sources alternate for seven available slots.
5. If the copied sources supply no additional meanings, show **New area** and use dictionary inventory. A partial result can leave empty slots. The validated local pack supplies 32 distinct neighbors per list, so the normal nine-slot layout always has enough entries.
6. Store the page in memory. Esc reverses the last move. Opening a meaning starts another map. Changing settings replays the current direction history. Coordinates alone cannot reconstruct a map when different paths have met.

The arrow moves the canvas. The opened word stays in the upper panel. The algorithm checks duplicates only within one page. It does not consult profile visits or avoid previously displayed pages with identical contents.

## Why the current algorithm cannot show everything

Take any source on a full page. Its own sense already occupies one slot. Its first eight recommendations are distinct and exclude itself. After considering those eight IDs, each is either present already or has been added. That accounts for all nine slots at minimum. Other sources can only fill the page sooner. **Ranks 9–32 can never add a word** under the current ranked rules, even if G or B changes.

This provides a way to check a claim about every possible route without generating an infinite grid. Start at forest and follow every possible path using just the first eight outgoing IDs of every reached sense. Every word the arrows could show must lie in that set. Opening any displayed sense starts a new map containing all eight, so repeated explicit opens can reach that entire set under a fixed method. Arrow movement alone may reach fewer.

This bound assumes a complete pack, a fixed input method, and ranked order. It excludes search, Random, manual sense changes, inventory jumps and a future reverse lookup. Read the [full JSON graph comparison](FEATURE_EMBEDDING-EXPLORATION.md#can-we-reach-every-meaning) separately from the page results.

## Baseline stress test

**Measured on the local OEWN 2026 pack** `oewn-2026-ff929b69627ea097` with the builder from `c26f63a`. Run `.\.venv\Scripts\python.exe stress_navigation.py` from the checkout. The [study script](../stress_navigation.py) validates all 107,535 files and feeds their lists through the shared label resolver and the actual page builder. It saves per-route details under ignored `build/canvas/navigation-study.json`. In-memory reads isolate page behavior from disk latency.

### How many meanings could we reach from forest?

| Input | All 32 links | First eight links | Outside the first-eight network |
|---|---:|---:|---:|
| Gloss | 107,286 | 102,471 | 5,064 |
| Example | 107,035 | 100,369 | 7,166 |
| Word | 107,290 | 102,787 | 4,748 |

These are exhaustive graph traversals from forest n1/3, including forest. In Word mode, 245 senses are outside the outgoing JSON network. The page limit excludes a further 4,503. We have a definite answer to whether all senses are reachable under these rules. They are not. The precise number available through arrows alone remains unknown.

### What a learner would see

The default G = 2 and B = 1 study covered 12 starting meanings, all three inputs and six paths per start. Each run took 1,000 steps. Four paths went straight, one spiraled outward, and one used the same seeded sequence of arrow presses. The table shows mean distinct displayed spellings per Word run, including the starting page.

| Path | After 10 moves | After 100 | After 1,000 |
|---|---:|---:|---:|
| Up | 16.9 | 16.9 | 16.9 |
| Right | 29.6 | 32.8 | 32.8 |
| Down | 33.2 | 40.2 | 40.2 |
| Left | 31.5 | 39.9 | 39.9 |
| Spiral | 37.9 | 161.2 | 277.2 |
| Seeded turns | 25.0 | 125.8 | 343.2 |

- **Discovery stalled.** In 38 of 48 straight Word runs, discovery stopped by move 10. Across all six Word paths, 61,816 of 65,244 newly created pages (94.75%) introduced no new spelling for that run. Cached returns were excluded. Long straight paths dominate that percentage.
- **Coordinates can hide cycles.** Moving Right 10,000 times from forest produced 10,001 coordinates but only 11 distinct ordered grids of sense IDs. All 43 spellings appeared by move 10. Each repeated edge starts reading the same lists at rank one, so it can reproduce the same next page forever.
- **Continuity can break on returns.** In the 12 seeded Word runs, 362 of 12,000 moves crossed between pages with no shared sense. A page constructed from a different direction can already occupy the destination.
- **Settings alone did not solve it.** Comparing all 24 G/B combinations on the same 72 Word routes of 100 steps each, G = 2 and B = 8 yielded the most distinct spellings on average (94 versus 69.49 at the default). G = 3 and B = 4 had the lowest proportion of new pages with no new spelling (70.54%). Neither is a recommended default.

The 216,000 default moves, 172,800 comparison moves and 10,000 extended moves totaled **398,800**. Every page in these runs had nine distinct senses. No missing-data fallback occurred. The starts were forest, river bank, bank building, justice, reverie, apple, understand, rustle, reluctant, ephemeral, quickly and slowly. The test used a single random seed (716) and deliberately repetitive paths. It does not estimate typical usage.

### Learner review

**Reviewer observation.** Forest's first Right page includes *rain forest*, *monsoon forest* and *forested*. The next includes *rain* and *rainy season*. That sequence offers an understandable shift from trees to weather. Two *timbered* senses on the first page show why nine distinct IDs can feel like fewer choices. On the second page, *hard rush* needs its definition to explain what the learner has encountered.

**Recommendation.** Keep this version in the dashboard. Repeated pages provide little discovery and the algorithm has no recall schedule that would make those repeats deliberate practice. Try continuing each source's saved list from its next unused rank on fresh pages and compare against this baseline. Preserve the original JSON. Human comprehension, preference and delayed recall remain unmeasured. The [learner test plan](TASKS/TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md#test-plan) covers those questions.
