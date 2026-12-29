# Explore Graph — Compact word panel and button

**Layout implemented · Button purpose and runtime review pending**

Remove the blank row above the active word in the upper panel. Place a button at the left end of the top border, as marked in the creator's screenshot.

The [word panel](../../vocabulary_machine/word_panel.py) now starts the word directly below the border. Terminals at least 36 rows tall give one row back to the canvas. Smaller layouts already omitted the blank row. The [shared frame](../../vocabulary_machine/graph_ui.py) draws the top and bottom captions without consuming content rows.

The temporary `[ … ]` button is inactive. The creator will specify its purpose before the label, keyboard shortcut and mouse action are implemented.

## Open checks

- [ ] Review the button position and spacing at compact and tall terminal sizes, including expanded definitions and Test mode.
- [ ] Confirm the button's behavior with the creator, then implement mouse and keyboard controls.
