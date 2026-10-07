# AI-Assisted Memory Camera

- **GitHub**: [@milindanand13](https://github.com/milindanand13)
- **Repo**: https://github.com/milindanand13/n900-memorycam
- **Device**: Nokia N900 (on loan from the course)
- **Model(s)**: GPT-6.1 Sol and GPT-6 (via OpenAI Codex), and Claude Opus 5.5 (via Claude Code) as co-authors; Gemma 4 26B (installed locally via Ollama; planned image analysis, inference unverified); Qwen3.5 4B (local text inference smoke test passed)
- **Status**: prototype — N900 capture and checksum-verified photo transfer to the Mac work (started by hand over SSH); automatic transfer, matching and printing are next

I am repurposing a Nokia N900 as a daily camera for a reflective journaling system connected to my personal library of images. At the end of each day, an AI system chooses one photograph from everything I took that day and uses it as a query into my photographic history, searching for an older image connected through visual similarity, faces, meaning, time, season, or location. Rather than revealing the match immediately, the system prints the archival photograph later in the evening on a thermal printer alongside the new photograph it matched with. Together, the two images act as a journaling prompt. The AI chooses which of the day's photos to keep and which past moment to resurface, but I decide what the connection means.

*Hosting note: my Oracle account is suspended, so processing is planned on my Mac first. Local Qwen3.5 4B text inference has passed; Gemma inference and image analysis remain unverified. Progress log: [docs/progress.md](https://github.com/milindanand13/n900-memorycam/blob/main/docs/progress.md).*
