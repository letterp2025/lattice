# English frequency data

**Status**  Implemented pilot choice, proposed for evaluation.

The English pack uses [Peter Norvig's Google Books word counts](https://norvig.com/google-books-common-words.txt) from [Mayzner Revisited](https://norvig.com/mayzner.html). The underlying source is the [Google Books Ngram Viewer](https://books.google.com/ngrams). Google permits use of graphs and data for any purpose in its [Ngram Viewer licensing answer](https://books.google.com/ngrams/info). Credit Google Books and Norvig when reusing these ranks.

The input file contained 97,565 rows. Its SHA-256 was `61753219b405c097178934e6bfc8ee7e5abca03122f1bd1438d83b7e36f4c69b`. The run label uses the first eight digits to identify this snapshot.

To reproduce [en.txt](../vocabulary_machine/packs/en.txt), take the first whitespace-delimited field of every row, lowercase it and preserve source order. Discard counts. Write 16 space-separated forms per line with LF endings. The application numbers tokens from one and keeps the first position for any repeated form. The English pack matches each lowercase headword literally. Inflections retain their own positions. The list does not combine frequencies of related forms, senses or parts of speech.

| Band | Position |
|---|---|
| 1 | 1 to 1,000 |
| 2 | 1,001 to 2,000 |
| 3 | 2,001 to 3,000 |
| 4 | 3,001 to 5,000 |
| 5 | 5,001 onward |
| unranked | No matching token |

Book usage can differ from everyday speech or recent writing. These groups organize samples. They have no established mapping to difficulty or proficiency. For other languages, supply a separate ranked list with its own provenance.
