# Explore Graph — Compact word panel and tabs

**Layout implemented · Second panel and runtime review pending**

Keep the upper panel compact. The creator's screenshot showed that the border button touched the word banner. The [graph header](../../vocabulary_machine/graph_header.py) now uses the former title area for tabs. The word panel has a continuous top border.

The [word panel](../../vocabulary_machine/word_panel.py) now starts the word directly below the border. Terminals at least 36 rows tall give one row back to the canvas. Smaller layouts already omitted the blank row. The [shared frame](../../vocabulary_machine/graph_ui.py) draws the top and bottom captions without consuming content rows.

The active tab is Word. The inactive ellipsis reserves space for the second panel. The existing Tab key still cycles through words.

## Open checks

- [ ] Review tab spacing at compact and tall terminal sizes, including expanded definitions and Test mode.
- [ ] Confirm the second panel and its label, then implement mouse and keyboard switching.
