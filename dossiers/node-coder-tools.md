# Tuning an Ollama CLI coder tool for the free node

**Week 13 companion · PSAM 5600 B, Fall 2026**

> **Dossier.** This is a development record, kept for the instructor and the models developing the course, with its mistakes and corrections left in place. The student guide distilled from it is [`docs/coding-on-your-node.md`](../docs/coding-on-your-node.md); [`README.md`](README.md) says which of its claims still stand.

<!--
STATUS: measurements from the demo node, 2026-09-11. Three of the eighteen tools behind
`ollama launch` were run end to end against `gemma4:e4b` at a 65,536-token window on the
24 GB free Ampere shape. Numbers here are ops measurements read off the node, not the
week13 benchmark suite, and are dated in place.

Node settings this document assumes are already applied: node-harness.md §2.1.
Open questions are marked MEASURE[...] and must be closed before any claim rests on them.
-->

> **Read `node-harness.md` §2.1 first.** Everything here assumes the coder profile is
> already in the service drop-in: swap, a q8_0 KV cache with flash attention, a 65,536
> window, and `OLLAMA_KEEP_ALIVE=-1`. Without those the node OOM-kills itself and none of
> the numbers below are reachable.

## 1. There are eighteen of them, and they are not the same tool

Typing `ollama` opens a menu; `ollama launch <name>` goes straight to one. The list on
2026-09-11:

```
claude  chatgpt  hermes  openclaw  opencode  codex  hermes-desktop  copilot
omp  droid  dsh  kimi  muse  pi  pool  cline  qwen  vscode
```

It is tempting to assume one node configuration serves all of them. It does not. Each tool
decides for itself how big it thinks the context window is, how many tokens of system
prompt and tool schema it sends before you type anything, and how long it will wait for a
reply. On a machine that reads about 15 tokens a second, those three choices are the whole
story.

Three were measured: **OpenCode**, **Hermes**, **Claude Code**. Each is wired differently:

| Tool | How `ollama launch` configures it | Its context knob |
|---|---|---|
| Hermes | writes `~/.hermes/config.yaml` (`providers.ollama-launch`) | `model.context_length` |
| Claude Code | environment, per invocation; `~/.claude/settings.json` untouched | `CLAUDE_CODE_MAX_CONTEXT_TOKENS` |
| OpenCode | `OPENCODE_CONFIG_CONTENT` (inline JSON) | — (took the served window as-is) |

## 2. The measurements

All three answered correctly. All three are usable. The entire cost is front-loaded.

| Tool | Fixed overhead | First turn | Warm turn |
|---|---|---|---|
| **OpenCode** | 6,704 tokens | ~6 min (one timeout, one retry) | **2.1–2.5 s** |
| **Hermes** | 12,644 tokens | 14 m 39 s (no retries — it waits) | **4.1 s** |
| **Claude Code** | ~19,750 tokens | ~28–36 min (four to five timeouts) | **3.5–4.4 s** |

Warm turns, measured 2026-09-11 as three consecutive turns per tool with nothing
interleaved:

```
opencode   6,745 tok / 6,719 cached / 2.546 s     claude  19,751 tok / 19,727 cached / 4.36 s
opencode   6,767 tok / 6,747 cached / 2.145 s     claude  19,771 tok / 19,753 cached / 3.49 s
opencode   6,789 tok / 6,769 cached / 2.113 s     claude  19,791 tok / 19,773 cached / 3.51 s
```

**Fixed overhead is the number that matters**, and it predicts everything else. Divide it
by the node's ~15 tok/s prefill and you have the cold start. A warm turn only re-evaluates
the handful of tokens you actually typed — 18 to 26 of them above — so once warm, every
tool converges to roughly the same few seconds regardless of how big its prompt is.

## 3. Three ways a coder tool breaks here, and which tool has which

### 3.1 The client believes a context window the server never honours

`node-harness.md` §2.2 documents this for Hermes: it read 262,144 from `/api/show`, sent
`num_ctx` to the `/v1` endpoint which silently drops it, and the server went on serving
8,192. Claude Code makes the same class of mistake from the other direction — it does not
recognise `gemma4:e4b` at all, and says so:

```
"gemma4:e4b" isn't described by this version's model catalog ... auto-compact keeps this
session within 200k tokens (the context window it assumes) ... or set
CLAUDE_CODE_MAX_CONTEXT_TOKENS to its real window
```

Two different tools, two different wrong numbers — 262,144 and 200,000 — against a server
giving 65,536. **Assume every tool is wrong about your window until you have set it
explicitly, and set it on both sides.** OpenCode was the exception: it took the served
window without argument.

### 3.2 Auxiliary calls invalidate the prompt cache

Both Claude Code and OpenCode issue a small call before the real one — Claude Code 744
tokens for `generate_session_title`, OpenCode 561. On a sliding-window model that short
prefix can invalidate the checkpoint the main prompt needed:

```
forcing full prompt re-processing due to lack of cache data
(likely due to SWA or hybrid/recurrent memory)
erased invalidated context checkpoint (pos_min = 0, pos_max = 739, n_swa = 512)
```

