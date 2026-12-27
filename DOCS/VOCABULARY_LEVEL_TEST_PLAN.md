# Vocabulary Level Test Plan

**Status:** Proposed  
**Version:** 0.1  
**Scope:** Plan the first English vocabulary assessment and the later document vocabulary feature. No software has been implemented or evaluated yet.

## Recommendation

For the first version, measure one thing clearly: **whether a person can recognize the meaning of sampled English words**. Present the result as a word-meaning profile across common-to-less-common vocabulary bands. Do not present it as a complete vocabulary size, an overall English level, or a CEFR level.

This is the simplest useful foundation for the idea in the Vocabulary Machine discussion: words, their meanings, and a way for someone to see where they are. Other kinds of word knowledge can become later paths.

## What “vocabulary level” can mean

Vocabulary knowledge has several dimensions. These dimensions overlap, but one short test cannot measure all of them at once.

| Dimension | What it asks | First version |
|---|---|---|
| Receptive meaning recognition | When shown a word, can the person recognize its meaning? | **Measure this.** |
| Receptive depth | Does the person understand more than one sense, word parts, collocations, register, or meaning in context? | Defer. |
| Productive vocabulary | Can the person recall a word and use it in speech or writing? | Defer to a separate mode. |
| Overall English proficiency | Can the person communicate across reading, writing, listening, speaking, grammar, and vocabulary? | Out of scope for this tool. |

