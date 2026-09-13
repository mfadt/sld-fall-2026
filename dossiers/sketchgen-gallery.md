# sketchgen — a gallery that generates itself

**Design note · PSAM 5600 B, Fall 2026 · written 2026-09-13**

<!--
STATUS: SPEC. Nothing here has been built. Every number is either carried from
dossiers/node-16x96-first-day.md (measured) or marked MEASURE[...] (not).

Conventions:
  MEASURE[...]  a number we will not guess.
  DECIDE[...]   a fork where both branches are defensible and the choice is the
                instructor's, not the implementer's.
-->

A web UI on nodemax that takes a creative prompt, delegates the work to the local model,
gates the result on whether it actually runs, publishes it to a gallery with its own
provenance attached, and does this unattended on a schedule. Two like counts per entry —
one from humans, one from agents — because the gap between them is the most interesting
thing the system can produce.

This note is about what the measurements from 2026-09-13 permit. Three of them constrain
the design more than any preference does.

## 1. What is already measured, and what it forces

**One inference slot.** `OLLAMA_NUM_PARALLEL=1`. Two concurrent sessions do not queue
politely — decode collapsed to 3.67–4.22 tok/s against 33.5 idle, roughly 9× for both
parties (`node-16x96-first-day.md` §6). **Every job must serialise.** A job queue is not an
architectural nicety here, it is the only way the thing works at all.
MEASURE[parallel-at-96gb]: whether `NUM_PARALLEL=2` is now affordable — a 20 GB model plus
two 32k KV caches — and what it does to per-job latency.

**An agent cannot hold a daemon.** Both of the agent's attempts to run a web server for its
own testing died with the bash call that started them, session leadership and localhost
binding notwithstanding (§7). The worker must be a **systemd user service**, not something a
model spawns. `Linger=yes` is already set on this node, so a user service survives logout.

**Two species of bug, and only one is reachable by reading.** The 30B found a missing
`<script>` tag by reasoning about the source, with no console access. It did not find
`audioInput.start()` sitting in `setup()` with no user gesture, because that code is correct
in isolation and the evidence exists only in a suspended AudioContext at runtime. **The gate
must observe the running page, not the source**, or it inherits exactly this blind spot.

**The test is the gate, and model review is a footnote.** `node-delegation.md` measured a
free model endorsing 1 in 5 broken diffs and doing so *stably* — agreeing with itself five
times out of five. `delegate.py` is built on that finding and requires a human-written
`--test`. A generative sketch has no such test, which is the hole this system has to fill.

## 2. The pipeline, one job

```
prompt
  │
  ├─ PLAN      paid model: brief, constraints, success criteria     (laptop or node — §6)
  │
  ├─ EXECUTE   nodemax writes sketch.js / index.html                (qwen3-coder:30b-a3b)
  │
  ├─ GATE      headless browser, deterministic, no model involved   (§3)
  │              ├── console errors / uncaught exceptions  → fail
  │              ├── canvas never changes between frames   → fail
  │              └── screenshot + short capture            → artefact
  │
  ├─ REPAIR    gate output fed back to nodemax, bounded retries
  │              (paid model enters only after N local attempts fail)
  │
  ├─ REVIEW    paid model reads the screenshot: is this what was asked for?
  │
  └─ PUBLISH   gallery entry + provenance metadata                  (§5)
```

Failures are entries too, marked as such. A gallery that only shows successes is not a
record of anything; §7 of the first-day dossier exists because a failure was kept.

## 3. The gate is the whole design

Everything else is plumbing. Playwright, headless chromium, one page load per attempt:

1. **Console and exception capture.** Any uncaught exception or `console.error` fails the
   job. This catches the missing-library class — the bug the model *can* also find, so the
   gate mostly agrees with it here.
2. **Liveness by frame differencing.** Screenshot the canvas, wait ~2 s, screenshot again.
   **Identical frames fail the job.** This is the check that matters, and it comes straight
   from today: the AudioContext bug throws *nothing*. A console-error gate alone passes a
   sketch that renders a constant background forever. Frame-diff catches "running correctly
   on silence" and nothing else in this pipeline does.
3. **Interaction probe.** Synthesise a click and a drag, then frame-diff again. The sketch
   under test had working `mousePressed`/`mouseDragged` behind a dead draw loop; a gate that
   only watches the idle canvas cannot tell those apart.
