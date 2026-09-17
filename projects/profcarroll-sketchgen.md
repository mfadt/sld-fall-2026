# sketchgen

- **GitHub**: [@profcarroll](https://github.com/profcarroll)
- **Repo**: https://github.com/profcarroll/sketchgen
- **Device**: Ampere 16 OCPU/96GB
- **Model(s)**: self-hosted `qwen3-coder:30b-a3b` (generator + critic, on the Ampere
  node); built with Claude (Claude Code)
- **Status**: working

A self-critiquing, self-generating synthetic p5.js gallery: a self-hosted language
model writes p5.js sketches, a second pass critiques them, and the gallery publishes
only the ones that survive. Public gallery:
[`profcarroll/sketchgen-gallery`](https://github.com/profcarroll/sketchgen-gallery).