Assessment literature separates breadth from depth, and receptive knowledge from productive knowledge. It also calls for validity, reliability, and practicality: the test should measure what it says it measures, give reasonably consistent results, and be usable in practice. [Albalawi, “Key Issues and Considerations in Measuring Vocabulary Growth” (2024)](https://files.eric.ed.gov/fulltext/EJ1444050.pdf)

The updated Vocabulary Levels Test is a useful reference for frequency-based receptive assessment. Its authors state that it measures recognition of form-meaning connections at selected frequency levels; it does not measure productive vocabulary, use in writing, collocation, word parts, polysemy, or total vocabulary size. They also call for validity evidence for new tests. [Webb, Sasao and Ballance, “The Updated Vocabulary Levels Test” (2017)](https://www.wgtn.ac.nz/__data/assets/pdf_file/0004/1710697/Webb-Sasao-Ballance-2017.pdf)

The CEFR vocabulary descriptors also describe range and control in use, including choosing appropriate expressions and handling collocations. A word recognition score by itself is not a CEFR assessment. [Council of Europe, CEFR Companion Volume (2020), vocabulary range and control](https://rm.coe.int/cefr-companion-volume-with-new-descriptors-2020/16809ea0d4)

## Proposed first test

### Question format

1. Show one English headword. If the word has multiple meanings, show a short, original sentence to identify the intended sense.
2. Ask the person to choose the meaning that fits. Include a **“Not sure”** option so the test does not force a guess.
3. After the response, show the meaning and a short explanation or example. Record the response for the result and, if the person wants, a practice list.

This measures recognition of a word-meaning connection for the sampled sense. It does not prove that the person can recall the word without choices or use it correctly in their own writing. A context sentence may also help someone infer a meaning, so the result should say that the question tested meaning recognition in context.

Create original questions and distractors. Existing vocabulary tests can inform the construct and format, but their question text, answer keys, and proprietary item banks should not be copied unless reuse rights are clear.

### Word selection and classification

Use a documented English frequency list to create common-to-less-common bands. Frequency is a practical way to sample the language; it is not a complete definition of difficulty or a guarantee that every learner knows words in that order.

For the first result, show performance by band and the number of items answered in each band. Avoid converting a small set of questions into a precise claim such as “you know 4,327 words.” A short sample is too dependent on which words were selected, the person's background, and guessing. The updated Vocabulary Levels Test paper discusses limits in what frequency-band tests can claim and why validation matters.

Start by treating a **headword or lemma** as the item being tested. Do not infer that knowing one form proves knowledge of every related form or every meaning. The test data can record part of speech and sense so the same spelling with different meanings is not collapsed into one answer.

### First result screen

Proposed result fields:

- total correct, incorrect, and “Not sure” responses;
- correct and attempted counts for each frequency band;
- the test version and number of sampled items;
- a plain explanation that this is a sampled word-meaning result, not an overall English level;
- an option to review missed and uncertain words.

For the first version, call the result an **English word-meaning profile**. A future version may estimate a broader range after the item bank and scoring have been evaluated. Adaptive testing or a single numerical “level” should wait until there are enough calibrated items to support it.

Keep the first result descriptive rather than age-normed. The test can be available to the full intended audience without claiming that a score means the same thing for every age, education history, or English-learning background.

## How the dictionary fits

A dictionary can provide definitions, senses, parts of speech, and examples. It does not tell us which words to sample or whether a person knows them. Keep these data sources distinct:

- **Dictionary data:** definitions, senses, examples, and word forms.
- **Frequency data:** evidence for placing a headword in a common-to-less-common band.
- **Assessment items:** the selected sense, prompt, context, answer options, explanation, and scoring key.

Store source and licence information for every imported dataset and question item. Wiktionary entry text is dual-licensed under CC BY-SA 4.0 and the GNU Free Documentation License; its reuse has attribution and share-alike conditions, and entries can include outside material with different terms. Review those obligations before choosing it for bundled data. [Wiktionary copyright policy](https://en.wiktionary.org/wiki/Wiktionary:Copyrights)

**Dictionary decision:** Use Open English Wordnet (OEWN), starting with its 2026 core edition, as the dictionary dataset for this project. The creator accepted this choice on 2026-12-27. Before implementation, inspect the entries and data format, record the version, and confirm the planned redistribution details against the licence. The frequency list remains a separate, undecided data source.

### Dictionary research — AI research note

**Status:** OEWN selection accepted; implementation and coverage review not yet done.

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

## Later feature: read a PDF or text document

Treat document analysis as a separate feature from the baseline test. Reading a document can identify vocabulary that appears there; by itself, it cannot determine whether the person knows those words.

Proposed flow:

1. Read the selected text locally where practical.
2. Find word forms and group common inflections under a headword while preserving the form that appeared in the document.
3. Show the word in its original sentence, its dictionary sense, and its frequency band.
4. Label each word **tested**, **not yet checked**, or **missed on a test**. Do not call an untested word “unknown.”
5. Let the person start a meaning question for a selected word and add missed words to a practice list.

The document result should be a vocabulary guide for that text, not a claim about the person's total English vocabulary. Local processing is the proposed default because documents can contain private material.

## Development and evaluation stages

1. **Define the claim.** Confirm that version one measures receptive word-meaning recognition and settle how the result is worded.
2. **Choose licensed data.** Review frequency-list and dictionary candidates separately. Record provenance and reuse obligations.
3. **Build an original item bank.** Each item needs a headword, part of speech, target sense, frequency band, prompt, options, correct answer, explanation, source, and review status.
4. **Review item quality.** Check that the intended meaning is unambiguous, distractors are plausible without being trick questions, the sentence supports the target sense, and the language does not depend on obscure cultural knowledge.
5. **Evaluate before making strong claims.** Once a prototype exists, review item difficulty, guessing, consistency, and coverage with learners across the intended age and experience ranges. Treat this as future evaluation; no testing has been run.
6. **Add separate modes.** Consider word recall and use-in-a-sentence after the receptive mode is clear. Keep their results separate until evidence supports combining them.
7. **Add document analysis.** Build the PDF/text vocabulary guide after the word inventory and dictionary provenance are settled.

## Open decisions

- Which English variety or varieties should the first frequency list represent?
- Should version one use frequency bands only, or also a separate academic-word band?
- How long should the first assessment be? Set this after choosing the bands and reviewing the trade-off between time and a stable result.
- Should a person be able to retake the same version for practice, with a separate calibrated version reserved for measuring change?
- Which dictionary and frequency datasets meet the software's licensing and attribution needs?

## Sources

- [Albalawi (2024): Key Issues and Considerations in Measuring Vocabulary Growth](https://files.eric.ed.gov/fulltext/EJ1444050.pdf)
- [Webb, Sasao and Ballance (2017): The Updated Vocabulary Levels Test](https://www.wgtn.ac.nz/__data/assets/pdf_file/0004/1710697/Webb-Sasao-Ballance-2017.pdf)
- [Council of Europe (2020): CEFR Companion Volume](https://rm.coe.int/cefr-companion-volume-with-new-descriptors-2020/16809ea0d4)
- [Wiktionary copyright policy](https://en.wiktionary.org/wiki/Wiktionary:Copyrights)