4. **Artefacts.** One PNG for the gallery, one short capture for the entry, the console log
   for the record.

MEASURE[playwright-arm64]: chromium on `aarch64` under Playwright, install size against the
32 GB free, and cold-launch time per job.
MEASURE[gate-false-negatives]: a deliberately static-but-correct sketch will fail (2) — how
often is that a real design, and does it need an opt-out flag in the brief?

**Audio is the awkward case.** A mic-driven sketch in headless chromium has no microphone.
Playwright can supply a fake device (`--use-fake-device-for-media-stream`) with a WAV, which
makes the gate deterministic *and* exercises the audio path — but it means the gate is
testing against a signal the gallery viewer will not have.
DECIDE[audio-policy]: fake-device in the gate, or disallow mic sketches in unattended jobs.

## 4. Components

| | what | why this and not something else |
|---|---|---|
| queue | SQLite, one table | stdlib, already on the node, survives restarts, trivially inspectable |
| worker | systemd **user** service, one job at a time | `Linger=yes`; and §1 — an agent-spawned process dies |
| gate | Playwright + chromium, invoked per attempt | §3 |
| web UI | one Python process, SSE for the live transcript | stdlib `http.server` is enough for a tunnelled single-user UI; no framework is installed and none is needed |
| gallery | generated static pages + the SQLite row | a gallery that is files survives the node being shrunk on 10/1 |
| scheduler | systemd timer, or `crontab` | both present |

Reached over the existing SSH tunnel (`preview` already does this on 8080), bound to
`127.0.0.1`. **Nothing about this system should listen on `0.0.0.0`** — the node's security
list permits only 22 today, and that is one rule away from not being true. Open WebUI on
3000 and the agent's own server both bound `0.0.0.0`; do not copy them.

## 5. The two like counts — the actual research idea

This is the part worth building the rest to get to.

A human like is a human like. An **agent like** is a structured review produced by a model
reading a harness: the screenshot, the brief, the source, the gate report. It returns a
verdict and a critique against fixed criteria.

The temptation is to treat agent likes as a quality signal. **The measurements say do not.**
A free model endorsed 1 in 5 broken diffs, stably. Whatever the agent like-count measures,
it is not correctness, and probably not taste.

So invert it: **the divergence is the dataset.** Sketches humans like and agents do not,
and the reverse, are a direct read on where machine judgment and human judgment part company
on generative visual work — which is close to the thing this course is actually about. Record
which model produced each agent verdict, because "agents" is not one opinion; a 30B coder and
a vision model will disagree, and that disagreement is more data.

Design consequences:
- Agent verdicts are **never** hidden from humans, and never aggregated into one score with
  them. Two columns, always separate.
- Every agent verdict stores its model id, prompt version, and the artefacts it saw. A
  verdict without provenance is unusable a month later.
- MEASURE[agent-human-correlation]: the first real question this system can answer.
- The reviewing agent needs to *see*. `qwen3-coder` has no vision; `gemma4:e4b` is on the box
  and described a photo correctly in 76 s (`self-hosted-ai-kit.md` §6). That is the local
  reviewer. MEASURE[e4b-as-critic].

## 6. Credentials — the hardest problem, and it is not technical

"The user connects their paid model account" and "the work runs unattended" are in direct
tension, and the tension is not solvable by being clever.

**Unattended means a stored credential.** A scheduled job at 03:00 cannot prompt anyone. So
either a paid-model API key lives on the node, or the paid model is not in the unattended
path.

DECIDE[credential-model] — two honest branches:

**A. Key on the node.** Full autonomy. The key lives in a file readable only by the worker
service, never passed to the web UI process, never rendered, never logged, never in the
SQLite row. The UI can *start* jobs that use it and can never *read* it. This is
conventional, and it is also asking students to put a billable credential on an
internet-facing VM they set up three weeks into learning Linux. For the demo tenancy that is
a considered risk. **As a student instruction it needs a much harder look**, and the
no-personal-data rule in `CLAUDE.md` is the nearest existing norm to lean on.

**B. Paid model stays on the laptop.** The node hosts queue, worker, gate and gallery. The
laptop's existing Claude Code session polls the queue and claims the plan/review steps. **No
key ever reaches the node.** Unattended still works for everything local — nodemax can
generate, gate, repair and publish all night — and jobs needing paid judgment simply wait in
a `needs-review` state until the laptop reconnects.