The main prompt then restarts from zero. Hermes sends one request per turn and never
triggers this.

**The obvious fix is a trap.** Pointing the small-model slot at something tiny —
`ANTHROPIC_DEFAULT_HAIKU_MODEL=qwen3.5:0.8b` — looks like the right move and is the worst
available. `OLLAMA_MAX_LOADED_MODELS=1` means a second model *evicts the first*: every
title generation would unload `gemma4:e4b` and reload it afterwards, converting a 3-second
turn into minutes. `ollama launch` maps Sonnet, Opus and Haiku to the one model you chose.
Leave it that way.

### 3.3 The tool's own timeout is shorter than the cold start

This is the failure with no precedent in `node-harness.md`, and it is the one that will
waste an afternoon.

```
[GIN] 500 | 5m0s  | POST "/v1/chat/completions"    <- OpenCode gave up
[GIN] 500 | 5m59s | POST "/v1/messages?beta=true"  <- Claude Code gave up
srv stop: cancel task, id_task = 818
```

The `cancel` arrives *after* the 500: the client hung up and Ollama abandoned the work.
These are client-side timeouts — OpenCode 5 minutes, Claude Code about 6 — and on this node
they are shorter than the first prompt evaluation. **The first request therefore always
fails.** Hermes has no such timeout, which is why it waits out its full 14 m 39 s instead.

What saves it is that each aborted attempt leaves its progress in the cache, so the retry
resumes rather than restarting. Claude Code climbing 19,732 tokens through five six-minute
windows:

```
task  9 | cached      0 ->  6,144   (500 @ 5m59s)
task 15 | cached  8,192 -> 10,240   (500 @ 6m0s)
task 19 | cached 12,288 -> 14,336   (500 @ 6m0s)
task 23 | cached 16,384 -> 17,684   (500 @ 6m0s)
task 27 | cached 19,728             (200 — answered)
```

About 4,000 tokens per window. **The tool is not failing and recovering; it is paging
itself in through its own timeouts.** If you see repeated 500s on a first run, that is what
is happening — leave it alone and let it climb.

## 4. Two corrections to things that look true and are not

**Interleaving tools does not evict them.** llama.cpp keeps up to 32 context checkpoints,
so more than one tool's prefix survives at once. Claude Code's prefix came back intact
after three OpenCode turns ran in between (`cached n_tokens = 19727`). An earlier reading
of this work claimed only one tool could stay warm; that was wrong.

**A slow first turn does not mean the tool is unusable.** Claude Code's first turns cost
28 and 36 minutes and its warm turns cost 3.5 seconds. Judging any of these tools on a cold
start gets the answer backwards — which is the same lesson `node-harness.md` §3.2 records,
arriving a second time.

## 5. Your node will go cold on its own

`OLLAMA_KEEP_ALIVE=-1` survives idleness. It does not survive a service restart, and
Ubuntu restarts services without asking:

```
06:57:56 unattended-upgrade: Writing dpkg log ...     (python3.12 security update)
06:58:17 systemd[1]: Stopping ollama.service ...
06:58:17 systemd[1]: ollama.service: Deactivated successfully.
06:58:17 systemd[1]: Started ollama.service - Ollama Service.
```

No OOM, nothing wrong — just automatic security updates. The model unloaded and the cache
went with it, so the next person to use the node paid a full cold start: six minutes for
OpenCode, half an hour for Claude Code. **Plan for your node to be cold every morning**, or
pre-warm it after upgrades run. `examples/coder-tools/coder-node.sh warm` does the latter.

MEASURE[upgrade-window]: whether the restart is the package hook or `needrestart`, and
whether pinning `ollama` out of unattended-upgrades avoids it without missing security
patches.

## 6. What to actually do

1. Apply the coder profile from `node-harness.md` §2.1 — or run
   `examples/coder-tools/coder-node.sh apply`.
2. Pick the tool by its fixed overhead, not its reputation. **OpenCode is the cheapest of
   the three by a wide margin** and the fastest warm.
3. Set the context window on the client side too, and expect the tool to be wrong about it.
4. Warm the tool before you need it, and do not interrupt the first run when it 500s.
5. Warm it again after your node reboots or upgrades.

MEASURE[coder-tools-remaining]: fifteen of the eighteen integrations are unmeasured. The
cheap first pass is fixed overhead alone — start a turn, read `task.n_tokens` off the
server log, divide by 15 tok/s. That predicts the cold start without waiting for it.

MEASURE[non-swa-model]: every measurement here is against `gemma4:e4b`, a sliding-window
model, and the invalidation lines name `n_swa`. A run against a non-SWA model of similar
size would separate "coder tools thrash the cache" from "Gemma thrashes the cache under
coder tools" — which changes the advice from *avoid these tools* to *avoid this pairing*.

MEASURE[tool-quality]: every tool here was asked for one word and gave the right one. That
is a liveness check, not a competence check. Whether an 8B model drives these tools well
enough to be worth the warm-up is a different measurement, and this document does not make
it.
