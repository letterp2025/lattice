# Explore Graph for English vocabulary

**Status** B · Tree is implemented in English → Vocabulary. The creator prefers this layout. Conversational branch wording is proposed. The browser map remains a proposal.

## Current implementation

Open **0. Explore Graph** from the built-in English Vocabulary screen. [Controls and examples](../../README.md#explore-graph) cover the interactive tree. The [menu renderer](../../vocabulary_machine/terminal.py) starts numbering at zero for this menu and keeps Learn today selected when available. The tree also opens when the current plan has no questions. Custom packs do not use this English graph.

The [word tree](../../vocabulary_machine/word_tree.py) indexes OEWN synset members, meanings and incoming category links when opened. It also reads member, part and substance relations. The [terminal view](../../vocabulary_machine/explore.py) displays a few choices per branch with access to all remaining choices. Search looks up spellings or prefixes independently of rank, question availability or topic membership. Back restores the previous word, sense, branch and selection for the duration of the visit. Browsing creates no learning record.

Eight [starter topic groups](../../vocabulary_machine/packs/en-topics.json) use stable IDs under `en.topic.`. Each member gives a spelling, a specific OEWN synset and a Lattice-authored example. Other members of the same group are available from that meaning. The tree labels these associations **Topic**. This is a small example collection for exploration. The separate [learning ways proposal](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md#selectable-learning-ways) still covers future topic selection in Learn today.

**Previewed.** From the repository root, run the commands below separately to open Tree directly or capture the integrated walkthrough with an isolated profile.

```powershell
.\.venv\Scripts\python.exe preview_graph.py
.\.venv\Scripts\python.exe preview_graph.py --capture build\tree
```

Reviewed the 104 × 34 rendered screen in `build/tree/104x34-forest.html`. Simulated menu input opened 0, showed the five remaining forest types, followed **forest → camping → shelter → architecture**, returned to shelter with architecture selected, and closed to Vocabulary. A separate 60 × 16 preview scrolled to Forest sounds, opened chirp, restored the selection and searched for rainforest. Native terminal mouse behavior remains unverified.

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

**Design direction from the creator.** Make branch headings feel like a person inviting the learner to notice or follow something. Familiar words such as “Category” and “Topic” describe database organization. They do not give the learner a reason to open a word. Write a short phrase that fits the current word and the choices shown below it.

**AI suggestion for dictionary relationships.** Use a small set of sentence patterns tied to what the source relation actually says.

| Relationship | Branch heading | With the forest meaning shown |
|---|---|---|
| Broader category | “A forest is a kind of...” | **vegetation** |
| Same meaning | “You might also call this...” | **wood** · **woods** |
| More specific kinds | “A forest can be...” | **grove** · **jungle** · **rainforest** |
| Member or component | “A forest can include...” | **underbrush** · **tree** |
| Parts | “A tree has...” | **trunk** · **crown** · **limb** |
| Substance | “A leaf can be made of...” | Source-linked material words |

Read each heading and a choice aloud as one thought. For example, “A forest can be a rainforest.” and “A tree has a trunk.” If a phrase stops sounding natural with a word in the row, revise the phrase or move that word to another branch. Keep the source relation available in branch details so the conversational wording can be checked against the data.

**AI suggestion for authored topic groups.** Topic branches can invite the learner into a scene or interest. Use “If you want to spend time in a forest, you could...” before **hiking**, **camping** and **exploring**. Use “What might you hear in a forest?” before **rustle**, **chirp** and **crackle**. Use “If you’re curious about life in the woods, follow...” before **wildlife**, **deer** and **owl**. These are Lattice-authored associations. They should sound like invitations, with a visible indication that this is a topic path rather than a dictionary-defined relation.

Try a few voice styles in a rendered screen before settling the copy. Candidate styles include a direct observation (“A forest can be...”), a gentle prompt (“What else might be in a forest?”), and an invitation (“If forests interest you, explore...”). Keep headings short enough to scan, understandable on first reading, and appropriate for different ages. Avoid assuming that a learner likes a topic or already knows a word.

### Copy rules to carry into implementation

- Describe the connection in everyday language and let the learner infer how a choice fits.
- Make the heading work with every word in its branch, including phrases and alternate spellings.
- Use the selected word’s meaning and part of speech when wording a prompt. A word with several meanings may need different branches under each meaning.
- Keep topic invitations separate from dictionary relations. Preserve the topic group ID and show its authored example when a learner wants context.
- Avoid teaching a false relation through a catchy phrase. If a dictionary link is too loose or confusing to state naturally, show its source meaning and allow the learner to skip it.
- Give larger branches an obvious continuation such as “Five more kinds of forest...” so the sentence still introduces the full group.
- Keep keyboard and mouse selection, the path trail, and back behavior the same while copy is explored.

## Branch data at scale

**Proposed model.** Yes, branches need stable IDs, choices, and conversational wording. Use different storage for dictionary relationships and Lattice-authored topic groups.

### Dictionary branches are derived

Do not store millions of repeated branch records or word arrays for relationships already in OEWN. Store each source relation once on the meaning it describes. Build a reverse lookup from target sense to the senses that point to it. When a learner opens a meaning, assemble its branches from those indexes and page through the choices as needed.

Use a deterministic branch ID formed from the dictionary source, release, current sense, and relationship. For example, `oewn:2026:08455525-n:hypernym` identifies the Category branch for the first noun sense of *forest*. The ID identifies the relationship even when its display text changes.

Each choice needs the word and target sense ID. The spelling alone is insufficient because one word can have multiple meanings. Keep the original OEWN sense and relation IDs so the choice can be explained and checked. The current `Branch` object already carries an ID and linked word/sense pairs, and the existing index already derives incoming category branches.

### Topic branches are authored groups

Keep an authored branch as a group keyed by a stable ID. Its members are records that point to a spelling and exact dictionary sense, with an optional short example that shows why the word is in the group. Do not expand a group into every possible pair of words on disk. For the selected member, fetch and page through the other members when the branch opens.

```json
{
  "branch_id": "en.topic.forest_sounds",
  "branch_type": "topic_group",
  "prompt_id": "topic.what_might_you_hear",
  "prompt_args": {
    "place": "forest"
  },
  "members": [
    {
      "word": "forest",
      "sense_id": "08455525-n",
      "example": "Listen to the sounds of the forest."
    },
    {
      "word": "chirp",
      "sense_id": "07394009-n",
      "example": "A bird's chirp came from the canopy."
    },
    {
      "word": "crackle",
      "sense_id": "07396278-n",
      "example": "Dry twigs broke with a crackle underfoot."
    }
  ]
}
```

The viewer builds a branch for the current member from this group ID and the remaining sense-aware members. It renders `prompt_id` using the current language's copy and `prompt_args`. For English, the template `topic.what_might_you_hear` could render “What might you hear in a forest?” The visible sentence is conversational copy. The stable ID remains the same if that sentence is revised or translated.

### Keep branch identity and wording separate

Use `branch_id` to identify the specific path or group. Use `branch_type` to identify its source and `prompt_id` to choose how it speaks to the learner.

| Field | Role | Example |
|---|---|---|
| `branch_id` | Stable identity of this branch instance | `oewn:2026:08455525-n:hypernym` or `en.topic.forest_sounds` |
| `branch_type` | Source and broad behavior | `dictionary_relation` or `topic_group` |
| `relation_id` | OEWN relation when the branch comes from dictionary data | `hypernym`, `hyponym`, `mero_member` |
| `prompt_id` | Stable key for localized conversational copy | `dictionary.kind_of.noun`, `topic.what_might_you_hear` |
| `prompt_args` | Values inserted into the selected copy template | `{"word":"forest"}` |
| `members` or indexed targets | Word and sense choices, with examples where useful | `{"word":"rainforest","sense_id":"08456118-n"}` |

For common dictionary links, the `prompt_id` comes from the relation type and part of speech. For example, noun hypernyms can use a “A {word} is a kind of...” template. A verb relationship can use a separate pattern so it reads naturally. For a topic group, the author chooses a suitable prompt key and its arguments.

This avoids copying the conversational sentence onto every word entry. It also lets the app change the voice consistently, add another language, and keep progress or saved paths tied to stable branch IDs. Group membership still grows with authored content. Index it by member sense so opening one word does not scan every group.

At runtime, page through large branches without loading or drawing all choices at once. A branch can report its full count and show a clear continuation such as “Five more kinds of forest.” Search and direct lookup remain available for every dictionary word, whether or not an authored topic branch includes it.

This schema is proposed. Before adopting it, check how revised topic groups affect a learner's saved path, how stable IDs behave across dictionary releases, and how copy keys are stored for non-English groups.

The next design review should compare the existing labels with the candidate phrases above in the actual Tree. Review whether each heading and each example choice reads naturally, whether topic rows feel inviting, and whether dictionary and authored connections remain clear. The copy is proposed until the creator reviews it.

### Copy review work

1. Map each dictionary relation used by the tree to its meaning and a conversational pattern. Name the patterns independently from their displayed English wording so the same relation can have language-specific phrasing later.
2. Try the patterns on concrete and abstract nouns, phrases, verbs, alternate spellings and words with several meanings. Check that all choices under one heading complete the thought naturally.
3. Write topic invitations that describe the scene or interest and preserve the authored example that explains each connection. Keep the invitation short enough to scan beside its choices.
4. Render the same word and sense with both the current labels and proposed phrases. Review at 60 × 16 and 104 × 34. Check branch identity, overflow, continuation controls, selection, search results and path return.
5. Keep candidate copy marked proposed until the creator selects a style. Record any wording that needs a specific relation or cannot use one shared pattern.

### Acceptance criteria for branch wording

- [ ] A learner can understand what to expect by reading each branch phrase and a word beneath it.
- [ ] Dictionary branch copy states the relationship accurately for every displayed choice and current sense.
- [ ] Topic copy invites exploration while showing that the connection comes from a Lattice-authored group.
- [ ] Larger branches tell the learner how many more choices are available.
- [ ] Phrases remain readable at 60 × 16 and do not obscure the current word, definition, selection or return path.
- [ ] The chosen wording style is recorded as accepted before it replaces the current branch labels.

**Original prototype.** For the first noun meaning of *forest*, the dictionary describes the plants growing together. The earlier labels **Broader** and **More specific** became **Category** and **Types of forest**. The eight results come from a single relationship.

**AI suggestion for review.** Give each branch a question the learner can answer by reading the words underneath. Show a visible way to reach the remaining entries in a branch. Keep the familiar tree structure.

```text
forest  ·  trees and plants growing together
│
├── What is it a kind of?
│   vegetation
├── Other words for this meaning
│   wood   woods
├── Kinds of forest
│   grove   jungle   rainforest   [5 more]
╰── What makes up a forest?
    tree   underbrush
```

**Inspected locally.** The last branch comes from the two `mero_member` links on `08455525-n`. Follow **forest → tree → trunk** using a member link to tree (`13124818-n`), then a part link to trunk (`13186713-n`). The labels are **Includes** and **Parts of tree**.

**AI suggestion for associations.** Let the learner pick a theme first, then offer **Surprise me** inside that theme. For example, a future **Forest sounds** group might contain *rustle*, *chirp* and *crackle*. These are suggested associations for [topic groups](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md#selectable-learning-ways). Keep a short explanation of the connection visible, such as *leaves rustle in the wind*. A learner could follow a sound into a new theme while keeping the path back to forest. The grouping and selection rules remain open.

## Possible later browser comparison

**AI suggestion.** After reviewing the terminal designs, consider a local browser view using Sigma.js and Graphology, launched from **0. Explore Graph**. Give the learner an optional zoomed-out overview of the full graph. Keep the dictionary, layout data and browser assets local so exploration works offline without AI.

For a future prototype, use the same dictionary index and the same tasks in both views.

1. Start without typing a word. Discover a new word and explain why it connects to the starting word.
2. Follow **forest → rainforest**, go back and switch to the verb. Observe whether the learner notices why the neighbors changed.
3. Browse the crowded *change* branch, a sparse meaning and an unranked phrase. Check that every entry and sense is accessible even if its label is hidden. Report reachable counts against the totals above.
4. Capture both views, including a small terminal. Record time to first usable word, time to open a neighbor, peak memory and any label overlap or loss of focus. Measure the full map separately using actual OEWN data.
5. Record which view makes it easiest to discover an unexpected word, explain the connection and return to a previous branch. Decide whether the full map adds enough value to keep, and whether opening a browser interrupts exploration.

Further topic authoring, recommendations, grading and changes to Learn today remain separate work.
