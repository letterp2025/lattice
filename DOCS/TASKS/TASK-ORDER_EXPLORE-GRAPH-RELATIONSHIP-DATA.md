# Task Order: Explore Graph Relationship Data

**Status, 2026-12-29** — All 107,535 local OEWN 2026 records passed the [pack check](#local-pack-check-results). Connectivity was measured for all three methods. Learner review remains open.

See [Embeddings for Exploratory Learning](../FEATURE_EMBEDDING-EXPLORATION.md) for a plain-language explanation of the method, its current limits and the creator's direction for cross-sector exploration.

The proposed no-dead-end page behavior and its source/fallback requirements are in [Continuous Explore Graph navigation](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md).

> It would be challenging to map the entire words relationships.

## What the current graph contains

The [main canvas and preview](TASK-ORDER_EXPLORE-GRAPH-JSON-SOURCE.md) show the selected relationship JSON list as emitted. The separate legacy tree comparison displays connections from two sources:

1. **Dictionary relationships** read from OEWN, such as same-meaning members, broader or narrower categories, and part or member relationships. These are relationships present in the dictionary release and supported by the tree implementation.
2. **Legacy topic groups** stored as named groups with associated properties and word meanings. The current English pack has eight starter groups, manually grouped by Lattice with AI-authored member lists. A member points to an OEWN meaning and can include an example or a prompt override.

The **Words explored** percentage records learner exposure. Measure relationship data separately against the OEWN sense inventory.

## Direction

- Do not make a complete relationship map a prerequisite for using Explore Graph.
- Provide a dictionary-wide way to browse unopened spellings, independent of graph links. Prefix search can jump to a known spelling; a browsable unopened inventory should help the learner find words they do not already know.
- Keep dictionary relationships and legacy AI-authored topic-group associations identifiable by source.
- Keep a topic group as a named record with its associated properties and members. Its ID should remain stable if its display wording changes.
- Point group membership at a specific dictionary meaning when the source distinguishes meanings.
- Keep every dictionary word findable through dictionary lookup and search, whether or not it has an authored topic-group association.
- Add and review relationship data incrementally. Do not imply that an absent association means two words have no meaningful relationship.
- Keep learner exploration progress separate from relationship-data coverage.

## Work to plan

- Add a paged **Unopened words** route in Explore Graph, backed by the dictionary inventory and the profile's existing New/Seen records. Let the learner navigate the list and open any item without first finding a relationship path. Keep the current explored/total count visible and do not dump the whole inventory at once.
- Inventory the OEWN relationship types currently loaded by the tree, including which direction each relationship is followed and how choices are selected for display.
- Define what relationship-data coverage means before reporting a percentage. Possible units include dictionary meanings with at least one supported dictionary edge, meanings with at least one authored topic-group membership, and total authored memberships. These counts must remain separate and must state their denominators.
- Decide how to identify dictionary releases, languages, relationship types and topic-group records so data can grow without confusing IDs or provenance.
- Define validation and review for authored group members: valid word and meaning, duplicate membership handling, useful examples, and prompt properties.
- Connect this data model to the existing plans for stable authoring-method IDs, author attribution and community contributions in [AI-GUIDED-VOCABULARY-LEARNING](TASK-ORDER_AI-GUIDED-VOCABULARY-LEARNING.md).
- Add a compact coverage report that gives totals and percentages without printing the full word inventory. It should distinguish unmapped meanings from words that are simply unexplored by a learner.
- Review the report and graph behavior on the existing English pack before deciding how to extend the model to other languages.

## Accepted approach: use embeddings to propose meaning neighbors

**Official relationship builder.** Use multilingual E5 to rank OEWN meanings by cosine similarity. The builder currently compares the definition, definition plus first available example, and first member spelling plus definition. It writes one JSON relationship record per OEWN sense. Keep the OEWN's named relations and legacy AI-authored topic groups as separately identified connections.

Use a meaning or synset as the node, rather than one vector for a spelling. A single spelling can have unrelated meanings, and a spelling-level vector can blend them. A 2018 WordNet study describes using sense embeddings with dictionary glosses and context, which supports evaluating sense-level representations rather than treating each word spelling as one concept.[^sense-embeddings]

The proposed application would read a precomputed neighbor pack offline. Rebuilding that pack would use a recorded model, model version, dictionary release and generation method. The [first canvas preview](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md#try-the-canvas) uses fixed positions and skips this step.

The creator requested a full local build before broader learner review. Preserve the emitted lists during review.

The model produces one vector per meaning. Comparing those vectors produces a ranked list of meaning IDs and similarity scores. Keep prompt text separate and use a localized static phrase such as **Related meanings** or **What else is close to this idea?** Place similar nodes nearer on the canvas and let the learner move to other pages. Do not split the list into score tiers until sample review shows that the cutoffs are understandable. Custom **If you like…** wording could be authored or generated as a separate feature, but it is not needed for this approach and must not imply a more specific relationship than the data supports.

### Candidates to compare

- **Multilingual E5 small** is a candidate text encoder for definitions. Its model card lists 384-dimensional embeddings, a permissive MIT license and broad multilingual training, while warning that low-resource language performance may degrade. The card also specifies input prefixes for similarity/retrieval tasks.[^e5-card][^e5-usage]
- **fastText crawl vectors** are a simpler word-vector baseline: 300-dimensional vectors for 157 languages, with character n-grams. They represent a spelling rather than a dictionary meaning, so they may mix senses. The published downloads use CC BY-SA 3.0 and need a licence and attribution review before redistribution.[^fasttext]
- For neighbor retrieval, first benchmark an exact cosine-similarity scan on the actual dictionary. If it is too slow, compare an index such as FAISS or SQLite's vector extension. FAISS is designed for dense-vector similarity search; `sqlite-vec` runs on Windows but describes itself as pre-v1, so it has an API-stability risk.[^faiss][^sqlite-vec]

## First offline sample

**Tested 2026-12-29.** The [canvas comparison](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md#try-the-similarity-preview) used 1,345 OEWN meanings drawn from 13 probes, themed words, selected relations and 1,000 seeded random entries. The sample favors woodland and banking vocabulary. The E5 CPU build took 23.1 seconds including file verification and produced a 22,226,572-byte local file at `build/canvas/sample.json`. It encoded 3,224 distinct texts with the same query prefix, masked mean pooling, normalization and exact cosine ranking. The sample stores the top 240 IDs and scores for each input variant.

For each meaning with an outgoing hypernym, hyponym, similar, mero_member or also link inside the sample, count whether any linked target appears in the first eight raw results before display filtering.

| Input | Meanings with a hit out of 289 | Observations |
|---|---:|---|
| Definition | 138 | Forest found tree and underbrush. River bank found river and shore, but rejuvenate ranked first. |
| Definition plus first available plain-text example | 139 | Bank building found savings bank. River bank also found savings bank. |
| Up to three member spellings, definition and up to two parent names | 229 | Invalid comparison. The embedding input includes OEWN member spellings and hypernym names. It supplies some evaluated links directly and can let homographs such as bank influence each other's vectors. |

The Context input includes member spellings and parent names, so it leaks some evaluated links into the vector text. Its hit count cannot be compared with Definition and Example as model quality. The later [larger withheld-link study](#larger-withheld-link-study) supersedes this preliminary comparison with inputs that do not inject evaluated relation names. Dictionary overlap alone does not establish learner usefulness or unbiased model accuracy.

**Other reviewed results** Reverie repeatedly found dream senses. Lattice found framework and wire alongside formative. Rustle found whisper and noise alongside pedunculate. Whisper found talk and gulp. Eager found desire and impatient. Reluctant found unairworthy. Ephemeral found both impermanent and agelong. Quickly found accelerate and speed. Relatedness can include opposites. These examples show why a high cosine rank needs review.

**Layout review** In the 60×16 capture, the ranked forest page included vegetation, tree, grove and underbrush. Shuffling the same pool placed bank, emit and river on that page. The compact and 104×34 walkthroughs are under `build/neighbors/`. The visual comparison is available for learner review.

**OEWN identity check** Verified every one of the 81 hand-placed preview nodes against its specified OEWN synset. Also checked all 1,345 sample meanings and all 322,800 stored neighbor references. Each resolves to an OEWN 2026 synset with at least one member spelling and a definition. The canvas displays the selected synset's own definition and reports its meaning number for that spelling. Bank has 18 senses across parts of speech in this pack. The river and building probes point to separate senses, 09236472-n and 02790795-n, with different OEWN definitions. The builder verifies the archived OEWN SHA-256 and the neighbor preview rejects a sample built from a different dictionary archive.

**Multiple meanings** Keep meanings as separate OEWN sense IDs in ranking and exploration. The [inline all-meanings picker](TASK-ORDER_EXPLORE-GRAPH-CANVAS.md#multiple-definitions-for-one-spelling) is implemented and reviewed. It makes homographs inspectable; it does not make an embedding neighbor a verified relationship.

This confirms source and sense identity for this sample. It does not confirm that E5's proposed neighbors are semantically useful.

## Larger withheld-link study

**Tested 2026-12-29.** [`relationship_builder.py`](../../relationship_builder.py) compared multilingual E5 small on 10,008 OEWN meaning candidates and 906 query meanings. The pool includes a seeded random sample, the selected queries, their OEWN relation targets and focused ambiguous-word cases. The 906 queries include 300 nouns, 300 verbs, 300 adjectives and 6 adverbs that had eligible evaluated links. Model input text omits the evaluated relationship names. The score is whether a linked OEWN meaning appears in the top eight candidates; it measures recovery of those dictionary links, not whether a learner would find each neighbor useful.

| Input or baseline | OEWN link in top 8 | Rank 1 | No-shared-spelling check |
|---|---:|---:|---:|
| Definition gloss | 293 / 906 | 120 | 281 / 895 |
| Gloss plus first available example | 299 / 906 | 111 | 286 / 895 |
| First member spelling plus gloss | 469 / 906 | 215 | 454 / 895 |
| Token overlap on gloss | 124 / 906 | 73 | 112 / 895 |

The no-shared-spelling column filters retrieval candidates that share a spelling with the query; its denominator is queries with at least one eligible OEWN target that also has no shared spelling. The first member spelling improves link recovery on this sample, but the result still needs semantic review. River-bank queries can rank financial-bank senses because the same spelling appears in both. Sense-number labels and the all-meanings picker expose that ambiguity in the UI, but do not correct the embedding's meaning choice.

**Reviewed failure cases.** The headword-plus-gloss results for *reluctant* included *undesirable*, *undesired* and a separate *reluctant* sense near the top. Results for the *unairworthy* probe included unrelated-looking entries such as *stay-at-home*, *silent* and *undesired*. The earlier small sample also returned *unairworthy* near *reluctant*. These cases show that cosine rank is not enough to label a branch as a synonym, category or useful teaching path.

**Measured runtime.** The initial local encode and evaluation took about 90.5 seconds. A subsequent run reusing cached vectors took 8.8 seconds. These timings describe the earlier batch study. The `.npy` vector cache and `evaluation.json` remain local under ignored `build/canvas/`; individual relationship records are saved in the repository's English/Vocabulary data folder.

## Per-sense relationship records

The official builder writes one file per OEWN sense at `DATA/languages/en/vocabulary/relationships/oewn-2026/<sense-id>.json`. A spelling with multiple OEWN meanings gets one file for each sense ID. The file includes:

- stable learning scope IDs: `subject_id: english`, `submodule_id: vocabulary`, and `language_id: en`;
- OEWN source edition, archive hash, source URL, attribution, licence, and exact sense ID;
- builder method ID, model ID and revision;
- candidate-set ID and count, so a partial candidate pool is not mistaken for complete relationship coverage;
- ordered candidate sense IDs under the three embedding input variants.

`navigation_dashboard.py` and the main canvas resolve the saved neighbor IDs through OEWN. A missing record is shown explicitly. Switching to OEWN is a user action. The preview runs without the embedding model.

The builder defaults to the repository data folder. A custom `--relationship-dir PATH` can be used instead; the selected profile stores that folder at `data_paths.relationships.english.vocabulary`. `--profile PATH` selects which profile owns the override. The record itself retains its `English/Vocabulary` scope even when the folder is stored elsewhere.

## Full neighbor pack for continuous exploration

The continuous-navigation order uses relationship records as page content sources while keeping page movement separate from opening a word. Records connect by OEWN sense ID. Page layout and map route remain a separate layer. Generating a file for every source sense is not enough if each file still ranks against only a partial candidate universe.

The ordinary `--word` and `--sense-id` paths still use `select(records)` and its fixed 10,008-sense candidate pool. `--all` is the full-pack path: it uses every OEWN 2026 sense as both a source and candidate, reuses a cached vector matrix, and resumes by skipping records already written with the matching complete candidate-set ID.

### Local full-pack generation, 2026-12-29

The creator requested a full build before the broader learner-facing review was complete. The run finished successfully with 107,535 source records. Every record declares the complete 107,535-sense candidate universe and stores 32 ranked sense IDs for each of `definition`, `example` and `headword`. The pinned model and OEWN archive checks passed during generation. The three previously tracked sample records were replaced by full-candidate records; 107,532 additional files remain in the local output directory and are ignored by Git. The vector cache is under ignored `build/canvas/`.

Generation reported 357,511,702 JSON bytes in 1,880.9 seconds. The independent readback below measures the stored files.

### Check the local pack

Run [`check_relationships.py`](../../check_relationships.py) in the ordinary app environment from the repository root. The checker reads the archived dictionary and the existing JSON files. It requires no model or vector cache. Use `--relationship-dir PATH` for a custom directory. The default is the repository pack regardless of active profile.

```powershell
.\.venv\Scripts\python.exe check_relationships.py --interval 5 --workers 16
```

The scan prints progress, valid, missing and invalid counts, throughput, elapsed time and estimated scan time remaining. It announces each connectivity stage. The first background run redirects output to `build/canvas/relationship-check.log` and errors to `build/canvas/relationship-check.err`. Follow it with `Get-Content build/canvas/relationship-check.log -Tail 5 -Wait`.

- The default final report is `build/canvas/relationship-check.json`. Exit code 0 means every expected record passed and no unexpected JSON files were found. A clean checkout with three records will report missing files and exit 1.
- Check the archive hash, exact filenames, source metadata, learning scope, builder revision, full candidate-set ID and size, and 32 unique, resolved, non-self IDs per method. The builder and checker share the [record format](../../vocabulary_machine/relationship_pack.py). The checker recomputes the expected candidate-set identity from the archive. It does not recompute similarity scores or verify ranking quality.
- For each input, include the entire sense inventory as nodes. Use outgoing edges only from valid files. Report isolated senses, missing incoming or outgoing links, and the number and largest size of weak components (ignore direction) and strong components (mutual reachability). Count distinct senses reachable along stored links from forest n1/3, including itself. Use `--start SENSE_ID` to choose another origin. The count considers all 32 links at each step. A four-arrow route may reach fewer.

### Local pack check results

**Structural validation passed.** The checker read all 107,535 expected files. All 107,535 declare candidate set `oewn-2026-ff929b69627ea097`; there were no missing, invalid, unexpected or unresolved files or IDs. Every input has 3,441,120 directed edges, 32 per source sense. The report is local at `build/canvas/relationship-check.json` and is ignored by Git.

| Input method | No incoming links | Weak components | Strong components | Largest strong component | Reachable from forest n1/3 |
|---|---:|---:|---:|---:|---:|
| Definition | 216 | 1 | 237 | 107,166 | 107,286 / 107,535 |
| Example | 423 | 1 | 477 | 106,916 | 107,035 / 107,535 |
| Headword | 220 | 1 | 237 | 107,290 | 107,290 / 107,535 |

Each method has one weakly connected component and no isolated senses. **Allowing traversal in both directions along every saved link makes all 107,535 senses reachable from any starting sense** in each method independently. Following outgoing Word links alone from forest leaves 245 senses unreachable. These counts measure OEWN meanings, not distinct spellings. Canvas reachability still depends on which links the page layout makes available. Learner review remains open.

### Pack build and report requirements

- Keep one file per OEWN source sense, named by its stable sense ID and scoped to English/Vocabulary. Record the OEWN archive hash, model/revision, build method and full candidate-set identity.
- Benchmark exact full-set ranking. Use an approximate nearest-neighbor index only if measured build time or memory shows exact search is unsuitable. Keep the learner runtime offline and independent of the model.
- Preserve each candidate's sense ID and rank. If route selection uses similarity thresholds or score bands, store the similarity score and review its behavior; do not treat raw cosine values as universal semantic categories.
- Make the build restartable and verify that each output record is tied to the exact dictionary and model versions used.
- Report target coverage against the total OEWN sense count, candidate-set completeness, missing or invalid records, unresolved neighbor IDs, and graph connectivity measures such as isolated senses and connected components.
- Keep these separate: relationship-file coverage, candidate-universe coverage, graph connectivity, semantic quality and the learner's profile-based words-explored percentage.
- Review samples across common and rare meanings, parts of speech, concrete and abstract concepts, ambiguous spellings and potential cross-sector steps. Complete coverage does not mean every candidate is useful.
- Keep a reachable inventory fallback for senses with no acceptable model or dictionary continuation. Do not fabricate an edge to make connectivity statistics look complete.

The [continuous navigation order](TASK-ORDER_EXPLORE-GRAPH-CONTINUOUS-NAVIGATION.md#navigation-contract) owns gateway and page-state rules. Keep all navigation state outside the relationship records.

### Quality gate

Similarity is not a guaranteed semantic relation. Neighbors may be associated by context, share a topic, or even be opposites that appear in similar contexts. The creator has directed the app to show the generated candidates as emitted, without subjective filtering. Review records should describe these limitations and inform the full-pack and route work; they must not silently change the current JSON lists.

For the full pack and route work:

- sample meanings across common and rare vocabulary, parts of speech, concrete and abstract concepts, and ambiguous spellings;
- review the nearest results for each selected meaning and record useful, weak and misleading associations;
- compare models and input text, including whether definition alone or definition plus example is clearer;
- choose a result count and any filters only after reviewing the output;
- show the source as model-suggested similarity and keep a learner report path for poor suggestions.

This approach could make broad exploration available before every connection is individually authored. It does not replace authored topic groups where a deliberate subject-based collection is useful. The number of generated neighbors must not be reported as verified relationship coverage.

[^sense-embeddings]: Oele and van Noord, [Simple Embedding-Based Word Sense Disambiguation](https://aclanthology.org/2018.gwc-1.30/), Global Wordnet Conference, 2018.
[^e5-card]: Hugging Face, [multilingual-e5-small model card](https://huggingface.co/intfloat/multilingual-e5-small).
[^e5-usage]: Sentence Transformers, [Computing Embeddings](https://www.sbert.net/examples/sentence_transformer/applications/computing-embeddings/README.html).
[^fasttext]: fastText, [Word vectors for 157 languages](https://fasttext.cc/docs/en/crawl-vectors.html).
[^faiss]: Meta, [FAISS documentation](https://faiss.ai/).
[^sqlite-vec]: [sqlite-vec project](https://github.com/asg017/sqlite-vec).

## Not decided by this task order

- A target percentage for authored topic-group coverage.
- Whether any one relationship type should be present for every dictionary meaning.
- A process or tool for proposing relationships, including any use of AI during authoring.
- How to use the official ranked neighbors for useful graph exploration, including closer and weaker moves, while avoiding misleading associations.
- Which embedding model and exact or approximate vector search method to use, if any.
- How relationship data should be translated or maintained across dictionary releases.
- The order in which learners should encounter topic groups or other learning ways.

## Acceptance criteria for the next implementation order

- Every dictionary spelling can be reached from the unopened-word inventory even when it has no dictionary edge or topic-group membership.
- The unopened-word inventory is paged or searchable and uses the existing profile exposure records; it does not print all words in one screen.
- The coverage unit and denominator are explicit for each reported relationship-data measure.
- Dictionary-derived and authored topic-group data remain distinguishable in the data and in Explore Graph details.
- Words remain searchable and openable when no authored topic association exists.
- The report is compact and does not claim complete semantic coverage from partial relationship data.
- Changes include validation for the data that is added and a visual review of the affected Explore Graph branches.

## Current source files

- [Explore Graph task order](TASK-ORDER_EXPLORE-GRAPH.md) describes the current tree behavior and branch records.
- [`word_tree.py`](../../vocabulary_machine/word_tree.py) builds branches from OEWN relations and topic-group data.
- [`en-topics.json`](../../vocabulary_machine/packs/en-topics.json) contains the current English topic-group records.
- [`en-branch-prompts.json`](../../vocabulary_machine/packs/en-branch-prompts.json) contains branch prompt properties and wording.
- [`explore.py`](../../vocabulary_machine/explore.py) renders and navigates the branches.