**B is the better default**, and it costs less than it appears: the gate is deterministic and
does not need a paid model, so the overnight pipeline is unaffected. Only *review* blocks,
and review is the footnote (§1). A is the opt-in for someone who has read what it means.

## 7. Metadata and attribution

Course policy (`ATTRIBUTION.md`) already requires naming the specific model that
co-authored work. This system can do it automatically and completely, which is a better
argument for it than the gallery is.

Every entry carries: the prompt; planner / executor / reviewer model ids and versions; retry
count and what each gate run said; prompt-eval and generation token counts, wall time, and
the node shape it ran on (`VM.Standard.A1.Flex 16/96` — which will not be true after ~10/1);
gate verdicts including the liveness result; and the submitting **GitHub username only**.

No emails, no real names, no IP or `sslip.io` hostnames — the repo's no-personal-data rule
applies to a public gallery at least as strongly as it does to the repo.

MEASURE[cost-per-sketch]: tokens and wall time per published entry, which turns
`cost.py`'s hourly rate into a per-artwork figure. That number is the whole Plan B argument
made concrete, and no one has it yet.

## 8. What "unattended" can actually mean here

Arithmetic from §1, and it is sobering.

One agent turn on an 8k-token prompt costs 127–177 s of prefill before a token is generated.
The live sketch session ran over an hour across many turns and still shipped a broken sketch.
With a gate and bounded repair, a realistic job is **MEASURE[job-wall-time]**, plausibly
20–60 minutes.

Serialised on one slot, that is **roughly 20–60 sketches a day at the absolute ceiling**, and
fewer in practice. That is not a limitation to design around — it is a perfectly good
gallery. But it means:

- the scheduler is a slow drip, not a farm;
- a job list should be *curated*, since the queue is the scarce resource;
- and anything claiming "generate a thousand sketches" is not describing this machine.

## 9. Risks

- **The shape is temporary.** 16/96 is trial credit; the tenancy's trial ends about 10/1.
  A system whose throughput assumes 16 cores needs a documented behaviour at 4/24 — probably
  "queue depth grows, nothing breaks." Build it so shrinking is boring.
- **Unattended publication.** A pipeline that publishes without a human in the loop will
  eventually publish something unintended. The gate checks that a sketch *runs*, not what it
  depicts. DECIDE[publication-gate]: auto-publish with takedown, or hold in a review queue.
  For a course gallery with the instructor's name on it, the second.
- **Disk.** Screenshots and captures accumulate against 32 GB free with 72 GB already in
  models. Retention policy from day one, not after it fills.
- **The gate becomes the aesthetic.** If "the canvas must change every 2 s" is the bar, the
  system will produce sketches that move. That is a real selection pressure on the gallery and
  should be written down, not discovered later.

## 10. Build order

Each step is useful alone, which matters because the trial clock is running.

1. **The gate, standalone.** `sketch-gate.sh <dir>` → exit code + PNG + console log. Useful
   immediately: it would have caught both of today's bugs, and it makes `delegate.py --test`
   work for sketches with no other change.
2. **Queue + worker as a systemd user service**, driving the existing `delegate.py` with the
   gate as its test. Still no web UI; `sqlite3` on the command line is a fine interface.
3. **Gallery as generated static files**, published by the worker. Survives everything.
4. **Web UI**: job creation, live transcript over SSE, progress, gallery view.
5. **Agent reviews and the second like count.** Last, because it is the research and it needs
   everything above to produce data worth having.

Stopping after 1 and 2 already leaves the course better off than it is today.

## 11. Open questions

- MEASURE[playwright-arm64], MEASURE[gate-false-negatives], MEASURE[parallel-at-96gb],
  MEASURE[job-wall-time], MEASURE[cost-per-sketch], MEASURE[agent-human-correlation],
  MEASURE[e4b-as-critic]
- DECIDE[credential-model] — §6, and it gates everything unattended
- DECIDE[audio-policy] — §3
- DECIDE[publication-gate] — §9
- Does this live in the course repo, the instructor's repo, or a student's? It is a
  substantial piece of software and `CLAUDE.md` is clear that project code does not belong in
  the class repo. Probably its own repo, linked from `projects/`.
