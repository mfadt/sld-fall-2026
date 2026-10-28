# AI-Assisted Memory Camera

- **GitHub**: [@milindanand13](https://github.com/milindanand13)
- **Repo**: https://github.com/milindanand13/n900-memorycam
- **Device**: Nokia N900 (on loan from the course)
- **Model(s)**: GPT-6.1 Sol and GPT-6 (via OpenAI Codex), and Claude Opus 5.5 and Sonnet 5.5 (via Claude Code) as co-authors; CLIP ViT-B/32 (runs locally on my Mac; ranks archive photos against a query photo); Gemma 4 26B (installed locally via Ollama; image tagging not started, inference unverified); Qwen3.5 4B (local text inference smoke test passed)
- **Status**: prototype. Working: N900 capture, checksum-verified transfer, automatic copying to my Mac when the phone is on home Wi-Fi (a new photo copied unattended on Oct 27), and local CLIP matching of an archive photo to a query photo I supply. Not built yet: choosing the daily photo, printing (no printer ordered), nighttime scheduling, and detecting that I am home.

I am repurposing a Nokia N900 as a daily camera for a reflective journaling system connected to my personal library of images. At the end of each day, an AI system chooses one photograph from everything I took that day and uses it as a query into my photographic history, searching for an older image connected through visual similarity, faces, meaning, time, season, or location. Rather than revealing the match immediately, the system prints the archival photograph later in the evening on a thermal printer alongside the new photograph it matched with. Together, the two images act as a journaling prompt. The AI chooses which of the day's photos to keep and which past moment to resurface, but I decide what the connection means.

**Where it is.** Matching runs on my Mac with CLIP. On twelve fixed test queries I accepted five sample pairs against 603 portfolio images, and I qualitatively accepted the matches from a 905-image Google Photos pilot (one trip album). In six side-by-side votes on hand-picked pairs I preferred the CLIP match over a random one every time. That is six votes, not a benchmark. I am now steering the archive toward past places, people and group experiences, and away from isolated selfies. The system does not infer identities or emotions, and nothing generated (no caption, no question) is printed. My photos stay on my Mac.

*Hosting note: my Oracle account is suspended, so all processing runs on my Mac. Local Qwen3.5 4B text inference has passed; Gemma image analysis remains unverified. Progress log: [docs/progress.md](https://github.com/milindanand13/n900-memorycam/blob/main/docs/progress.md).*
