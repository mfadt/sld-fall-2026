# AI-Assisted Memory Camera

- **GitHub**: [@milindanand13](https://github.com/milindanand13)
- **Repo**: https://github.com/milindanand13/n900-memorycam
- **Device**: Nokia N900 (on loan from the course)
- **Model(s)**: CLIP ViT-B/32 picks the matches (runs on my Mac); Gemma 4 26B and Qwen3.5 4B run locally via Ollama (Qwen text test passed, Gemma image tagging not started); GPT-6.1 Sol and GPT-6 (via OpenAI Codex) and Claude Opus 5.5 and Sonnet 5.5 (via Claude Code) co-wrote the code
- **Status**: working prototype, checked on paper

Memories fade. This camera lets them, on purpose.

A Nokia N900 is my daily camera. Each evening an AI picks one photo from my day, finds a related older one in my Google Photos archive, and prints both as two slips on a thermal printer. The pair is a journaling prompt: the AI chooses the photos, I decide what the connection means.

It is also a party camera, a fun side project for close friends. They open a website I made, upload a photo or write a note, and it comes out of my printer, a bit like a telegram. Nothing is stored forever. Thermal paper fades on its own because of its chemistry, so every print is temporary too.

**What works**
1. N900 capture, then a checked copy to my Mac over home Wi-Fi.
2. The daily pair prints on a Volcora 80 mm thermal printer, only after I am home and after 9pm.
3. Six ways to print, all confirmed on paper: the daily pair (automatic), a command on my Mac, my iPhone (Photos share sheet or camera), the N900 straight to the printer, the N900 through my Mac, and the website for guests and me.
4. Website limits: 500 prints a day, 10 seconds between prints.

**How it picks photos (the open problem)**
1. CLIP turns each photo into numbers, so photos that look alike land close together. It finds the closest match in my Google Photos archive (205 photos I curated). I judged 29 picks by hand: 22 worth printing, 7 skip. Some are still wrong.
2. Does a bigger model do better? I tried two others (a larger CLIP and SigLIP) and judged the matches blind, so I did not know which model made which. They did about the same, so I kept the smallest and fastest.
3. Automatic test: can a model find other photos from the same day and place? About 2 in 3 times on 143 photos, with no clear winner. On 1,444 photos it fell to about 1 in 4 for all three, because a bigger library has more look-alikes.
4. Using date and season as a clue changed only 2 of 40 matches, so it stays off. An "improbable photo" pair was too random, so I dropped it.
5. Does the N900 itself change the pick? I ran 14 scenes I shot on both the N900 and my iPhone through the same code. The N900 did not score lower on average, but switching cameras moved a score by up to ten times the gap that usually decides the day's pick, and the old photo it matched changed in 8 of 14. The camera is part of the machine's taste.

**Next**
1. Check the camera-test matches by eye.
2. Keep the old photo truly old: some matches were only days old.

The system does not infer identities or emotions. Nothing generated is printed. My photos stay on my Mac.

*Hosting note: my Oracle account is suspended, so processing runs on my Mac. Phone photos go through a small private hosted inbox that the Mac collects from. Progress log: [docs/progress.md](https://github.com/milindanand13/n900-memorycam/blob/main/docs/progress.md).*
