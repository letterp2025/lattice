# Explore Graph in Test mode

**Status** Implemented. The interactive graph stays visible during browsing, explanation, comparison and self-rating.

## Creator direction

> test mode is about showing everything on the graph no definition

> It is like you are exploring it in test mode

> I also dont like that we are entering a different view

> just show the input text here and then hide all of the button missed and such that is suppose to be for after the test mode

## One graph, two modes

Keep the same graph on screen. Explore shows definitions. Test hides definitions while the learner explores freely. Switching modes preserves the word, meaning, trail and selected node. The lower panel adapts to the available height and keeps the selected branch or canvas nodes visible. The main app currently uses the canvas; `preview_graph.py` remains the tree comparison.

For example, turn on Test at **forest**, follow **jungle**, go back and open **rustle**. All three words show their usual connections. No definition appears along the way. The learner can keep browsing without answering anything.

## Implemented interaction

- [x] Make **T** and its clickable label switch between Explore and Test in place. Show the active mode. Keep Test active across navigation, including Back, search, Surprise me, branch paging and meaning changes. Switching back to Explore restores normal definitions at the same position.
- [x] Keep all branch headings, related words, synonyms, topic groups and example sentences available. Hide dictionary definitions in the header, Details and any search or branch results. Neither mode previews the highlighted link in the control panel. Keep the definition row reserved so the tree stays still.
- [x] Show an answer field in the pinned panel during Test. Click the field or press **E** to type about the current headword and meaning. Keep the four ratings hidden during Explore, Test browsing and typing. Typing letters such as T, M or Q must enter text. Escape cancels editing and restores graph navigation.
- [x] After entry, press **Enter** or click **Show definition**. Compare their explanation with the current meaning in place. Keep other definitions hidden. Offer **Missed**, **Not sure**, **Partly** and **Got it** in the control panel by click or number keys 1 through 4. Keep the tree visible through entry, comparison and rating. No separate prompt, results page or modal.
- [x] On rating or cancellation, hide the definition again and stay in Test. Opening another word or meaning clears the previous reveal and draft. Save a check only on explicit rating, for the exact spelling and sense being checked.
- [x] Save each completed explanation with its rating and timestamp in the active profile. Show **Saved rating** and **E Try again** for a rated meaning. A new attempt requires an explicit action. Browsing and canceled drafts create no attempts.
- [x] Make **H History** available in both modes. Count all checks for the spelling across meanings. Display the saved answers newest first with meaning number, time and rating in the control panel. Preserve earlier rating totals and disclose when earlier answers are unavailable.
- [x] Use the same profile records in both modes. Count time spent browsing once. Changing mode must neither restart the timer nor add an opening. Preserve the existing pause during answer entry and rating.

## Implementation and checks

In [explore.py](../../vocabulary_machine/explore.py), keep the mode with the graph session across redraws and navigation. The T action changes the mode on the current word tree. The shared area below the word uses one row for Test and History, a second row for the Test answer field or saved rating, and four rows during editing or history. Navigation shortcuts stay above the word while browsing. The comparison temporarily uses eight rows for the answer, definition and four ratings. Apply the same visibility rule to every definition source, including plain text. Reuse [existing progress records](TASK-ORDER_EXPLORE-STATUS-RECORDS.md).

- [x] Extend [the terminal walkthrough](../../preview_graph.py) at 60×16 and 104×34 using a temporary profile. Capture the same tree before switching, during navigation, while typing, on reveal and after rating. Verify the headword and branches stay visible and aligned. Check keyboard and mouse controls.
- [x] Check a link with a dictionary definition and a topic link with an example. Verify no definition appears before explicit reveal, including on resize, Back or a meaning change. Allow access to long answers and definitions within the panel.
- [x] Verify browsing alone creates no ratings. Rate one meaning, open another and return. Confirm the saved rating belongs only to the original meaning, the total continues and Test remains active with definitions hidden.

**Tested** The terminal walkthrough in `build/graph-panels/` covers the inline controls at both sizes, including a saved answer after reopening the graph. [Progress tests](../../tests/test_explore_progress.py) cover repeated ratings across meanings, cancellation and older profiles with summaries alone. Mouse checks used simulated terminal input. Native terminal clicks remain unverified.

This task covers Explore Graph only. Learn today and proficiency grading stay unchanged.
