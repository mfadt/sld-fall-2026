# Echolight

- **GitHub**: [@hahha32](https://github.com/hahha32)
- **Repo**: not yet created — to be added by the Week ? proposal update
- **Device**: Raspberry Pi 4 Model B driving an ELEGOO UNO R3 over USB serial —
  breadboard with blue / green / yellow LEDs and matching buttons, a red "miss"
  LED, a passive buzzer, and an optional LCD1602
- **Model(s)**: Claude Opus 5.5 (co-author); song-writing model via Ollama —
  `qwen3-coder:30b-a3b` on the course cloud node planned, small local model TBD
- **Status**: early prototype — all LEDs and buttons wired and tested on the UNO;
  a standalone 3-colour / 5-second round runs on the UNO alone; the Pi-side game
  and AI song generator are written and pass offline tests, but the Pi isn't set
  up yet and the buzzer isn't wired

A tiny memory game whose melodies are written by a language model: the Pi asks a
model for a short tune, checks that it's playable, and turns each note into a
blue, green or yellow flash with a matching buzzer tone. The player echoes the
phrase on three buttons before time runs out — a wrong press or a timeout and the
red light blinks twice, and clearing every phrase plays the whole song back as a
light show.

*(Optional links as the semester goes: proposal doc, demo video, final release.)*
