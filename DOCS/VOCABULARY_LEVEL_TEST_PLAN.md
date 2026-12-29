# Vocabulary Level Test Plan

**Status**  Vocabulary prototype implemented. User-level grading is halted. Assessment grading proposals in this document are historical design notes and are not authorized for implementation.

**Version**  0.4

**Scope**  The [guided CLI](../README.md) offers Choose and Explain under Learn today, with an English pilot pack and optional scheduled reviews. The sample size, book frequency bands, controls and review schedule are proposed defaults. Learner evaluation is pending.

## Recommendation

For the first version, measure one thing clearly: **what a person knows about sampled words in a selected target language**. Keep the result tied to the response mode used. The application should work with other languages when suitable language data and processing are available. Do not present a result as a complete vocabulary size, an overall language level, or a CEFR level.

This is the simplest useful foundation for the idea in the Vocabulary Machine discussion: words, their meanings, and a way for someone to see where they are. Other kinds of word knowledge can become later paths.

## What “vocabulary level” can mean

Vocabulary knowledge has several dimensions. These dimensions overlap, but one short test cannot measure all of them at once.

| Dimension | What it asks | First version |
|---|---|---|
| Receptive meaning recognition | When shown a word, can the person recognize its meaning? | Choose mode uses automatic scoring. |
| Meaning explanation | Can the person explain a shown word's meaning in their own words? | Explain mode saves the response and a self-rating. |
| Receptive depth | Does the person understand more than one sense, word parts, collocations, register, or meaning in context? | Defer. |
| Productive vocabulary | Can the person recall a word and use it in speech or writing? | Defer to a separate mode. |
| Overall language proficiency | Can the person communicate across reading, writing, listening, speaking, grammar, and vocabulary? | Out of scope for this tool. |

