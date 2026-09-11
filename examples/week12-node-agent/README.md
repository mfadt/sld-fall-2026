# Week 12 — a coding assistant on your own node

**How to run it:** [`docs/coding-on-your-node.md`](../../docs/coding-on-your-node.md),
Part 3. **Where the numbers come from:**
[`dossiers/node-coding-assistant.md`](../../dossiers/node-coding-assistant.md).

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
python3 nodeagent.py "the test in this directory fails; find the bug, fix it, and prove it passes"
```

The tunnel window stays silent — that is not a hang. Ask for `--help` to see the rest
of the flags; `--cwd` runs the assistant against a directory other than this one, and
`--model` picks a model other than the default `qwen3.5:4b`.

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

Two things to know. The default model is `qwen3.5:4b` on purpose: the bigger
`qwen3-coder:30b-a3b` drives it too (an earlier version of this README said Ollama
could not parse its tool calls; that expired with Ollama 0.33.2), but it takes more
steps for its faster ones and its 18 GB leaves no room for anything else on the node.
And there is no permission prompt — `bash` runs what the model asks for. Run it in a
directory you would not mind losing, or in a scratch clone, until you have watched it
work.

## Why there is no MCP here

Week 12 is the MCP week, and the first version of this did use MCP — a real client, a
real server, wrapping `gh` in tool definitions. It was strictly worse: eight tools
instead of four, a subprocess to manage, 1,108 tokens of overhead on every turn instead
of 896, and the same answers a little slower. `gh` was already installed and already
signed in. The MCP server was a JSON-schema costume on a command-line tool.

That is a result about *this* node, not about MCP. Every tool description is re-read on
every turn, and the node reads at roughly 15–24 tokens a second; GitHub's MCP server
sends about fifty tool schemas, which on the chat profile's 8,192-token window is more
than the window holds. On a machine with room, that trade looks completely different.
Knowing which machine you are on is the skill.
