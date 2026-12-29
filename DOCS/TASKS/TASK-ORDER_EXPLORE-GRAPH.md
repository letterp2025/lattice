# Explore Graph for English vocabulary

**Status, 2026-12-29:** The profile-backed Explore Graph panels, inline Test mode and tree are implemented. English → Vocabulary → 0. Explore Graph opens the 2D canvas with relationship-JSON-backed E5 neighbors by default and a separate explicit OEWN input. The tree remains available through `preview_graph.py` and contains the legacy AI-authored topic-group lists. A full 107,535-sense relationship pack was generated locally; only three records are tracked and the rest are gitignored. Integrity, connectivity and learner review remain open; see [Explore Graph relationship data](TASK-ORDER_EXPLORE-GRAPH-RELATIONSHIP-DATA.md).

**Implemented** [Explore Graph in Test mode](TASK-ORDER_EXPLORE-GRAPH-TEST-MODE.md) replaces the original separate recall screen. The current definition appears during comparison only.

## Current implementation

Open **0. Explore Graph** from the built-in English Vocabulary screen. It uses the shared word/profile panels with the 2D canvas. [Controls and examples](../../README.md#explore-graph) cover the interactive tree and its navigation conventions. The [canvas task order](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md) records the canvas behavior and the panels shared by the canvas, tree and E5 preview. The [menu renderer](../../vocabulary_machine/terminal.py) starts numbering at zero for this menu and keeps Learn today selected when available. Custom packs do not use this English graph.

The [word tree](../../vocabulary_machine/word_tree.py) indexes OEWN synset members, meanings and incoming category links when opened. It also reads member, part and substance relations. The [terminal view](../../vocabulary_machine/explore.py) reveals one connection group at a time, with up to three choices per branch and access to all remaining choices. Search looks up spellings or prefixes independently of rank, question availability or topic membership. Back restores the previous word, sense, revealed groups, branch and selection for the duration of the visit. Browsing records word openings and viewing time in the active profile without changing Learn today review dates or test results.

### Progressive connection reveal

**Implemented for learner review.** Opening a word shows its headword, meaning and first connection group. The remaining groups appear automatically, one every 0.8 seconds, in top-to-bottom order. Any keyboard or mouse input stops the sequence so the tree does not move while the learner acts. On wider terminals, press N or click **Show remaining now**; on the compact layout, press N or click **N Show rest**. The compact text fallback does not animate; it offers **Show remaining groups now** to display all groups immediately. Back restores the previous word and its revealed groups, then resumes the sequence if any groups remain.

This is a short, timed sequence that lets the learner see each relationship group arrive separately. The 0.8-second interval is an initial design choice for learner review.

Keep coverage above the word panel. Place the current spelling, status and definition in the upper panel. Place navigation shortcuts beside the title and progress on terminals at least 80 columns wide and 17 rows tall. Stack them above the word on smaller terminals. Reserve the space between panels for Test and History. The lower panel contains only the branches. As groups appear, scroll the lower panel independently so the word and controls stay in place.

### Explore progress and recall checks

Leave a blank line above the open word and on both sides of the definition. At 19 rows or taller, show the open word in three rows of block lettering with its original spelling alongside. Use bold text for longer words that do not fit, unsupported characters and shorter terminals. The timer and rating never determine the size of the lettering. Test mode reserves the same definition space and adds one answer row above the branches. At 16 rows the title shares a row with coverage, and branch navigation shares the heading line to keep the word buttons visible.

The bold, unfilled **[ T Start test ]** button sits immediately to the left of **H History**. The entire button is clickable. It stays in place when there is no history and changes to **[ T Exit test ]** in Test mode. The header identifies the active mode.

In both modes the first navigation row shows only **Branch**, **Word** and **Enter Open**. Highlighting a word moves the selection without showing a preview. The control panel omits **+ All**. Use **+N more** on a branch to see additional words. The **M** and **D** shortcuts remain available. Clicking the meaning counter cycles meanings, and clicking a visible definition opens Details.

**Implemented for learner review.** The [progress store](../../vocabulary_machine/explore_progress.py) saves Explore Graph data in the active profile at `learning/explore-en-oewn-2026.sqlite3`. Use SQLite so updates touch indexed word and meaning rows instead of rewriting a growing progress file as the learner explores the 128,063 dictionary spellings. Keep dictionary opening history and self-rated recall as separate signals. Count a spelling as explored after it is opened. Track total time spent viewing that spelling and the number of openings. Key recall checks by spelling and OEWN synset so the learner's different meanings stay distinct.

| Table | Saved information |
|---|---|
| `words` | Exact spelling, first and last opening time, opening count, and accumulated viewing seconds. |
| `meanings` | Spelling and OEWN synset, check count, last check time and rating, and counts for each self-rating. |
| `attempts` | One row per completed check with spelling, synset, answer text, self-rating and timestamp. |

The top of Explore Graph shows explored spellings out of the dictionary spelling count and the percentage covered. Graph word buttons use the spelling-wide profile record: unopened spellings use the New color and opened spellings use the Seen color, across all their meanings. A meaning's latest self-rating appears in the selected meaning's top status line; it does not change the word button's exposure color. Time and opening count stay visible as spelling-level exposure information and do not imply understanding. The [status records task order](TASK-ORDER_EXPLORE-STATUS-RECORDS.md) defines this split between global word exposure and sense-specific recall ratings.

**Explore mode** is the default. It shows the current definition and connection groups. Press **T** to browse in Test mode with definitions hidden. Click the answer field or press **E** to type. **Show definition** compares the answer inline and makes the four self-ratings available. Saving a rating updates the selected meaning and returns to browsing in Test mode. Press **T** again to restore Explore mode. Do not claim the self-rating is an objective vocabulary-level score.

Progress is private to the active profile and scoped to `oewn:2026`. Opening a word records a visit. Leaving it adds elapsed viewing time. Recall data is sense-specific while coverage counts distinct dictionary spellings. Custom language packs and other languages do not share this file. After rating, **E Try again** starts another attempt. **H History** lists saved answers and ratings for the word across meanings.

**Subtasks completed**

- [x] Persist word openings and accumulated viewing time in a profile-backed store.
- [x] Show explored spelling count and percentage against the OEWN 2026 dictionary.
- [x] Mark unopened, opened and latest self-rated recall states with distinct colors and readable labels, and omit the repeated code from new-word buttons.
- [x] Keep exposure time separate from recall ratings.
- [x] Add a Test action that hides the definition, accepts an explanation, offers an explicit definition reveal and records a self-rating.
- [x] Keep Explore mode as the default with the definition visible.
- [x] Pin the word panel and controls above the scrollable branch panel.
- [x] Color graph word buttons from spelling-wide New/Seen profile records and show the four rating buttons only during comparison. For details, see the [status records task order](TASK-ORDER_EXPLORE-STATUS-RECORDS.md).

Eight [starter topic groups](../../vocabulary_machine/packs/en-topics.json) use stable IDs under `en.topic.`. **Creator clarification, 2026-12-29:** Lattice manually assembled the group branches and AI authored their member lists. Each member identifies a spelling and specific OEWN synset; examples and prompt wording are stored with the group. The tree marks these legacy invitations with **· topic**. Details names the source. The separate [learning ways proposal](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md#selectable-learning-ways) still covers future topic selection in Learn today.

**Previewed.** From the repository root, run the commands below separately to open Tree directly or capture the automatic reveal walkthrough with an isolated profile.

```powershell
.\.venv\Scripts\python.exe preview_graph.py
.\.venv\Scripts\python.exe preview_graph.py --capture build\graph-panels
```

The integrated capture records automatic group-by-group reveal at 104 by 34 and 60 by 16, the camping to shelter to architecture path, Back restoration, and the Forest sounds group. It also captures the immediate reveal-rest control and a recall check from hidden definition through explicit definition reveal and self-rating. The four rating buttons appear on reveal at both sizes. New/Seen word colors are driven by the profile's spelling-wide opening record. Native terminal mouse behavior remains unverified.

## Creator direction

> create 0. Explore Graph

> the important is that the user can have experience exploring the language .. this more about discovering the design of it

Give the learner a way to wander through the entire dictionary, even when they have no particular word in mind. The [learning ways proposal](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md#selectable-learning-ways) leaves room for `topic_group` later. The dictionary already provides meaningful connections to follow today.

## Original entry point proposal

Place **0. Explore Graph** at the top of English → Vocabulary. Keep **Learn today** selected when the screen opens so Enter still starts the planned session. Pressing 0 or clicking the new row opens the explorer directly.

```text
LATTICE                    English / Vocabulary

10 questions  ·  Saved question bank

   0. Explore Graph
 > 1. Learn today
   2. Answer format   Multiple choice
   3. Look up a word

   4. Settings
   5. Session history

Esc Back    Home    D Details
```

Keep Look up a word for a direct definition. Explore Graph invites the learner to follow connections.

## What a learner could discover

**AI suggestion.** Open with a few interesting starting words, a search field and **Surprise me**. Give each starting word a short clue that suggests a question. For example, *What changes when forest is a verb?* A learner can also browse the whole alphabetical index or zoom out to a map.

Selecting **forest** reveals three meanings. Give each a short label before showing its connections. These examples come from the local dictionary. The short labels are proposed interface copy.

| Meaning of forest | What the learner can follow |
|---|---|
| Trees and other plants · noun | **woods** shares this meaning. **Vegetation** is broader. **Grove**, **jungle** and **rainforest** are more specific. |
| The land covered by trees · noun | **Woodland** shares this meaning. **Biome** is broader. **Riparian forest** is more specific. |
| To establish a forest · verb | **Afforest** shares this meaning. **Plant** is broader. **Reforest** is more specific. |

One possible terminal view after choosing the first meaning follows.

```text
Explore Graph                         Search  /

                    vegetation
                        ↑ broader
    wood, woods  ──  FOREST  ·  noun       1 of 3
    same meaning        ↓ kinds
              grove   jungle   rainforest   +5

    The trees and plants in a densely wooded area

    Change meaning     More kinds     Back
```

Selecting **rainforest** moves it to the center. Show **forest → rainforest** above the definition and explain that a rainforest is a kind of forest with heavy annual rainfall. Offer **rain forest** as another spelling. Back restores the previous meaning, expanded branches and focus. The learner can now take the **grove** branch or try the verb.

Keep labels readable and positions stable while browsing. Use text to explain each connection even when colors distinguish it. Offer a selectable list alongside a dense graph, with equivalent keyboard and mouse navigation. Keep the trail local to the visit. Browsing alone should leave [Explain coverage](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md), review dates and results untouched.

## How large is the graph?

**Inspected locally.** The [OEWN 2026 core archive](../../DATA/dictionaries/oewn/2026/DATASET.md) supplies the following counts. The [predefined pack builder](../../vocabulary_machine/oewn_predefined.py) selects one meaning per entry for its reference cards. Use the original archive for the graph to preserve the other meanings.

| Count | What was counted |
|---:|---|
| 128,063 | Distinct spelling strings, preserving capitalization |
| 136,018 | Entries keyed by spelling and original part-of-speech key |
| 185,181 | Individual senses linking entries to meanings |
| 107,535 | Synsets, each representing one shared meaning |
| 88,106 | Explicit broader-meaning links in the `hypernym` field |

**AI suggestion.** Model each word entry and each shared meaning as a node. Keep the original sense ID on each entry-to-meaning link. Scope identities to the language, source and release. The first model would contain **243,553 nodes and 273,287 links** before adding other relation types. A narrower-meaning link can be read by following a broader-meaning link backwards. Show familiar words on screen and keep the IDs behind them.

The counts can be reproduced by reading `src/yaml/entries-*.json` inside the ZIP, counting spelling keys, their part-of-speech records and each record's `sense` array. Count the IDs and sum the lengths of `hypernym` arrays across the noun, verb, adjective and adverb synset files. For the example above, inspect `08455525-n`, `09306921-n`, `01570669-v` and `08456118-n`.

Two findings affect the design.

- **Sparse areas.** 13,740 meanings have a single sense link and no broader or narrower link in this model. Other relation types may exist. Keep every entry reachable through search and the index, including unranked words, phrases and words without questions. Offer another starting word if there is nowhere to go.
- **Crowded areas.** The verb meaning `00126072-v` for *change* has 433 incoming broader-meaning links. Show a few examples, the remaining count and a way to browse or filter the complete list. On the overview, reveal more labels as the learner zooms in. Explain connections from the source data. Spatial proximity alone cannot establish a topic, shared root or word history.

## Which libraries could work?

**Documentation reviewed.** These are candidates. Rendering speed, readability and integration with Lattice have yet to be measured.

| Candidate | Best use in Lattice | Tradeoff to investigate |
|---|---|---|
| [Sigma.js and Graphology](https://www.sigmajs.org/) | A local browser map with pan, zoom and progressively visible labels. The project describes WebGL rendering at the scale of hundreds of thousands of nodes and edges. Try its [adjustable large graph demo](https://www.sigmajs.org/examples/core/large-graph/). | Drawing the graph, computing useful positions and reading word labels are separate challenges. Compare precomputed positions with a smaller view on the target hardware. |
| [Netext with Textual](https://mahrz24.github.io/netext/user-guide/textual-widget/) | An interactive terminal diagram with clickable nodes and edges. Its [widget API](https://mahrz24.github.io/netext/api/textual-widget/) supports zoom and a viewport. | Lattice uses [prompt_toolkit](../../pyproject.toml). The Textual widget needs a separate view or integration work. Compare with a simple grouped list in the existing terminal. |
| [Cytoscape.js](https://js.cytoscape.org/) | A browser view focused on one word, with styled relationships and built-in layout choices such as concentric rings. | Check dense branches and [label and edge costs](https://js.cytoscape.org/#performance) before considering the full map. |

[Visuwords](https://visuwords.com/page/about) is a useful design reference. It lets people inspect WordNet definitions by touching nodes and drag nodes apart to clarify links. For Lattice, compare that freedom with a fixed arrangement where broader meanings stay above the word and narrower meanings below.

## Original terminal design comparison

**Implemented for design review.** Run the [standalone preview](../../preview_graph.py) from the repository root. It uses Lattice's existing prompt_toolkit dependency and local dictionary. It opens directly on *forest* without reading a learner profile or changing the Vocabulary menu.

```powershell
.\.venv\Scripts\python.exe preview_graph.py --layouts
```

Press **A**, **B** or **C**, click a view name or use Tab to switch layouts while keeping the same word, meaning and selected connection.

| View | What to look for | Limitation |
|---|---|---|
| A · Map | The current word sits between broader and equivalent words. More specific meanings branch below. | Long labels can be shortened to fit the branches. |
| B · Tree | Each branch has a heading. The learner can read one group at a time from top to bottom. | The current word is further from the last group. |
| C · Split | Moving through the list shows each candidate's definition before opening it. | The list uses symbols for the relationships. The selected row gets a written explanation. |

Try opening **rainforest** with Enter. Press Esc to return, then M to see the other meanings of *forest*. Use Up and Down or click a word to select it. Enter opens that word. Arrows continue through the groups when only part of the list fits. Esc at the starting word or Q exits. To start elsewhere, pass an exact dictionary spelling such as `--word change`.

**Previewed.** The local comparison sheet shows the same word and selection in all three layouts. Generate it with the command below, then open `build/explore-graph/comparison.html`. The output is ignored by Git.

```powershell
.\.venv\Scripts\python.exe preview_graph.py --compare build\explore-graph\comparison.html
```

Reviewed the 72-column color comparison and a simulated 60 × 16 terminal. Switching views, opening *rainforest*, returning to *forest* and changing its meaning preserved the expected focus. The preview starts on the first noun meaning with three example branches placed first for comparison. It uses synset members and broader and narrower links, with one representative spelling per related meaning. It offers no global search or full map yet. Native Windows Terminal mouse behavior and learner preferences still need review.

## Tree design review

**Creator direction**

> I prefer going with B - Tree as it more clear than the other two. It is known so it is intuitive. What we are missing on the tree is more path access

> "More specific" is doing a lot of things.

> We can have more random word association but this needs more higher level grouping.

> I dont understand "Broader"?

> let us design on the task order to find a way to make the branch name such "Category" , "Topic" be more human like .. like netflix row "If you .." "This is..." like the branch is talking to you

## Branches that speak to the learner

**Implemented for review.** The creator chose Tree and asked for conversational branch names. The exact English phrases are AI suggestions now available for learner review. The [English prompt catalog](../../vocabulary_machine/packs/en-branch-prompts.json) holds the wording. The [topic pack](../../vocabulary_machine/packs/en-topics.json) holds the AI-authored group member lists, examples and prompt choices.

| Dictionary relationship | Example heading | Choices from the dictionary |
|---|---|---|
| Category | What group does this belong to? | vegetation |
| Same meaning | You could also say… | wood, woods |
| More specific nouns | Explore different kinds of forest | grove, jungle, rainforest and five more |
| More specific verbs | What are some ways to do this? | re-afforest, reforest |
| Members | What can it include? | underbrush, tree |
| Parts of a tree | What parts does it have? | trunk, crown, limb and others |
| Materials | What’s it made of? | sapwood, heartwood for the tree meaning |

**Design decisions.** A question can introduce choices that differ in number or grammatical form. A fixed opening such as “A {word} is a kind of…” can introduce an incorrect article or treat an uncountable noun as countable. The current headings use questions or invitations. The first preview also produced “How might you forest?” for the verb. The revised verb pattern works when a verb needs an object. A single result gets its own phrase, as in “Here’s one kind of chirp” above *tweet*.

Topic copy must work in both directions. From *forest*, “What might you hear in a forest?” introduces *rustle*, *chirp* and *crackle*. From *chirp*, the same group offers *forest*, *rustle* and *crackle*. Calling every option a sound would be misleading. The default invitation “Imagine the sounds of the woods…” fits that row. The more specific question belongs to the *forest* member.

## Branch data at scale

**Implemented.** The [word tree](../../vocabulary_machine/word_tree.py) builds a branch for the current meaning. Its `branch_id` stays independent of the wording, position and page. The [terminal view](../../vocabulary_machine/explore.py) uses `conversational_label` in the tree, plain menu, full choice list and Details. A compact alternative is available for long headings. Details shows the full heading, source and short descriptive label.

| Field | How it works |
|---|---|
| `branch_id` | A dictionary relationship uses the source, release, synset and relation, as in `oewn:2026:08455525-n:hypernym`. An authored group uses its JSON key, such as `en.topic.forest_sounds`. |
| `branch_type` and `relation_id` | The type is `dictionary_relation` or `topic_group`. A dictionary relation identifies the path through the data. `hyponym` uses the reverse of `hypernym`. `synonyms` uses the other spellings in a synset. |
| `label` | The short relationship or group name used for attribution in Details. |
| `prompt_id` and `prompt_args` | The key selects a reusable phrase. Arguments supply values such as the current word or a place. Dictionary keys can specialize by part of speech and choice count. An authored group has a default key and may override it for an individual starting meaning. |
| `conversational_label` and `short_label` | The resolved heading and its narrow screen alternative. The word list and examples retain their source text. |
| `links` | An indexed sequence of choices. Each link carries a spelling, an OEWN synset ID and an optional example. |

### Authoring a topic

Keep the group ID as the JSON key. Use a unique synset for each member and a spelling listed in that synset. The pack uses `synset_id` because OEWN uses a different identifier for a lexical sense. For example, `08455525-n` represents a shared meaning for *forest*, *wood* and *woods*. Opening any of those spellings on that meaning can show the group. Other meanings of *forest* have their own connections.

This is the member that changes the invitation in `en.topic.forest_sounds`. Its `prompt_id` applies when entering from this meaning. The group default applies to the other members.

```json
{
  "word": "forest",
  "synset_id": "08455525-n",
  "example": "Listen to the sounds of the forest.",
  "prompt_id": "topic.what_might_you_hear",
  "prompt_args": {"place": "in a forest"}
}
```

Use the same prompt key when rewording or translating the same invitation. Add a new key for a different question. Review the alternatives from each starting meaning. Keep examples specific to the selected meaning. Topic loading checks for missing words, invalid or duplicate synsets within a group, groups with fewer than two meanings and missing prompt keys or arguments.

### What scales and what still costs memory

The original loader built a list of every other member for each member. A group of 1,000 distinct meanings would have created 999,000 neighbor references. The new loader stores one shared tuple of 1,000 members and 1,000 index entries pointing into it. The viewer skips the current member by position. Adding a topic costs space proportional to its membership.

The dictionary supplies category links directly. The tree indexes their reverse direction once per visit. Opening a branch resolves the requested choices by index. The tree displays up to three per row and the full chooser pages through up to five at a time. Selecting a later page uses the absolute index. Counts and random selection use the same sequence.

The local dictionary, topic data and lookup indexes still load into memory when the tree opens. Prefix search still scans the spelling index. These storage comparisons describe the data structures. Large custom packs and peak memory have yet to be measured. Branch identity is scoped to the dictionary release. Saved paths across releases and translation packs remain future work.

### Preview review

**Reviewed in the terminal simulator.** The local `build/graph-panels/` captures show the first group, later automatic reveals, an immediate reveal-rest action, branch paging, and a full recall check with contextual status labels. Captures and screenshot renders are local and ignored by Git.

- At 104 by 34, groups appeared one by one on the timer. Pressing or clicking **Show remaining now** displayed the rest immediately.
- At 60 by 16, the view followed the newly revealed group so it stayed visible. The flow opened *chirp*, returned to Forest sounds, and reached search.
- The word panel and compact controls stay above the branches at 104 by 34 and 60 by 16. At the shortest heights, the branch panel uses side borders during comparison to keep the selected words accessible.
- Explore coverage counts distinct OEWN spellings. Spelling history determines word button colors. The total and recall summary appear as plain text beside the headword.
- The integrated preview preserves revealed groups on Back through **forest -> camping -> shelter -> architecture**. Details and meaning changes remain in the walkthrough.
- The recall preview hides the definition during entry, offers an inline **Show definition** action, then reveals it before self-rating. The **forest** button under *chirp* keeps the Seen color. Reopening **forest** shows **Partly** in the status line. The 60 by 16 preview keeps the Test control, search, random, Back and close controls visible.

**Open review.** Check whether the 0.8-second pace feels calm and gives the learner time to notice each group. Review unusual phrases, abstract nouns and long words across more entries. Check whether the latest self-rating colors and separate exposure totals feel clear without implying overall mastery. Native terminal clicks and dictionary relationship quality remain unverified.

## Possible later browser comparison

**AI suggestion.** After reviewing the terminal designs, consider a local browser view using Sigma.js and Graphology, launched from **0. Explore Graph**. Give the learner an optional zoomed-out overview of the full graph. Keep the dictionary, layout data and browser assets local so exploration works offline without AI.

For a future prototype, use the same dictionary index and the same tasks in both views.

1. Start without typing a word. Discover a new word and explain why it connects to the starting word.
2. Follow **forest → rainforest**, go back and switch to the verb. Observe whether the learner notices why the neighbors changed.
3. Browse the crowded *change* branch, a sparse meaning and an unranked phrase. Check that every entry and sense is accessible even if its label is hidden. Report reachable counts against the totals above.
4. Capture both views, including a small terminal. Record time to first usable word, time to open a neighbor, peak memory and any label overlap or loss of focus. Measure the full map separately using actual OEWN data.
5. Record which view makes it easiest to discover an unexpected word, explain the connection and return to a previous branch. Decide whether the full map adds enough value to keep, and whether opening a browser interrupts exploration.

Further topic authoring, recommendations, grading and changes to Learn today remain separate work.
