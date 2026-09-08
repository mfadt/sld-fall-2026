# Week 12 — a coding assistant on your own node (experimental)

**Status: proven on the demo node, not yet a student guide.** The findings behind it,
including the numbers quoted below, are in
[`docs/node-coding-assistant.md`](../../docs/node-coding-assistant.md).

`nodeagent.py` is a coding assistant in 195 lines of standard-library Python. It runs
on your laptop; the model runs on the free Ampere node from Week 11. It has four tools
— `bash`, `read`, `write`, `edit` — and it reaches GitHub the way you would, by running
`gh` through the shell tool.

| File | What it is |
|---|---|
| `nodeagent.py` | The whole assistant: agent loop, four tools, telemetry. No dependencies. |

## Running it

Week 11 leaves Ollama listening on the node's `127.0.0.1:11434`, which is not open to
the internet on purpose. Bring it to your laptop through the SSH tunnel you already
know, then point the assistant at it:

```bash
ssh -f -N -L 11434:127.0.0.1:11434 mynode
```

```bash
python3 nodeagent.py --model qwen3.5:4b "the test in this directory fails; find the bug, fix it, and prove it passes"
```

The tunnel window stays silent — that is not a hang. Ask for `--help` to see the rest
of the flags; `--cwd` runs the assistant against a directory other than this one.

You need `gh` installed and signed in (`gh auth status`) only for the GitHub questions.

## What to expect

Slow and honest. Every step prints what it cost:

```
[step 1]   7.4s  in 1022 tok  out 65 tok
  -> bash({"command": "python test_wordcount.py"})
     FAIL: expected 9 words, got 8
```

On the demo node, `qwen3.5:4b` fixed a real one-line bug — run the test, read the
source, edit, re-run, confirm — in **7 steps and about 170 seconds**, and answered
"what were the last three merged pull requests?" in **2 steps and 77 seconds**.

Two things it will not do. It will not run on `qwen3-coder:30b-a3b`, the biggest and
best model on the node: Ollama cannot parse that model's tool-call format, so the
assistant never sees a tool call ([ollama#17276]). And it has no permission prompt —
`bash` runs what the model asks for. Run it in a directory you would not mind losing,
or in a scratch clone, until you have watched it work.

[ollama#17276]: https://github.com/ollama/ollama/issues/17276

## Why there is no MCP here

Week 12 is the MCP week, and the first version of this did use MCP — a real client, a
real server, wrapping `gh` in tool definitions. It was strictly worse: eight tools
instead of four, a subprocess to manage, 1,108 tokens of overhead on every turn instead
of 896, and the same answers a little slower. `gh` was already installed and already
signed in. The MCP server was a JSON-schema costume on a command-line tool.

That is a result about *this* node, not about MCP. The node's context window is 8,192
tokens; GitHub's MCP server offers about fifty tools, whose schemas alone measure
**6,300 tokens — 77% of the window before anyone says anything**. On a machine with
room, that trade looks completely different. Knowing which machine you are on is the
skill.
