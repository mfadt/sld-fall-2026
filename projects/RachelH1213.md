# Pocket Quest

- **GitHub**: [@RachelH1213](https://github.com/RachelH1213)
- **Repo**: https://github.com/RachelH1213/pocket-quest
- **Device**: Raspberry Pi 5 (4GB RAM)
- **Model(s)**: Narrator model TBD (arrives at milestone 6); developed with Claude Code
- **Status**: concept

Pocket Quest is a physical adventure game that the player reads on printed
receipts instead of a screen. A thermal printer delivers story scenes, choices,
quests, clues, maps and collectible items; physical buttons wired to the
Raspberry Pi are how the player answers. The Pi holds the real game state —
current scene, inventory, status, progression — so items print as their own
receipts and the inventory becomes a physical pile of paper.

An AI model joins later as a constrained narrator. It never controls the rules
or changes the game state: it receives structured state and writes narrative
inside limits the program sets, and a harness validates its output before
anything is printed. The game must be a complete, playable branching adventure
before any model is added.
