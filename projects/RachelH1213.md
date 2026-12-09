# Pocket Quest

- **GitHub**: [@RachelH1213](https://github.com/RachelH1213)
- **Repo**: https://github.com/RachelH1213/pocket-quest
- **Device**: Raspberry Pi 5 (4GB RAM)
- **Model(s)**: Claude Opus 5, co-author on every commit; `qwen3.5:9b` self-hosted for the in-game narrator
- **Status**: working

Pocket Quest is an adventure game that prints on a thermal receipt printer. The
story comes out on paper one receipt at a time and the player keeps it. A screen
beside the printer holds the map, the station clock, what is in their pockets
and what they can do — and not one word of the story. The puzzle is solved by
putting two receipts side by side.

Chapter 01 plays from beginning to end: eight places, twenty-one scenes, sixteen
kinds of receipt, three endings, no dependencies outside the Python standard
library, and a hundred and forty-six tests over it. The arcade buttons in the
original pitch were dropped in November — two buttons cannot take a typed name,
and they held every scene to two choices — so the input is a keyboard.

The AI is a co-author rather than a feature. Every commit carries a
`Co-Authored-By:` trailer. The game ships with no model in it and the narrator
is off unless it is switched on; one scene is open to a self-hosted model behind
a harness that throws away any reply carrying a time, a code or a bay number,
because those are the evidence the puzzle is built from. The README has the
harness, the measurements, and what the model still gets wrong.

<!-- Real name optional and your choice; username is enough. No emails here. -->
