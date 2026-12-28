# Task Order: Explore Graph word exposure and recall labels

**Status:** Implemented. The Explore Graph now colors word buttons from the active profile's spelling-wide exposure record. The [inline Test mode](TASK-ORDER_EXPLORE-GRAPH-TEST-MODE.md) shows the four self-ratings only during comparison.

## Goal

Show which spellings the learner has not opened and which they have opened, using the profile's global per-spelling record. Keep this exposure state separate from self-rating for one dictionary meaning.

Use the two exposure colors on word buttons and the selected headword at the top. Do not list **New** or **Seen** in the rating legend. The selected meaning's recall status remains visible in the top status line; the rating legend explains **Missed**, **Not sure**, **Partly**, and **Got it**.

## Profile records

Use the active profile's Explore Graph database in [`explore_progress.py`](../../vocabulary_machine/explore_progress.py):

- `words` has one row per spelling. It records first and last opening times, opening count, and accumulated viewing seconds. This is the profile-wide record across every OEWN meaning for that spelling.
- `meanings` has one row per spelling and OEWN sense after a completed recall check. It records the check count, last check, latest self-rating, and rating totals.
- `attempts` stores the answer text, self-rating, spelling, OEWN sense and UTC timestamp for each newly completed check. The summary and attempt are saved in one transaction. Older profiles keep their summaries. **H History** identifies earlier checks without stored text.

| Display | Profile evidence | Effect |
|---|---|---|
| **New color** | No `words` row for this spelling | The learner has not opened this spelling in Explore Graph. |
| **Seen color** | A `words` row exists for this spelling | The learner opened the spelling at least once. Use the Seen color for every meaning of that spelling, even if one meaning has a recall rating. |
| Selected meaning has no saved rating | No `meanings` row for this spelling and selected sense | Show the exposure details and that no rating is saved in the top status line. |
| **Missed**, **Not sure**, **Partly**, or **Got it** | A `meanings` row exists for this spelling and selected sense | Show the latest self-rating in the selected meaning's top status line. The rating does not change the word button's New/Seen color. |

An unopened spelling has no `words` row. Opening it starts a visit. **Total** combines saved seconds and the current unsaved interval across all meanings and visits for this profile. Changing meaning keeps the same visit. The interactive graph saves each second and flushes the remaining fraction on pause, word change or exit. Search, details, branch selection and inline recall checks pause the timer. Plain mode saves when leaving the word screen. Time and opening count do not imply understanding.

The interactive graph launcher and the Vocabulary menu share the active profile. Earlier standalone sessions used an in-memory database, so their discarded time cannot be recovered. Automated captures use temporary profiles.

## Recall label copy

Remove New and Seen from the rating legend. Keep these contextual labels beside their colors:

| Status label | Context text | Word count |
|---|---|---:|
| **1 Missed** | I could not explain this meaning correctly | 7 |
| **2 Not sure** | Unsure if my explanation matched this meaning | 7 |
| **3 Partly** | My explanation captured only part of it | 7 |
| **4 Got it** | My explanation captured the meaning accurately | 6 |

There is no manual New/Seen toggle. The profile record determines the two exposure colors. The recall flow is the only action that saves a self-rating.

## Layout and interaction

- Color each graph word button from its spelling-level `words` record, independent of the selected sense's rating.
- Color the selected headword at the top from the same spelling-level record.
- Use plain text with no background for the total, rating and opening count. On narrow screens omit trailing fields that do not fit. Details shows the full line.
- Show the four recall ratings and their context only after revealing the definition. Do not show New or Seen there.
- At 60 by 16, reserve four rows for rating context and keep the selected branch and its choices visible. At 104 by 34, preserve the larger scrollable branch view. Keep the controls between the word and branch panels.

## Review scenarios

1. With a fresh profile, an unopened spelling's graph button uses the New color.
2. Opening the spelling creates one spelling-level exposure row; buttons for all its meanings use the Seen color.
3. Switching to another meaning does not create a separate exposure state or reset the spelling-wide timer.
4. Saving a self-rating changes only the selected meaning's status line; every graph button for the spelling remains Seen-colored.
5. The saved opening count and accumulated viewing time persist after leaving and reopening Explore Graph.
6. Leaving a recall flow without saving a rating leaves the selected meaning unrated.
7. Before reveal, the control panel hides all four rating buttons. After reveal, it shows them with their context.
8. Reopen the direct graph in the same profile. Verify that 8 seconds on forest, 12 on tree, 2 back on forest and 5 more on forest after restart show 15 seconds for forest and 12 for tree. Check that a second profile starts fresh.

## Implementation review

`Store.exposure_status()` reads the profile's `words` row by spelling. `Store.status()` continues to read sense-specific recall records. Graph buttons and the selected headword use the spelling-wide exposure state; the selected meaning line uses its saved recall state.

The profile-backed status test covers an unopened spelling, opening and persistence, sense-specific ratings, and the fact that rating one meaning does not change the spelling-wide exposure state. The terminal simulator capture is in the ignored `build/graph-panels/` folder for 60 by 16 and 104 by 34 layouts. The full existing suite still has one unrelated stale-data-version assertion in `tests/test_study.py`: it expects `en-oewn-predefined-2026-1`, while the current data returns `en-oewn-predefined-2026-3`.

Native terminal mouse behavior remains unverified.

No vocabulary-level score or automatic grading is part of this task.
