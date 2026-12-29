# Explore Graph — Word and User Record toggle

**Implemented · Runtime review pending**

The [graph header](../../vocabulary_machine/graph_header.py) has one button showing the current view. Word is the default. Click the button or press U to replace the lower canvas with User Record. Toggle again or press Esc to return to the same map and cursor.

The [word panel](../../vocabulary_machine/word_panel.py) now starts the word directly below the border. Terminals at least 36 rows tall give one row back to the canvas. Smaller layouts already omitted the blank row. The [shared frame](../../vocabulary_machine/graph_ui.py) draws the top and bottom captions without consuming content rows.

The [User Record panel](../../vocabulary_machine/user_record_panel.py) uses the canvas dimensions. It reads [profile progress](../../vocabulary_machine/explore_progress.py) in most recently opened order, one row per spelling. Only opened words appear. Checks include all meanings of that spelling. Reviewing records pauses the word timer. Plain mode uses the same rows.

Click a word or select it with Up/Down and press Enter to return to Word with the selected spelling centered. Plain mode offers numbered records. The profile tracks visits by spelling, so opening another word uses the same first meaning as exact search. Selecting the current spelling keeps its active meaning.

## Open checks

- [ ] Check the toggle, mouse wheel, arrows, Page Up, Page Down, Home and End in compact and tall terminals. Review expanded definitions and Test mode.
- [ ] Confirm profile isolation, totals, plain mode and return to the exact canvas position without adding visits.
- [ ] Reopen a clipped word and an ambiguous spelling by mouse, keyboard and plain menu. Confirm only a change of spelling adds a visit.
