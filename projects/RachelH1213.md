# Wordlings

- **GitHub**: [@RachelH1213](https://github.com/RachelH1213)
- **Repo**: https://github.com/RachelH1213/wordlings
- **Device**: Raspberry Pi 5 (4GB RAM), Symcode MJ-5890K 58mm USB thermal printer
- **Model(s)**: Claude Opus 5, Claude Opus 5.5 and Claude Fable 5.2, co-authors on every commit; `qwen3.5:2b` self-hosted in Ollama on the Pi, reading the words in the game
- **Status**: working, shown at the Final Showcase

Wordlings is a king-of-the-hill arcade game on a Raspberry Pi with a receipt
printer. You type any word. A small language model on the Pi reads it, writes
one sentence about it and picks an element: fire, water or grass. The program
builds a creature from that, the printer gives you its card, and the creature
fights for one of three seats on a ladder. Whoever is left on a seat is what
the next visitor has to beat, and their card goes on a board beside the stand.

The model is asked for very little on purpose. On the Pi, asking it for a whole
creature took 28 seconds and timed out every time; asking for one sentence and
then one element takes about 8. Every number, every move a champion makes and
who wins are plain code with tests, and the model's reply is checked rather
than trusted. The game also runs with no model and no printer.

This is the second game in the repository. The first, Pocket Quest, an
adventure printed on receipts, was finished and tested, and the first person to
play it cold reached the end without knowing what it had been about. Wordlings
was designed in response, on the same hardware, in the days before the
showcase. Pocket Quest is still in the repository and still runs. How the work
was done with AI coding models (rules files, a controller agent checking a
developer agent, tests for every bug found) is written up in `docs/MAKING-OF.md`.

<!-- Real name optional and your choice; username is enough. No emails here. -->
