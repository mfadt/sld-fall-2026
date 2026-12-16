# Mote

- **GitHub**: [@there-fore](https://github.com/there-fore)
- **Repo**: https://github.com/there-fore/n810-project
- **Device**: Nokia N810 (2007, Maemo Diablo, Python 2.5 + pygame), with my Oracle Cloud node as its mind
- **Model(s)**: Gemma 4 E2B writes everything Mote says and Qwen3-ASR hears the hello, both on my own Oracle node; Claude Opus 5.5 (via Claude Code) co-wrote the code
- **Status**: working, shown at the 9 Dec showcase

A small creature that lives in a Nokia N810. You say hello to an egg, look after what hatches until it is grown, then let it go out into the world.

**What a visitor does (about 3-4 minutes)**
1. Says hello to an egg. How they say it (quiet, loud, long or short) sets Mote's personality and colour, and the words they say become its first word and first memory.
2. Meets its needs from a thought bubble: taps the bowl or the ball, pets or holds it.
3. Turns off the lamp and covers the light sensor so it naps: the moon crosses the window, the sun rises, Mote grows. Woken too early, it is groggy.
4. After two naps it is grown. Sliding out the keyboard lets it go outside, where it waves and says a goodbye made from its own life (or "not yet" if a need ever ran empty).

**Where the AI is, and where it isn't**
1. Fixed rules on the device (needs, growth, naps, endings) keep it reliable, and every touch reacts instantly.
2. The model writes every line Mote says, for this visitor: from their hello, its personality and its memories. Lines come back in about 2 seconds.
3. Every line has a fallback on the device, so it still works if the network drops.

*Showcase notes: [project-card-update.md](https://github.com/there-fore/n810-project/blob/master/project-card-update.md). Build spec: [MOTE-REDESIGN.md](https://github.com/there-fore/n810-project/blob/master/MOTE-REDESIGN.md).*
