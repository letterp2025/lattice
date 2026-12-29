# JSON sessions and language packs

**Status**  Version 1 of the local prototype protocol. Command names and defaults are proposed.

## Course shortcuts

Use `lattice english vocabulary explore` to open English → Vocabulary → Explore Graph directly. Put `--plain` or `--profile PATH` before `english`. Closing the graph returns to the terminal.

Use `lattice english vocabulary writing` for the [writing analysis](FEATURE_COURSE_MANIFESTS.md). It reads UTF-8 text and Markdown recursively. With redirected input or output, supply an existing profile and saved folders or repeat `--root PATH` for each folder. Explicit roots replace the saved selection for one scan. The command writes status to stderr and the complete combined table to stdout. Use an export for structured JSON.

```text
lattice --profile PROFILE english vocabulary writing --root JOURNALS --root NOTES
lattice --profile PROFILE results list
lattice --profile PROFILE results show RUN_ID --details
lattice --profile PROFILE results export RUN_ID words.json
lattice --profile PROFILE results remove RUN_ID --yes
```

## External respondents

For interactive use, open `lattice` and choose English / Vocabulary / Learn today. The CLI can exchange questions and answers with any program that reads JSON. It includes no model or network service. Use an active profile or put `--profile PATH` before `test`. An absent profile produces an error without a prompt. The example uses a single question for clarity.

```text
vocab test start --interface json --respondent ai --mode choose --count 1 --output session.json
vocab test submit --session session.json --answers answers.json
```

The start command writes public questions to a new file, or stdout if you omit `--output`. Automated tests default to an AI respondent and Choose mode. Set `--respondent human` for a person using an external interface. The session fixes the respondent, mode, languages, question order, option IDs and versions. Keep the original session file. It omits the key, reference fields and hints. The CLI saves the private session in the selected profile.

Use `--method one-by-one` to sample the static OEWN reference bank. It defaults to Explain and has data for all 136,018 word/POS records. With `--mode choose`, it samples only the 41 items that currently have prepared choices; the all-word multiple-choice bank is not complete. The default method is the 40-item Saved question bank. The method ID is included in the session and result.

Copy the session's top-level `id` into the answers file. For every question, use the question ID and one of its listed choice IDs. For example, if the first question offers choice `b`, a one-question answer file could contain

```json
{"id":"COPY_SESSION_ID","answers":[{"id":"q1","choice":"b"}]}
```

Use `not_sure` for uncertainty. The CLI checks the original question file and requires exactly one answer for each ID. It grades the selections and emits the completed record to stdout. Human and AI results have distinct respondent labels. There is no combined score.

## Explain and self-rate

```text
vocab test start --interface json --mode explain --count 1 --output words.json
vocab test submit --session words.json --answers explanations.json
vocab test rate --session words.json --answers ratings.json
```

For a hypothetical question about a bridge, the explanations file might contain

```json
{"id":"COPY_SESSION_ID","answers":[{"id":"q1","explanation":"A structure that lets us cross a gap."}]}
```

Submit locks the explanations and returns reference meanings for review. The respondent then supplies a ratings file using `got_it`, `partly`, `missed` or `not_sure`.

```json
{"id":"COPY_SESSION_ID","ratings":[{"id":"q1","rating":"partly"}]}
```

Only the rating step completes this run. Repeating the same explanation submission retrieves the review again. The CLI rejects changed explanations after disclosure. It records self-ratings without machine grading.

Finished sessions are consumed once. To resume an unfinished session, reuse the public file and the same profile. To abandon one, remove only its matching private file under `sessions/` while the CLI is closed. No result is created. Keep private files separate from untrusted respondents. This is a local self-check with no proctoring.

## Additional languages

Supply `--pack PATH.json` to `test start`, `learn today` or `bands`. Put a UTF-8 file named `PATH.txt` beside it with the ranked headwords in descending frequency order, separated by whitespace. Exact matching lets each pack choose its spelling convention. Phrases without a matching single token are unranked. The UI uses English labels. The optional OEWN expansion and `lookup` command are specific to the built-in English dictionary.

Use the [English pack](../vocabulary_machine/packs/en.json) as the schema example.

- Provide a lowercase `language` tag, a `version` string, `dictionary` and `frequency` source versions, a `source` credit including reuse terms, and an `items` array.
- Each reviewed item has a unique `id`, `word`, `pos`, `sense`, `context`, `hint`, `meaning` and two distinct wrong meanings in `distractors`. An item can override the pack credit with its own `source`. Use original questions and check that only one option fits the supplied context.
- Keep item IDs stable and unique across packs of the same language. Daily progress uses language and item ID to identify a card. Assign a fresh ID when the sense changes. Record a new version when you edit content.
- Check the language's script in your terminal and provide appropriate headwords and normalization upstream. The current CLI handles Unicode text but does no automatic translation or morphological analysis. Frequency ranks from separate corpora cannot support direct comparisons between languages.