Assessment literature separates breadth from depth, and receptive knowledge from productive knowledge. It also calls for validity, reliability, and practicality: the test should measure what it says it measures, give reasonably consistent results, and be usable in practice. [Albalawi, “Key Issues and Considerations in Measuring Vocabulary Growth” (2024)](https://files.eric.ed.gov/fulltext/EJ1444050.pdf)

The updated Vocabulary Levels Test is a useful reference for frequency-based receptive assessment. Its authors state that it measures recognition of form-meaning connections at selected frequency levels; it does not measure productive vocabulary, use in writing, collocation, word parts, polysemy, or total vocabulary size. They also call for validity evidence for new tests. [Webb, Sasao and Ballance, “The Updated Vocabulary Levels Test” (2017)](https://www.wgtn.ac.nz/__data/assets/pdf_file/0004/1710697/Webb-Sasao-Ballance-2017.pdf)

The CEFR vocabulary descriptors also describe range and control in use, including choosing appropriate expressions and handling collocations. A word recognition score by itself is not a CEFR assessment. [Council of Europe, CEFR Companion Volume (2020), vocabulary range and control](https://rm.coe.int/cefr-companion-volume-with-new-descriptors-2020/16809ea0d4)

## Proposed first test

### Response formats

The creator wants respondents to be able to explain a word in their own words as well as, or instead of, selecting a prewritten option. Whether explanation is the primary assessment mode or one of two modes is still open.

**AI suggestion:** keep two distinct response modes:

1. **Explain:** Show a target-language headword and, when needed, a short context. Let the respondent explain the meaning in their own words before revealing the reference meaning. Then let the respondent self-rate the explanation as **got it**, **partly**, **missed**, or **not sure**. Save the explanation and rating. Do not automatically grade paraphrases unless a separate, reviewed grading method is adopted.
2. **Choose:** Show meaning options and a **“Not sure”** response. Score the selected option automatically.

Store the response language because explaining a meaning in the target language and explaining it in another language are different tasks. The prototype allows a response language tag.

For a scored test, show reference explanations after the session so one answer does not teach the respondent answers to later questions. Daily practice shows feedback after each word. Create original questions, prompts, and distractors. Existing vocabulary tests can inform the construct and format, but do not copy their items, answer keys, or proprietary item banks unless reuse rights are clear.

### Word selection and classification

**Accepted direction**  Lattice must support offline vocabulary question generation and scoring without AI. [Task order 04](TASKS/TASK-ORDER_OFFLINE_QUESTION_GENERATION.md) covers the offline generator and evaluation process. The [first evaluation](OFFLINE/EVALUATION.md) found potential ambiguity and weak alternatives. The Predefined source draws from authored items.

**Proposed and tested mechanically.** The [contrast experiment](OFFLINE/CONTRASTS/EVALUATION.md) groups three words by a specific difference and uses each meaning as the key once. Equal exposure balances choice length across the group. Independent checks of ambiguity and learner appeal are still pending.

**Available for practice, 2026-12-28.** The [matched question method](OFFLINE/MATCHED/EVALUATION.md) holds the sentence and hint constant across three targets. **Learn today** with **Generated** selected uses these questions in the main app, saves each run and reports item-level accuracy. This feature does not calculate an overall vocabulary level. Independent question review and learner evidence are still needed before these items enter the scored assessment pack.

Use a documented frequency list for the selected target language to create common-to-less-common groups. Group lemmas by their list rank and keep words missing from the list marked **unranked**. Frequency is a practical way to sample a language; it is not a complete definition of difficulty or a guarantee that every learner knows words in that order.

**AI suggestion for initial rank groups:** 1–1,000; 1,001–2,000; 2,001–3,000; 3,001–5,000; and 5,001+. Keep unranked words separate. These cutoffs are a proposed organizing scheme, not an established proficiency scale. The [English pilot ranks](FREQUENCY_DATA.md) and group sizes remain subject to evaluation.

For Choose mode, show performance by frequency group and the number of items answered in each group once a suitable source and item bank exist. Avoid converting a small set of questions into a precise claim such as “you know 4,327 words.” A short sample is too dependent on which words were selected, the person's background, and guessing. The updated Vocabulary Levels Test paper discusses limits in what frequency-group tests can claim and why validation matters.

Treat a **headword or lemma** as the item being tested. Do not infer that knowing one form proves knowledge of every related form or every meaning. Test data should record target language, part of speech, and sense so homographs are not collapsed into one answer. Frequency groups from different languages are not directly comparable just because they use the same rank cutoffs.

### Results and follow-up rounds

The [result screen and series selection](../README.md#review-or-continue) report one round at a time. The selection rule uses observed responses to choose fresh items. It does not estimate ability. Opening a hint tells us only that the hint was displayed. A correct answer with a hint retains full credit in the round summary.

### Halted grading proposal

**Halted by the creator.** Do not implement a vocabulary-level grade from this proposal. The following notes remain as historical discussion only. Existing item-level right/wrong feedback and round summaries do not assign the learner an overall vocabulary level.

1. **Recognition.** For each band, report correct answers over all first attempts without a hint. Keep “Not sure” in that denominator. Show hint-opened results separately. A question with a hint can be replaced with a different unseen question for grading. Give the learner a practice setting in a future version so they can explore the controls outside a graded attempt.
2. **Explanation.** Show the learner's ratings separately. For a later reviewed score, award 2 for the target sense in the learner's own words, 1 for a related meaning lacking an essential distinction and 0 for a conflicting meaning. For “eager”, wanting to begin captures the sense. Being ready alone leaves out desire. Keep uncertainty visible. Check agreement among reviewers before using this scale.
3. **Use in context.** In a future task, ask for an original sentence. Review whether it expresses the intended sense and whether the word fits the surrounding words. Record each judgment separately. A correct choice alone supplies no evidence for this task.

For a pilot recognition grade, collect two sets of ten different, reviewed, unhinted items per band on separate occasions. Use a representative sample within each band. Keep targeted follow-ups and practice outside this benchmark. Do not count repeated items as fresh evidence. Keep languages, data versions, human respondents and AI respondents separate.

| Evidence in a band | Proposed description |
|---|---|
| Fewer than two complete sets | More evidence needed. Show the observed counts. |
| At least 8 correct in each set | Consistent recognition on these samples |
| At least 8 correct in one set only | Mixed recognition. Check again with fresh items. |
| Below 8 in both sets | Prioritize practice in this band |

These are proposed learning prompts. The cutoffs need learner data and evaluation for guessing, item ambiguity, retention and agreement across forms. The pilot has eight questions per band, so it cannot yet produce these grades. A perfect two-item sample tells us only that both choices were correct. If a second answer is defensible in context, revise or retire that item before grading. Expand the open-ended fifth band before interpreting performance on less frequent words.

The distinction between recognition and productive use follows [Webb, Sasao and Ballance, The updated Vocabulary Levels Test](https://www.victoria.ac.nz/__data/assets/pdf_file/0004/1710697/Webb-Sasao-Ballance-2017.pdf). The proposed counts and cutoffs above are specific to this project.

Keep the first result descriptive rather than age-normed. The test can be available to the full intended audience without claiming that a score means the same thing for every age, education history, or language-learning background.

## How the dictionary fits

A dictionary can provide definitions, senses, parts of speech, and examples. It does not tell us which words to sample or whether a person knows them. Keep these data sources distinct:

- **Dictionary data:** definitions, senses, examples, and word forms.
- **Frequency data:** evidence for placing a target-language lemma in a common-to-less-common group.
- **Assessment items:** the selected sense, prompt, context, answer options, explanation, and scoring key.

Store source and licence information for every imported dataset and question item. Wiktionary entry text is dual-licensed under CC BY-SA 4.0 and the GNU Free Documentation License; its reuse has attribution and share-alike conditions, and entries can include outside material with different terms. Review those obligations before choosing it for bundled data. [Wiktionary copyright policy](https://en.wiktionary.org/wiki/Wiktionary:Copyrights)

**English dictionary decision:** Use Open English Wordnet (OEWN), starting with its 2026 core edition, as the first English dictionary dataset. The creator accepted this choice on 2026-12-27. This does not limit the application to English. See the [dataset notes](../DATA/dictionaries/oewn/2026/DATASET.md) for the format and attribution. Each language's frequency list remains separate from its dictionary source.

### Dictionary research — AI research note

**Status**  OEWN selection accepted. Lookup implemented. Coverage evaluation pending.

The 136,018 figure is not the totality of English. It is the OEWN 2026 core release's count under that project's “Words” measure. OEWN's core edition contains common nouns, verbs, adjectives, and adverbs; the larger “plus” edition adds curated proper names. English also includes other parts of speech, phrases, regional and technical vocabulary, historical terms, inflected forms, and new usage. No one database count settles the total because sources and counting rules differ.

#### Oxford publisher research (checked 2026-12-27)

Oxford’s figures are useful reference points, but they describe Oxford products with different coverage and counting units:

| Source | Published figure | What is counted |
|---|---|---|
| [Oxford English Dictionary (OED), Oxford University Press](https://corp.oup.com/oxford-word-of-the-year-2026-press-kit/) | Nearly 850,000 “words or senses.” OUP separately describes the OED as containing 500,000+ entries. | The OED is historical and covers more than 1,000 years. Its measures include words, senses, and entries, so these figures are not a count of distinct current headwords. OUP says it adds or updates around 15,000 definitions each year. |
| [Oxford Languages English dictionary](https://languages.oup.com/google-dictionary-en/) | 350,000+ words and phrases. | A current English dictionary covering varieties from across the English-speaking world. |
| [Oxford Languages word lists](https://languages.oup.com/products/word-lists/) | 480,000+ words. | Main, variant, and inflected forms currently in use from British and American English datasets. |

**Finding:** These Oxford figures are not directly comparable with OEWN's “Words” count: their products count different things and have different coverage. They show why a dictionary's size should be described with its source and counting rule, rather than presented as the total number of English words.

**AI suggestion:** Keep the app's inventory count precise in its wording, for example: “This OEWN 2026 core dataset contains 136,018 word entries and 107,535 synsets.” Avoid describing that as “the total number of English words.” Keep the separate frequency list responsible for test sampling. If OEWN's coverage proves too narrow during inspection, Wiktionary/Kaikki can be considered as a separately licensed supplement.

Sources checked for this note: [OEWN releases and counts](https://github.com/globalwordnet/english-wordnet/releases), [OEWN downloads and licence](https://en-word.net/downloads), [OED figures](https://corp.oup.com/oxford-word-of-the-year-2026-press-kit/), [Oxford Languages dictionary figure](https://languages.oup.com/google-dictionary-en/), and [Oxford Languages word-list figure](https://languages.oup.com/products/word-lists/). The earlier [Kaikki English dictionary comparison](https://kaikki.org/dictionary/English/index.html) remains available for future coverage review.

## Daily vocabulary learning

The creator wants a way to learn new vocabulary every day. Treat this as a learning flow alongside the assessment. Keep its practice and review history in the user's profile and separate from test scores.

**AI suggestion:** each daily session can review words that are due, then introduce a user-selected number of new words from a frequency group in the selected target language. Ask the learner to explain each word before showing its reference meaning and examples. Let the learner record whether they got it, partly understood it, missed it, or are not sure. Use that response to schedule another review, without calling one correct response permanent mastery.

The [current daily defaults](../README.md#learn-every-day) remain open for evaluation. If a language lacks a usable frequency list or dictionary pack, explain that the feature needs those resources rather than silently applying English data.

## Later feature: read a PDF or text document

The [course manifest standard](FEATURE_COURSE_MANIFESTS.md) defines a separate activity for analyzing the learner's own text and Markdown files. Its word counts provide partial evidence of vocabulary used in the submitted sample. The [writing usage task order](TASKS/TASK-ORDER_COURSE-MANIFESTS-AND-WRITING-USAGE.md) covers folder scanning and descriptive results. Overall grading remains halted.

Treat document analysis as a separate feature from the baseline test. Reading a document can identify vocabulary that appears there; by itself, it cannot determine whether the person knows those words.

Proposed flow:

1. Read the selected text locally where practical.
2. Find word forms and group common inflections under a headword while preserving the form that appeared in the document.
3. Show the word in its original sentence, its dictionary sense, and its frequency group for that target language when available.
4. Label each word **tested**, **not yet checked**, or **missed on a test**. Do not call an untested word “unknown.”
5. Let the person start a meaning question for a selected word and add missed words to a practice list.

The document result should be a vocabulary guide for that text, not a claim about the person's total vocabulary in that language. Local processing is the proposed default because documents can contain private material.

## Development and evaluation stages

1. **Define the claim.** Settle the role of Explain and Choose modes and how each result is worded.
2. **Choose licensed data.** Review frequency-list and dictionary candidates separately. Record provenance and reuse obligations.
3. **Build original language-pack items.** Each item needs a target language, headword, part of speech, target sense, frequency group when available, prompt, response mode, reference meaning, source, and review status. Choose-mode items also need options and a scoring key.
4. **Review item quality.** Check that the intended meaning is unambiguous, distractors are plausible without being trick questions, the sentence supports the target sense, and the language does not depend on obscure cultural knowledge.
5. **Evaluate before making strong claims.** Review item difficulty, guessing, consistency, and coverage with learners across the intended age and experience ranges. Automated scoring checks have passed for the first generated batch. Independent review and learner testing remain pending.
6. **Add daily learning.** Track new words and due reviews in the user's profile, separate from assessment results.
7. **Add document analysis.** Build the PDF/text vocabulary guide after the word inventory and dictionary provenance are settled.

## Open decisions

- Which English variety or varieties should the first English frequency list represent, and which frequency lists can support later languages?
- Should the proposed rank groups be adopted, changed, or supplemented by an academic-word group?
- Should Explain be the primary assessment mode or an optional mode alongside Choose? What response language should Explain accept?
- How long should the first assessment be? Set this after choosing groups and reviewing the trade-off between time and a stable result.
- What daily word count and review schedule should the learning flow use?
- What mouse and keyboard controls should the terminal screen provide, and how should hint use affect a result?
- Should a person be able to retake the same version for practice, with a separate calibrated version reserved for measuring change?
- Which dictionary and frequency datasets meet the software's licensing and attribution needs for each target language?

## Sources

- [Albalawi (2024): Key Issues and Considerations in Measuring Vocabulary Growth](https://files.eric.ed.gov/fulltext/EJ1444050.pdf)
- [Webb, Sasao and Ballance (2017): The Updated Vocabulary Levels Test](https://www.wgtn.ac.nz/__data/assets/pdf_file/0004/1710697/Webb-Sasao-Ballance-2017.pdf)
- [Council of Europe (2020): CEFR Companion Volume](https://rm.coe.int/cefr-companion-volume-with-new-descriptors-2020/16809ea0d4)
- [Wiktionary copyright policy](https://en.wiktionary.org/wiki/Wiktionary:Copyrights)
