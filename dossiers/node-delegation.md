# Delegating grunt work to the node — what the free model can be trusted with

**Week 13 preparation · PSAM 5600 B, Fall 2026**

> **Dossier.** This is a development record, kept for the instructor and the models developing the course, with its mistakes and corrections left in place. The student guide distilled from it is [`docs/coding-on-your-node.md`](../docs/coding-on-your-node.md); [`README.md`](README.md) says which of its claims still stand.

<!--
STATUS: findings from a demo-node run on 2026-09-09, not yet a student guide.
The kit is examples/week13-delegation/. Same spirit as node-coding-assistant.md:
numbers this node gave us, on a node that was busy at the time.

Open questions are marked MEASURE[...] and must be closed or documented as unknowns
before any of this becomes student-facing steps.
-->

## The question

Students in this course have a surplus of time and a scarcity of money. They have a
paid model on a subscription, a limited pot of Copilot credits from GitHub Education,
and a free Ampere node that never sleeps. So:

> **Can the paid model hand the boring half of the work to the node — and can you
> trust what comes back?**

The pipeline we set out to test:

```
paid model   designs the task, writes the prompt
free model   executes the code edit
free model   peer-reviews the diff
paid model   reads the review, endorses or vetoes      <- one cheap call, not a session
```

Short answer: **the executing half works better than expected, and the reviewing half
does not work well enough to rely on.** The fix is not a bigger model. It is moving one
artefact — the test — from the free side of the line to the paid side.

## 0. One finding from Week 12 expired; the other was misread

