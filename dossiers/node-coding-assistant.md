# A coding assistant on the free node — what it costs and what makes it work

**Week 12 preparation · PSAM 5600 B, Fall 2026**

> **Dossier.** This is a development record, kept for the instructor and the models developing the course, with its mistakes and corrections left in place. The student guide distilled from it is [`docs/coding-on-your-node.md`](../docs/coding-on-your-node.md); [`README.md`](README.md) says which of its claims still stand.

> **⚠️ One finding below expired on 2026-09-09; the other did not.**
>
> **§1 has flipped.** `qwen3-coder:30b-a3b` **does** now emit parseable tool calls —
> 4/4 warm, on this same Ollama 0.33.2. That closes `MEASURE[coder-30b-tools]` with the
> opposite answer: the best coder model on the node *can* be an agent, and at 2.6–7 s
> per step it is far faster than the `qwen3.5:4b` this document recommends.
>
> **§2's 8,192 stands, but not for the reason stated here.** 8,192 is not a limit of
> these models — it is a setting, `OLLAMA_CONTEXT_LENGTH=8192`, in the node's Ollama
> systemd unit. The models themselves accept far more (`qwen3-coder:30b` and the
> qwen3.5 family 262,144; `qwen3:8b` 40,960; `qwen2.5-coder:7b` 32,768). So §2's
> arithmetic is correct for this node as configured, and §3's "no MCP" conclusion
> holds *at this setting* — but both are consequences of a knob, and the document
> reads as though they were consequences of the hardware. The knob, and what raising
> it costs in RAM, is the experiment §3 actually poses.
>
> See [`node-delegation.md`](node-delegation.md) §0.

<!--
STATUS: findings from a demo-node run on 2026-09-07/08, not yet a student guide.
The kit is examples/week12-node-agent/. Written in the same spirit as
../docs/self-hosted-ai-kit.md: numbers the node gave us, not numbers from a forum.

Facts still to establish are marked MEASURE[...] and must be closed or documented as
unknowns before any of this is rewritten as student-facing steps.
-->

## The question

Week 11 puts a model on the free Ampere node. Week 12 is *MCP, agentic methods,
advanced modalities*. The obvious question between them:

> **Can the node run a real coding assistant — one that runs commands, edits files,
> and talks to GitHub — rather than a chat window you paste code into?**

Yes. On 2026-09-08 a 195-line assistant driven by `qwen3.5:4b` on the demo node ran a
failing test, read the source, edited it, re-ran the test and confirmed the pass, in
**7 steps and about 170 seconds**. It answered *"what were the last three merged pull
requests in this repository?"* in **2 steps and 77 seconds**.

The interesting part is not that it works. It is what had to be true first.

## 1. Three of the node's models can call tools, and the best one cannot

An assistant needs the model to emit a *tool call* — structured JSON the program can
execute — not prose describing one. Tested against Ollama 0.33.2 on the demo node, with
both the native `/api/chat` and the OpenAI-compatible `/v1/chat/completions` endpoint:

| Model | Emits parseable tool calls? |
|---|---|
| `qwen3.5:4b` | **yes** — right tool chosen 9 / 9 |
| `qwen3.5:9b` | **yes** — 9 / 9, roughly 1.8× the latency |
| `qwen3:8b` | yes |
| `qwen2.5-coder:7b` | no — emits bare JSON that Ollama does not parse |
| `qwen3-coder:30b-a3b-q4_K_M` | **no** |

