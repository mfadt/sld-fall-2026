# Attribution — co-authoring with your model

<!-- INSTRUCTOR REVIEW: this file is course policy. Edit before first invite. -->

Unique to this course, AI use is **mandatory, maximally disclosed, and attributed**.
All coursework is co-authored between you and a specific, named model — and git
already has the grammar for saying so.

## The commit trailer

End every commit message where a model contributed with a `Co-Authored-By:` trailer
naming the model you actually used:

```
Add heartbeat sensor polling loop

Reads the pulse sensor at 10Hz and smooths with a rolling median.

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>
```

Other models, same pattern:

```
Co-Authored-By: GPT-5.2 <noreply@openai.com>
Co-Authored-By: Gemini 3 Pro <noreply@google.com>
Co-Authored-By: Qwen3-Coder (self-hosted) <noreply@localhost>
```

Rules of thumb:

- **Name the model, not the company** — "Claude Opus 4.8", not "Claude" or
  "Anthropic". Model choice is part of your methodology and your grade evaluates it.
- One trailer per model that contributed to that commit. Work you did entirely by
  hand needs no trailer — and saying so honestly also matters.
- Agentic tools (Claude Code, Codex, Cursor) usually add their trailer
  automatically. Check that it's there; add it when you commit by hand.
- GitHub renders co-authors on the commit — your history becomes a legible record
  of the collaboration. The **Project Repository grade (25%) reads this record.**

## Transcripts

Keep your working transcripts (or your tool's session logs). The midterm proposal
and final presentation both expect you to show *how* you directed the model — the
prompts, the corrections, the dead ends. A links-to-transcripts section in your
project README is the cleanest habit.

## In your own repo

Copy this convention into your project repo (this file is MIT-licensed like the
rest of the class repo — take it). Your README should state which model(s)
co-authored the project. This is public recognition, honest methods, and academic
integrity all at once — see the university's academic honesty policy on Canvas.