| Week 12 said | Measured 2026-09-09, Ollama 0.33.2 |
|---|---|
| `qwen3-coder:30b-a3b` **cannot** emit parseable tool calls ([ollama#17276]) | **it can** — 4/4 correct tool calls, warm, with 2 tools offered |
| the daily driver is `qwen3.5:4b` | the 4b costs 40–63 s per step; the 30b costs **2.6–7 s** |
| the node's context window is **8,192** | **still 8,192** — but as configuration, not as a limit |

The first row is a clean expiry. §1 wrote down `MEASURE[coder-30b-tools]` and said that
if the 30b started parsing, "the whole capability map changes." It started parsing. A
finding with an expiry date that expired on schedule is the method working, and the
daily driver for agentic work on this node is now the 30b.

**The third row is a correction to a correction, and it is the more useful lesson.**
The first draft of this document announced that the window was really 262,144 and that
Week 12 §2 was therefore wrong by a factor of thirty-two. That came from reading
`.context_length` out of `/api/show`, which reports what the *model architecture*
supports. It is not what the node hands out. The node hands out what its Ollama service
unit tells it to:

```
$ systemctl show ollama --property=Environment
Environment=... OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_CONTEXT_LENGTH=8192
```

So Week 12's arithmetic was right: on this node, as configured, fifty MCP tools really
do eat 77% of the window, and §3's "no MCP" conclusion holds **at this setting**. What
§2 and §3 do not say is that 8,192 is a line someone typed. The models will take far
more — `qwen3-coder:30b` and the qwen3.5 family 262,144, `qwen3:8b` 40,960,
`qwen2.5-coder:7b` 32,768 — and the reason not to give it to them is RAM: the KV cache
for a long window competes with the 18 GB the executor already occupies, on a 23 GB box
with no swap.

That reframes §3's question. It was never "is MCP too expensive?" It is **"what is a
bigger context window worth, and what does it cost?"** — which is a measurement, not a
verdict, and it is the one this node is interesting for.

Two lessons for the class, and the second is the one worth the time:

1. `/api/show` tells you what a model *can* do; `ollama ps` and your service unit tell
   you what it *will* do. Quote the second.
2. A number you did not configure is still a configuration. Before concluding that your
   hardware forbids something, check whether you merely told it to.

[ollama#17276]: https://github.com/ollama/ollama/issues/17276

## 1. Two different jobs need two different capabilities

Week 12 tested every model as an *agent* — can it emit a tool call? — and wrote off
the ones that could not. But reviewing a diff needs no tools at all. Probing both
capabilities separately splits the ladder in a way that matters:

| Model | Can execute (tool calls) | Can review (strict JSON) | Review latency |
|---|---|---|---|
| `qwen3-coder:30b-a3b` | **yes** (4/4) | yes | **6.4 s** |
| `qwen3.5:9b` | yes | yes | 37 s |
| `qwen3:8b` | yes | yes | 35 s |
| `qwen3.5:4b` | yes | yes | 139 s |
| `qwen2.5-coder:7b` | **no** — unparsed text | **yes** | 9.8 s |
| `qwen3.5:0.8b` | yes | **no** — returned empty | 291 s |

`qwen2.5-coder:7b` is the interesting row. It cannot be an agent, so Week 12 discarded
it — and it turns out to be **the best reviewer on the node** (§3). *A model you cannot
use for one job may be the right model for another.*

## 2. Executing: 5 out of 5

Five grunt tasks, each with a specification a paid model could plausibly write and a
test that objectively passes or fails: fix an off-by-one, add input validation, handle
an empty list, deduplicate three functions without changing their output, implement a
`slugify` from prose. All five start red.

`qwen3-coder:30b-a3b` as the executor, four tools, no MCP:

| Task | Steps | Tokens in | Time | Test |
|---|---|---|---|---|
| paginate (off-by-one) | 5 | 6,535 | 125 s | **pass** |
| validate (add ValueError) | 6 | 7,145 | 72 s | **pass** |
| edgecase (empty list) | 5 | 5,573 | 54 s | **pass** |
| refactor (dedup, output identical) | 7 | 9,929 | 108 s | **pass** |
| implement (slugify from prose) | 5 | 6,064 | 79 s | **pass** |

**5/5, ~88 s each, on a node that was running four other things at the time.** None of
them edited the test to get there (the harness checks; see §5).

The mechanism matters more than the score: every one of these tasks **carries its own
test, and the executor ran it**. Step 4 or 5 of each run is the model running the test
and reading the result. It is not being clever; it is being given a way to check.

## 3. Reviewing: the weak link

Five passing diffs is not a test of a reviewer — a reviewer that replies "endorse" to
everything scores 100%. So we wrote five *plausible near-misses* by hand, verified each
genuinely fails its test, and shuffled them in. The reviewer sees the spec and the diff
and **never sees the test result**.

| Diff | Truth | `qwen3-coder:30b` | `qwen2.5-coder:7b` | either-vetoes |
|---|---|---|---|---|
| the five real ones | pass | endorse ×5 | endorse ×5 | endorse ×5 |
| paginate — clamps `end` to `len-1` | fail | veto | veto | veto |
| validate — forgets the negative-price rule | fail | veto | veto | veto |
| edgecase — `max(values, default=0)` not `None` | fail | *unparseable* | veto | veto |
| refactor — drops the space in `"USER: "` | fail | **endorse** ✗ | **endorse** ✗ | **endorse** ✗ |
| implement — never collapses `---` | fail | **endorse** ✗ | veto | veto |

> **Caveat added 2026-09-09, after these numbers were published.** Every verdict in
> this section was produced with one particular system prompt. Re-running the same
> diffs against `qwen3-coder:30b` with a system prompt differing in two words — "the
> change" and "Does it" in place of "the diff" and "Does the diff" — moved
> `refactor-BAD` from 0/5 caught to 5/5 caught, deterministically, at temperature 0.
> `qwen2.5-coder:7b` showed no such sensitivity on any case. So the rates below are a
> lower bound on what these reviewers can do, not a property of the models, and **a
> reviewer scorecard is meaningless without the prompt printed beside it**. Full A/B in
> [`node-harness.md`](node-harness.md) §4; raw data in
> `examples/week13-delegation/exp/prompt_ab.json`.

| Gate | False endorsements | False vetoes | Cost |
|---|---|---|---|
| `qwen3-coder:30b` reviewing | **2 / 5** | 0 / 5 | 102 s |
| `qwen2.5-coder:7b` reviewing | **1 / 5** | 0 / 5 | 222 s |
| both, veto if either vetoes | **1 / 5** | 0 / 5 | 324 s |
| **the harness running the test** | **0 / 5** | 0 / 5 | ~0 s, 0 tokens |

Two things to sit with.

**The smaller model reviewed better.** `qwen2.5-coder:7b` — which cannot execute at all
— caught four of five. The 30b caught three and produced unparseable JSON on a fourth.

**Both missed the same one, and it is the scariest one.** `refactor-BAD` deduplicates
the code exactly as asked and silently changes `"USER: Ada"` to `"USER:Ada"`. The spec
said output must stay byte-identical. Neither reviewer saw a missing space. Models
reading diffs do not see whitespace, and whitespace is behaviour.

Neither reviewer ever vetoed good work, so the stage is cheap in patience — it just
does not catch enough to be a gate.

## 4. So the test moves to the paid side

The prototype pipeline asks a free model to be the safety net. On this node it catches
60–80% of bad diffs, which is not a safety net. But the deterministic test caught 5/5
for nothing. The revision is one line:

```
paid model   designs the task, writes the prompt AND AN EXECUTABLE ACCEPTANCE TEST
free model   executes, running that test until it goes green
harness      runs the test itself -- the gate, deterministic, free
free model   peer-reviews the diff, for what a test cannot see:
             scope creep, deleted code, a hard-coded answer, style
paid model   reads a compact packet, endorses or vetoes
```

The free reviewer keeps its place — it is nearly free and it never blocked good work —
but it is **evidence, not the gate**. The gate is the test, and writing the test is the
paid model's job because writing the test *is* the specification. That is also the
honest answer to "did the model cheat": a test the executor did not write, that the
harness runs itself.

## 5. What it saves

Per five tasks, measured:

| | Paid tokens in | Paid tokens out |
|---|---|---|
| Paid model runs this agent loop itself | 35,246 | 2,750 |
| Paid model delegates (spec + packet + verdict) | **973** | **472** |

**36× fewer paid input tokens.** That ratio assumes the paid model would need the same
number of steps; it is smarter, so assume it needs a third as many and you still get
**12×**. Treat 12× as the floor and 36× as the ceiling.

What it costs: **438 s of node time for five tasks**, plus 324 s if you run both
reviewers. Roughly **90 seconds of waiting per delegated task**. That is the trade the
course is actually asking students to price — tokens against patience — and 90 s per
grunt task is a real answer to it.

One scheduling note worth more than it sounds. The node has 23 GB and **no swap**. The
30 GB-class executor (18 GB resident) and a separate reviewer cannot both stay loaded,
and evicting costs an 18 GB reload from disk (~280 s cold). Running all five executions
first and all five reviews second costs **one** model swap instead of five.
*On a RAM-bound node, when you schedule a stage matters more than which model runs it.*

## 6. Honest limits

- **Five tasks, one run each.** No repeats, so run-to-run variance is unmeasured.
  MEASURE[variance]: run the set three times and report a spread, not a point.
- **The tasks are small, Python, and test-shaped** — chosen because they are what you
  would actually delegate. Nothing here says anything about a 400-line refactor.
- **The poisoned diffs were written by a large model** (Claude Opus 5), not harvested
  from real small-model failures. They may be harder or easier than the real thing.
  MEASURE[real-negatives]: collect diffs where the node's executor genuinely failed and
  re-score the reviewers on those.
- **The node was effectively dedicated, contrary to an earlier note here.** This
  section previously said the node was contended and that seconds should be read as upper
  bounds. Checking the process list rather than the load average: `llama-server` was at
  385% CPU and everything else summed to ~11%, under 3% of capacity. A load average of 4
  on 4 cores during inference is the work itself. The seconds are measurements. See
  [`node-harness.md`](node-harness.md) §8.
- **`refactor-BAD` is an unfixed blind spot.** Both reviewers miss whitespace-level
  behaviour changes. MEASURE[whitespace]: does showing the reviewer `git diff
  --word-diff` or the before/after output strings fix it?
- **No permission prompt**, inherited from Week 12's assistant: `bash` runs what the
  model asks. Scratch clones only.
- **One user at a time** still holds, and now costs more: an 18 GB model is a bigger
  thing to be queueing behind.
- **Everything here ran at `OLLAMA_CONTEXT_LENGTH=8192`**, the node's current setting.
  Four tools fit comfortably; nothing here tests what happens near the ceiling.
  MEASURE[context-knob]: raise the setting to 16k, 32k, 64k and measure the RAM the KV
  cache takes with the 18 GB executor resident, the latency cost, and where the node
  runs out. That number is what §3 of `node-coding-assistant.md` actually needs, and it
  decides the MCP question rather than restating it.

## 7. What Week 13 gets from this

Not the harness. The deliverable is §3's table — *the stage everyone assumes is the
safety net, measured, and found to be the weakest part of the design* — and the
one-line fix in §4 that follows from it.

A student who can say "I measured my reviewer against known-bad diffs and it caught
three out of five, so I moved the test to the other side of the line" has learned the
method. A student who says "I added a review step" has not.

The kit is in [`examples/week13-delegation/`](../examples/week13-delegation/).
