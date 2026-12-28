# Explore Graph in Test mode

**Status** Implemented. The interactive graph stays visible during browsing, explanation, comparison and self-rating.

## Creator direction

> test mode is about showing everything on the graph no definition

> It is like you are exploring it in test mode

> I also dont like that we are entering a different view

> just show the input text here and then hide all of the button missed and such that is suppose to be for after the test mode

## One graph, two modes

Keep the same tree on screen. Explore shows definitions. Test hides definitions while the learner explores freely. Switching modes preserves the word, meaning, trail, highlighted link, visible groups and scroll position. Keep the fixed header, branches, word colors, coverage, total time and footer in place.

For example, turn on Test at **forest**, follow **jungle**, go back and open **rustle**. All three words show their usual connections. No definition appears along the way. The learner can keep browsing without answering anything.

## Implemented interaction

- [x] Make **T** and its clickable label switch between Explore and Test in place. Show the active mode. Keep Test active across navigation, including Back, search, Surprise me, branch paging and meaning changes. Switching back to Explore restores normal definitions at the same position.
- [x] Keep all branch headings, related words, synonyms, topic groups and example sentences available. Hide dictionary definitions in the header, the selected link preview, Details and any search or branch results. When an example is missing, omit the definition fallback. Keep the definition row reserved so the tree stays still.
- [x] Show an answer field in the pinned panel during Test. Click the field or press **E** to type about the current headword and meaning. Keep the four ratings hidden during Explore, Test browsing and typing. Typing letters such as T, M or Q must enter text. Escape cancels editing and restores graph navigation.
- [x] After entry, press **Enter** or click **Show definition**. Compare their explanation with the current meaning in place. Keep other definitions hidden. Offer **Missed**, **Not sure**, **Partly** and **Got it** in the footer by click or number keys 1 through 4. Keep the tree visible through entry, comparison and rating. No separate prompt, results page or modal.
- [x] On rating or cancellation, hide the definition again and stay in Test. Opening another word or meaning clears the previous reveal and draft. Save a check only on explicit rating, for the exact spelling and sense being checked. Keep typed explanations private and transient.
- [x] Use the same profile records in both modes. Count time spent browsing once. Changing mode must neither restart the timer nor add an opening. Preserve the existing pause during answer entry and rating.

## Implementation and checks

In [explore.py](../../vocabulary_machine/explore.py), keep the mode with the graph session across redraws and navigation. The T action changes the mode on the current word tree. The answer field and comparison use the same eight footer rows. Apply the same visibility rule to every definition source, including plain text. Reuse [existing progress records](TASK-ORDER_EXPLORE-STATUS-RECORDS.md).

- [x] Extend [the terminal walkthrough](../../preview_graph.py) at 60×16 and 104×34 using a temporary profile. Capture the same tree before switching, during navigation, while typing, on reveal and after rating. Verify the headword and branches stay visible and aligned. Check keyboard and mouse controls.
- [x] Check a link with a dictionary preview and a topic link with an example. Verify no definition appears before explicit reveal, including on resize, Back or a meaning change. Allow access to long answers and definitions within the panel.
- [x] Verify browsing alone creates no ratings. Rate one meaning, open another and return. Confirm the saved rating belongs only to the original meaning, the total continues and Test remains active with definitions hidden.

This task covers Explore Graph only. Learn today and proficiency grading stay unchanged.
