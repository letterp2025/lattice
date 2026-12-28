# Explore Graph in Test mode

**Status** Planned. The current T action opens a separate recall screen. This order replaces that interaction.

## Creator direction

> test mode is about showing everything on the graph no definition

> It is like you are exploring it in test mode

> I also dont like that we are entering a different view

## One graph, two modes

Keep the same tree on screen. Explore shows definitions. Test hides definitions while the learner explores freely. Switching modes preserves the word, meaning, trail, highlighted link, visible groups and scroll position. Keep the fixed header, branches, word colors, coverage, total time and footer in place.

For example, turn on Test at **forest**, follow **jungle**, go back and open **rustle**. All three words show their usual connections. No definition appears along the way. The learner can keep browsing without answering anything.

## Proposed interaction

- [ ] Make **T** and its clickable label switch between Explore and Test in place. Show the active mode. Keep Test active across navigation, including Back, search, Surprise me, branch paging and meaning changes. Switching back to Explore restores normal definitions at the same position.
- [ ] Keep all branch headings, related words, synonyms, topic groups and example sentences available. Hide dictionary definitions in the header, the selected link preview, Details and any search or branch results. When an example is missing, omit the definition fallback. Keep the definition row reserved so the tree stays still.
- [ ] Offer **Explain** on the graph for the current headword and meaning. Open an inline text field in the pinned panel. Typing letters such as T, M or Q must enter text. Escape cancels editing and restores graph navigation.
- [ ] After entry, let the learner choose **Show definition**. Compare their explanation with the current meaning in place. Keep other definitions hidden. Offer **Missed**, **Not sure**, **Partly** and **Got it** beside the graph. Keep the tree visible through entry, comparison and rating. No separate prompt, results page or modal.
- [ ] On rating or cancellation, hide the definition again and stay in Test. Opening another word or meaning clears the previous reveal and draft. Save a check only on explicit rating, for the exact spelling and sense being checked. Keep typed explanations private and transient.
- [ ] Use the same profile records in both modes. Count time spent browsing once. Changing mode must neither restart the timer nor add an opening. Preserve the existing pause during answer entry and rating.

## Implementation and checks

In [explore.py](../../vocabulary_machine/explore.py), keep the mode with the graph session across redraws and navigation. Replace the T action that exits the graph for `recall_check()`. Apply the same visibility rule to every definition source, including plain text. Reuse [existing progress records](TASK-ORDER_EXPLORE-STATUS-RECORDS.md).

- [ ] Extend [the terminal walkthrough](../../preview_graph.py) at 60×16 and 104×34 using a temporary profile. Capture the same tree before switching, during navigation, while typing, on reveal and after rating. Verify the headword and branches stay visible and aligned. Check keyboard and mouse controls.
- [ ] Check a link with a dictionary preview and a topic link with an example. Verify no definition appears before explicit reveal, including on resize, Back or a meaning change. Allow access to long answers and definitions within the panel.
- [ ] Verify browsing alone creates no ratings. Rate one meaning, open another and return. Confirm the saved rating belongs only to the original meaning, the total continues and Test remains active with definitions hidden.

This task covers Explore Graph only. Learn today and proficiency grading stay unchanged.