The last row is the one to sit with. `qwen3-coder:30b-a3b` is the headline of the Week
11 ladder — the biggest model that fits, and the fastest to *write*, because only three
of its thirty billion parameters work per token. It is also a model trained
specifically for agentic tool use. And it cannot be an agent here: it emits its native
`<function=run_bash><parameter=command>` XML into the message body, and Ollama's
`PARSER qwen3-coder` does not convert it, so the program never sees a tool call. This
is upstream and known — [ollama#17276], and [goose#6883] is the same bug arriving in
somebody else's harness.

So the daily driver is a **3.4 GB model**, not the 18 GB one. The lesson for the course
is not "small models are enough"; it is that *capability you cannot reach is capability
you do not have*, and you only find out by running it.

MEASURE[coder-30b-tools]: re-test `qwen3-coder:30b-a3b` when Ollama ships a fix; if it
starts parsing, the whole capability map changes and §3 below is worth re-running.

[ollama#17276]: https://github.com/ollama/ollama/issues/17276
[goose#6883]: https://github.com/block/goose/issues/6883

## 2. The binding constraint is the tool list, not the model

Every tool an assistant offers is described to the model in JSON — name, purpose, every
parameter — and that description is re-sent **on every single turn**. It is rent, not a
purchase. Measured with a realistic agent system prompt on `qwen3.5:4b`:

| Tools offered | Tokens spent before anyone says anything | First-call latency |
|---|---|---|
| 6 (shell, read, write, edit, grep, list) | ~1,500 | 40–63 s |
| 14 (those plus 8 GitHub tools) | ~2,440 | 53–73 s |
| 50 (GitHub's MCP server on its defaults) | **~6,300** | 190 s |

The node's context window is **8,192 tokens**. Fifty tools is 77% of it, spent before
the conversation starts, on descriptions of tools that mostly will not be used.

`qwen3.5:4b` still picked the right tool at fifty, which is more than we expected. But
it had nowhere left to put the actual work.

## 3. So: `gh` through a shell tool, and no MCP

The first version of the assistant used MCP properly — a client, a server subprocess,
GitHub operations wrapped as tool definitions. The second version deleted all of it and
told the model, in prose, to use the `gh` command through the shell tool it already had.

| | With MCP | With `gh` through `bash` |
|---|---|---|
| Tools offered | 8 | **4** |
| Moving parts | client + server subprocess | none |
| Overhead per turn | 1,108 tokens | **896 tokens** |
| *"Is PR 11 merged, and from what branch?"* | 2 steps / 68.8 s | 2 steps / **61.6 s** |

The GitHub MCP server, on this node, was a JSON-schema costume on a command-line tool
that was already installed and already signed in.

**This is a finding about this node, not about MCP.** Somewhere with a 128k window, the
same trade runs the other way: schemas are cheap, and a typed tool the model cannot
misspell beats a shell command it can. Week 12 should teach both halves — build the MCP
version, measure it, and let the measurement decide. The decision is the lesson; the
answer is local.

## 4. What actually made it fast

One task — *"find the three most recently merged pull requests and say in one line each
what they changed"* — run against the class repo after each change to the assistant:

| Version | Steps | Time | Tokens in |
|---|---|---|---|
| First working version | 8 | 206 s | 14,046 |
| plus command cache and repo auto-detect | **12** | **323 s** | **34,346** |
| plus a rewritten `gh` cheat sheet | **2** | **77 s** | **2,446** |

The middle row is a regression, and it is the most useful thing here: a change that is
obviously an improvement made the assistant three times worse, and only running it said
so. Four fixes, in order of what they were worth:

1. **Steer it away from `gh api`.** The model reached for
   `gh api repos/OWNER/NAME/pulls?state=merged&per_page=3`. The unquoted `&` made the
   shell split the command in half, `--jq` became "command not found", and it thrashed
   for nine consecutive steps. Replacing ~180 tokens of instructions — show
   `gh pr list --json`, forbid `gh api`, say to quote arguments containing `&` — turned
   12 steps into 2. **Four times faster and fourteen times cheaper, from one paragraph.**

2. **Work out `owner/name` yourself and hand it over.** `gh` normally infers the
   repository from the git remote, but it cannot when the remote uses an SSH host alias
   (`git@my-alias:owner/name.git`) — and anyone keeping a separate GitHub identity per
   machine uses one. The model spent four turns guessing. Ten lines of URL parsing in
   the harness, and the answer is simply in the first message.

3. **Return files without line numbers.** The assistant's `edit` tool replaces an exact
   passage of text, so the model has to reproduce that passage character for character.
   With line numbers in the margin of what it had just read, `qwen3.5:4b` reliably got
   the indentation wrong and the edit failed. Removing the numbers — and letting `edit`
   fall back to a match that ignores indentation — fixed it outright: the bug-fix task
   went from 9 steps to 7, and the edit now lands on the first attempt.

4. **Cache shell results within a run, and clear the cache on any write.** The model
   re-runs commands to make sure. That is a sensible instinct and, on this node, a
   fifteen-second one. Now the repeat is free and labelled as a repeat.

Not one of those is a better model. Three are harness design and one is a paragraph of
prose. **The node did not get faster; the work got smaller.** That is the same argument
`../docs/self-hosted-ai-kit.md` makes about model choice, one level up.

## 5. Honest limits

- **Tuned against three tasks.** The `gh` cheat sheet is fitted to what this model got
  wrong on those three. A fourth task will find a fifth thing to fix. Say so in class;
  that is what a tuning log looks like.
- **No permission prompt.** `bash` runs whatever the model asks. Fine for a scratch
  clone and a demonstration, not fine as something a student points at their project
  before they have watched it work.
  MEASURE[confirm-prompt]: what a confirmation step costs in patience on a machine this
  slow, and whether students turn it off within the hour.
- **Wall-clock swings 20–30%** depending on whether Ollama's prefix cache is warm. Quote
  **steps and tokens**, which are stable; treat seconds as a range.
- **One user at a time.** The node runs a single model with a single slot. A class of
  twenty pointing assistants at one node is a queue, not a service.
  MEASURE[concurrency]: what two simultaneous assistants actually do to each other.
- **Not tested on `qwen3.5:9b`.** It calls tools correctly (§1) and should be the better
  reasoner, at roughly double the latency.
  MEASURE[9b-agent]: run §4's three tasks on `qwen3.5:9b` and see whether fewer, better
  steps beat more, faster ones. This is the whole ETK trade in one experiment.

## 6. What Week 12 gets from this

The deliverable is not the assistant. It is the table in §4 — a log of changes, each one
measured, including the one that made things worse. A student who can produce that table
for their own project has learned the method the course is actually teaching.

The kit is in [`examples/week12-node-agent/`](../examples/week12-node-agent/).
