# sketchgen — a gallery that generates itself

**Design note · PSAM 5600 B, Fall 2026 · written 2026-09-13, revised 2026-09-13**

<!--
STATUS: SPEC. Nothing here has been built. Every number is either carried from
dossiers/node-16x96-first-day.md (measured), checked on the node on 2026-09-13
(marked "checked"), or marked MEASURE[...] (not).

Revision 1, same day: after review. The gate is now written per job by the planner
rather than fixed; execution is single-shot rather than an agent loop, which changes
the throughput arithmetic by an order of magnitude; the like counts became paired
comparisons under blind conditions; the worker fences the inference slot against
interactive sessions; publication moved to GitHub Pages. The original reasoning is
kept where it still holds. "nodemax" in the first draft is the demo node, `sld-cloud`,
at its 16 OCPU / 96 GB trial shape; the name is dropped because the shape is
temporary and a name for it would outlive it.

Conventions:
  MEASURE[...]  a number we will not guess.
  DECIDE[...]   a fork where both branches are defensible and the choice is the
                instructor's, not the implementer's.
-->

A web UI on the demo node that takes a creative prompt, delegates the work to the local
model, gates the result on assertions the planner wrote before the work started, publishes
it to a gallery with its own provenance attached, and does this unattended on a schedule.
Every entry is judged twice, by humans and by agents, on the same question, under blind
conditions, because the gap between the two judgments is the most interesting thing the
system can produce.

This note is about what the measurements from 2026-09-13 permit. Three of them constrain
the design more than any preference does.

## 1. What is already measured, and what it forces

**One inference slot.** `OLLAMA_NUM_PARALLEL=1`. Two concurrent sessions do not queue
politely — decode collapsed to 3.67–4.22 tok/s against 33.5 idle, roughly 9× for both
parties (`node-16x96-first-day.md` §6). **Every job must serialise**, and the queue only
serialises its own jobs: on the evening this was revised, an interactive OpenCode session
held the slot for over an hour. A worker that starts anyway gets the 9× collapse and
records contaminated timings. So the worker must **fence the slot** the way `p5-bench.sh`
already does — refuse to claim it while any other client is alive, and back off.
MEASURE[parallel-at-96gb]: whether `NUM_PARALLEL=2` is now affordable — a 20 GB model plus
two 32k KV caches — and what it does to per-job latency.

**An agent cannot hold a daemon.** Both of the agent's attempts to run a web server for its
own testing died with the bash call that started them, session leadership and localhost
binding notwithstanding (§7). The worker must be a **systemd user service**, not something a
model spawns. `Linger=yes` is set on this node (checked), so a user service survives logout.

**Two species of bug, and only one is reachable by reading.** The 30B found a missing
`<script>` tag by reasoning about the source, with no console access. It did not find
`audioInput.start()` sitting in `setup()` with no user gesture, because that code is correct
in isolation and the evidence exists only in a suspended AudioContext at runtime. **The gate
must observe the running page, not the source**, or it inherits exactly this blind spot.

**The test is the gate, and model review is a footnote.** `node-delegation.md` measured a
free model endorsing 1 in 5 broken diffs and doing so *stably* — agreeing with itself five
times out of five. `delegate.py` is built on that finding and requires a human-written
`--test`, written *before* the free model starts. A generative sketch has no such test. The
first draft of this note filled the hole with a fixed, generic gate; that gate would have
passed the §7 sketch (§3). The fix is to apply the delegation finding as written: **the
planner writes the test.**

**The browser is already on the node.** A Playwright chromium build (`chromium-1234` and
`chromium_headless_shell-1234`, 980 MB together, in `~/.cache/ms-playwright`) has been there
since 2026-09-11 00:16 UTC, and `headless_shell --dump-dom` renders a page on `aarch64`
(checked 2026-09-13; the Vulkan probe error it prints is noise). The first-day dossier's
"no browser installed" looked in `$PATH`, not in that cache. Only the Playwright driver
package is missing. MEASURE[playwright-arm64] narrows to cold-launch time per job.

## 2. The pipeline, one job

```
prompt
  │
  ├─ PLAN      paid model, or local reviewer when unattended (§6):
  │              brief + a short list of ASSERTIONS the sketch must pass   (§3)
  │
  ├─ EXECUTE   single-shot: one prompt in, one sketch.js / index.html out
  │              (qwen3-coder:30b-a3b; not an agent session — §8)
  │
  ├─ GATE      headless browser runs the planner's assertions; no model     (§3)
  │              └── fails carry runtime evidence as text: console log,
  │                  AudioContext state, frameCount, which assertion, why
  │
  ├─ REPAIR    evidence fed back to the executor, bounded retries
  │              (paid model enters only after N local attempts fail)
  │
  ├─ REVIEW    local vision model, and the paid model when the laptop is up:
  │              blind, paired, same question humans get                   (§5)
  │
  └─ PUBLISH   static entry + provenance metadata, pushed to Pages          (§4, §7)
```

Failures are entries too, marked as such. A gallery that only shows successes is not a
record of anything; §7 of the first-day dossier exists because a failure was kept.

Every job records which **rules file** the executor was given (§9), so the gallery doubles
as the A/B rig that `MEASURE[agents-md-ab]` has been waiting on.

## 3. The gate is the whole design

Everything else is plumbing. Playwright, headless chromium, one page load per attempt.

**The first draft's gate was too weak in a specific way.** It checked console errors,
frame-differenced the idle canvas, then synthesised a click and frame-differenced again.
Run that against the §7 sketch: after the click, `mousePressed` adds particles and the
canvas moves, so the gate passes — with the audio path still dead. It verified "runs and
moves", not "does what the brief said". A generic gate cannot know what the brief said.

So the gate has two layers:

**3.1 Fixed checks, every job.**
1. Any uncaught exception or `console.error` fails the job. This is the missing-library
   class, the bug the model *can* also find, so the gate mostly agrees with it here.
2. Runtime state read through `page.evaluate`, which p5 exposes for free:
   - `frameCount` must advance unless `isLooping()` is false. A sketch that calls
     `noLoop()` is declaring itself static, and the gate believes it. **This closes
     MEASURE[gate-false-negatives]**: a static-but-correct sketch says so in its own API.
   - If the source references `p5.AudioIn`, `p5.FFT` or `p5.Oscillator`, `p5.sound` must be
     loaded and `getAudioContext().state` must not be `suspended` after the interaction
     probe. This is the §7 bug, detected directly, in one line.
3. Determinism. The gate calls `randomSeed(1)` and `noiseSeed(1)` before `setup()` and
   freezes `Date.now`, so two runs of the same sketch give the same PNG. Without this the
   reviewer compares noise, and a `random()` background passes any frame-diff while broken.

**3.2 Assertions from the planner, per job.** The brief comes with a short list drawn
from a small fixed vocabulary, and the runner executes them:

| assertion | what the runner does |
|---|---|
| `motion(idle)` | frame-diff across ~2 s; identical frames fail |
| `responds(click)`, `responds(drag)` | synthesise the gesture, frame-diff again |
| `responds(audio)` | fake audio device (`--use-fake-device-for-media-stream`) with a WAV; mean canvas brightness under a 440 Hz tone must differ from silence |
| `uses(webgl)`, `size(w,h)` | read the renderer and canvas dimensions |
| `no_motion` | the planner's opt-out for deliberately still work |

The vocabulary is deliberately small so the planner cannot write an assertion the runner
does not implement, and so every assertion is deterministic. New words are added by
editing the runner, never by the planner.

**3.3 Evidence, not verdicts, go back to REPAIR.** `qwen3-coder` has no vision and cannot
read a screenshot. It can read a console log, the name of the failed assertion, the
AudioContext state and a `frameCount` pair. That is the eye on the canvas it lacked in §7,
in the only form it can use.

**3.4 Artefacts.** One PNG for the gallery, one strip of four frames for the entry in place
of a video (disk, §9), the console log and the assertion results for the record.

MEASURE[playwright-arm64]: cold launch of `headless_shell` per attempt, now that install
size is known.
DECIDE[audio-policy]: the fake device makes `responds(audio)` deterministic and exercises
the path the §7 sketch broke, at the cost of testing against a signal the gallery viewer
will not have. Recommended: fake device in the gate, and the entry says so.

**3.5 Built, 2026-09-13/14.** Everything above 3.4 is the spec as written; this subsection
is what the build found. All times UTC.

The gate exists: `examples/week11-self-hosted-ai/sketch-gate/`, as `sketch_gate.py` (one
sketch directory in, `report.json` / `gate.png` / `strip.png` / `console.log` out),
`accept.sh` (the ACCEPT harness), six fixtures and `fixtures/expected.json` holding the
answer each one is there to force. Its docstring, not this note, is authoritative on
behaviour. A student-facing README sits beside it; this repo is where the gate lives, per
§11, and the rest of the system does not.

**MEASURE[gate-false-negatives] is closed, and by a fixture rather than by an argument.**
`good-static-noloop` is correct, deliberately still, and calls `noLoop()` at the end of its
first `draw()`. Reading `isLooping()` at load called it a looping sketch that had stopped
advancing — a false negative on exactly the case §3.1 promised to protect. The gate now
reads `isLooping()` at the **end** of the ~2 s idle window: declaring yourself static during
your first frame is still declaring yourself static. `is_looping` is therefore a declaration
and never fails a run on its own; when it is `false` the runner skips `frame_advancing` and
can still exit 0. The fixture is the regression test for that.

**Secure origin, and it is not a detail.** Under `file://` the page is an opaque origin,
p5.sound cannot load its AudioWorklet and throws — so `bad-audio-no-gesture`, the §7 runtime
bug, would have been reported as a console error rather than as a suspended AudioContext,
and the gate would have misreported the one bug it exists to catch. The sketch directory is
instead served from `http://sketch.localhost/` by a `page.route()` handler reading from
disk: `*.localhost` is potentially trustworthy to chromium, the name is never resolved, and
no socket is opened. This is the same property §7 got by accident through the SSH tunnel,
made deliberate.

**`frame_advancing` samples midpoint-to-end, not load-to-end.** `bad-console-error` throws at
frame 11 and kills its own draw loop while `isLooping()` stays true. Compared against load,
its `frameCount` has plainly advanced and the gate calls a dead sketch alive. The check is
now `end > mid`: frameCount at frame 84 of the 120-frame window against frameCount at the
end. `report.json["notes"]` carries both samples plus the value at load, so the evidence
that goes back to REPAIR shows the loop dying rather than only asserting it.

**MEASURE[playwright-arm64] narrowed to cold launch only.** Warm numbers, measured
2026-09-14 02:12–02:28 UTC on the node: browser launch 0.056–0.059 s; page load 0.20–0.27 s,
including the cdnjs fetch of p5 1.11.3; 1.05–1.6 s per sketch with no assertions; about 5 s
with `responds(audio)`, which launches chromium twice to compare tone against silence;
`accept.sh` 10.6–11.9 s over its nine gate runs. Taken first while an OpenCode session held
all cores — so those are upper bounds — and again on an idle node at 02:24 UTC, with the
same results; the gate is not CPU-bound at this size. Cold launch stays open: measuring it
means dropping the page cache, which would evict a resident model out from under whoever is
using the node.

**3.6 Packet 1.3: the gate as `delegate.py --test`, 2026-09-14.** Two runs, slot fenced (no
OpenCode session, the 30B warm), a scratch `git init` copy of `bad-audio-no-gesture`, one
task: move the microphone start into `mousePressed()` behind `userStartAudio()`, touch
nothing else, do not edit `index.html`. All times UTC.

*Run 1, 02:33–02:43, `responds(audio)` decided by a mean-brightness delta ≥ 8:* **failed.**
Two attempts, 26 steps, 576 s, 118,226 tokens in / 3,385 out, budget exhausted. The model
had the correct diff in place by step 3, about a minute in; `audio_context_running` went
false → true, which is the §7 bug closed. What failed was the assertion. The sketch answers
a pure 440 Hz tone with a brightness change of 0.997 on 0–255; a control sketch whose
background follows `mic.getLevel()` scores 254, so the fake microphone and the two-launch
mechanics work and the threshold was measuring how loud a design is, not whether it
responds. The model then spent 23 steps and the rest of the budget on a test nothing could
satisfy. `delegate.py`'s closing line named it: "a contradiction between them is
indistinguishable from a hard task."

*The fix went into the runner, not the fixture.* With seeds fixed and the clock virtual,
the tone run and the silent reference run differ only by audio, so `responds(audio)` now
compares them pixel by pixel: pass on mean absolute difference ≥ 1.0/255 or ≥ 2% of
pixels changed. Unfixed sketch 0.012 and 0.93%; the model's fixed copy 40.6 and 100%; the
control 254.3 and 99.99%.

*Run 2, 02:47–02:52, corrected test, same task:* **passed.** One attempt, 14 steps, 238 s,
62,885 tokens in / 1,509 out, not tampered, ten lines changed in `sketch.js` only.

Three things to carry forward:

- **The test is the gate, including when the test is wrong.** A reviewer would have
  endorsed run 1's diff and been right, and the gate would still have said no. Nothing in
  the loop can tell a wrong test from a hard task; only a control the test passes *before*
  the model is asked can. Every packet ACCEPT in `sketchgen-build-plan.md` that involves an
  assertion should carry one, and the planner's assertions (§3.2) should be validated the
  same way when the vocabulary grows.
- **MEASURE[job-wall-time], first point:** 238 s for one repair-class task end to end,
  with the model running the gate itself six times inside the loop at about 5 s each. The
  §8 estimate of 5–10 minutes per job holds for the single-shot design; this was the
  agentic path and still landed inside it.
- **MEASURE[audio-residual]:** 0.93% of pixels differ between two launches of the
  *unfixed* sketch, where nothing should. Inside both thresholds, source not chased; it is
  the thinner of the two margins and the number to watch if a future sketch fails
  `responds(audio)` by a hair.

## 4. Components

| | what | why this and not something else |
|---|---|---|
| queue | SQLite, one table | stdlib, already on the node, survives restarts, trivially inspectable |
| worker | systemd **user** service, one job at a time, slot-fenced (§1), with a **pause / resume switch** held in the DB: *pause* finishes the attempt in flight and releases the slot, *stop now* aborts it and re-queues the job, and *paused* survives a worker restart | `Linger=yes`; an agent-spawned process dies; a queue that ignores other clients contaminates itself; and the operator needs one control, on every screen, to de-contend the node or do maintenance without touching systemd |
| gate | Playwright + the chromium already in `~/.cache/ms-playwright`, invoked per attempt | §3 |
| web UI | one Python process, SSE for the live transcript, and a **console** as its landing page: node vitals the way `htop` shows them (per-core CPU, memory split into used and page cache, swap, disk, load), the resident model and who holds the slot, instant prefill and decode rates from Ollama's per-response timings, a token odometer (session and total, in and out kept apart), the production funnel as now / session / per day / total, and per-sketch averages | stdlib `http.server` is enough for a tunnelled single-user UI; no framework is installed and none is needed. The console reads `/proc`, `free`, `df`, `/api/ps` and the worker's own log, no sudo. It is where MEASURE[job-wall-time] and MEASURE[cost-per-sketch] become live numbers rather than a report |
| gallery | generated static pages, **pushed to GitHub Pages** with a write-only deploy key | files on a 78%-full disk do not survive the node being shrunk on 10/1; a Pages site does. The deploy key is a credential on the node, but a scoped, write-only, revocable one — which is the useful contrast for §6 |
| gallery write path | a small hosted endpoint the static site posts to and the worker pulls from: compare votes, likes, view counts; identity by GitHub sign-in, username only | a Pages site cannot write, and the node must not listen publicly (below). The first draft promised compare votes without saying where they go; this row is that answer. DECIDE[gallery-backend] |
| scheduler | systemd timer, or `crontab` | both present; no crontab exists today (checked) |

Reached over the existing SSH tunnel (`preview` already does this on 8080), bound to
`127.0.0.1`. **Nothing about this system should listen on `0.0.0.0`** — the node's security
list permits only 22 today, and that is one rule away from not being true. Open WebUI on
3000 and the agent's own server both bound `0.0.0.0`; do not copy them.

DECIDE[gallery-backend]: the write path for votes, likes and views. Recommended: a free-tier
edge worker with a key-value or small SQL store, fronted by GitHub OAuth so the only
identity it ever holds is a username; the worker on the node pulls from it over HTTPS on
its own schedule, so nothing on the node listens. The alternative that needs no new
service is GitHub itself — reactions on a per-entry discussion as likes — which gives up
view counts and makes compare votes awkward. Either way the node stays closed.

At 96 GB the executor and the local vision reviewer can both stay resident
(`OLLAMA_MAX_LOADED_MODELS=2`, first-day §5: 20.6 + 9.6 GiB), which removes a model swap
from every review. At 4/24 they cannot, and the review costs a cold load. Write the
4/24 behaviour down now (§9).

## 5. Two judgments, one question — the actual research idea

This is the part worth building the rest to get to.

The first draft had a human like count and an agent like count. Two problems, both fatal
to the comparison:

- **They judged different artefacts.** Humans saw the running sketch; the agent saw a PNG
  and the source. The divergence would have been partly modality, not judgment.
- **A like is one noisy bit**, and a course gallery has tens of voters. Two columns of
  small integers do not make a dataset.

So: **paired comparison.** Show two entries side by side, same seed, same frame strip;
ask *which is closer to its brief?* and *which would you rather look at?* Humans and
agents get the identical page and the identical two questions. A Bradley–Terry fit over
the pairs gives each entry a score per judge population, and the *disagreement* between
the populations is the measurement. Far more information per click than a like, and the
two populations are finally answering the same question.

The temptation is to treat agent verdicts as a quality signal. **The measurements say do
not.** A free model endorsed 1 in 5 broken diffs, stably. Whatever the agent population
measures, it is not correctness, and probably not taste. The divergence is the dataset.

Design consequences:
- **Blind the agent.** It never sees the human score, the producing model, the submitter,
  or the rules file. Models prefer their own output, so the producing model is recorded
  as a variable and self-preference is expected, not discovered.
- **Blind the human too, until they vote.** Agent verdicts are shown after the human's
  choice, never before — compatible with "never hidden", incompatible with anchoring.
- Two populations, two scores, never one aggregate. Every agent verdict stores its model
  id, prompt version, and the artefacts it saw; a verdict without provenance is unusable
  a month later. "Agents" is not one opinion — a coder model, a vision model and a paid
  model will disagree, and that disagreement is more data.
- The reviewing agent needs to *see*. `qwen3-coder` has no vision; `gemma4:e4b` is on the
  box and described a photo correctly in 76 s (`self-hosted-ai-kit.md` §6). That is the
  local reviewer. MEASURE[e4b-as-critic]. The paid model is the second agent judge, on the
  laptop path (§6).
- MEASURE[agent-human-correlation]: the first real question this system can answer, and
  with pairs it is a number.
- **Views and likes are engagement, not judgment.** Every gallery view carries a view
  count and a like button with its count, for humans. They are never shown to an agent
  judge, never folded into either Bradley–Terry score, and a like requires the GitHub
  sign-in so the identity stored is a username and nothing else. They are kept because
  a gallery without them is not one anyone visits, and because "liked but lost its
  pairs" is a third signal worth having.

### 5.1 Measured, 2026-09-14: the first agent verdict, and the first real repair

**The repair loop, in anger.** Job 2 (a breathing grid of squares, rules file drawn to
`control`) failed its first attempt on the fixed console check: the 30B had referenced
`mouseX` before p5 initialised it, a runtime error the source alone does not show. The gate's
evidence went back as text — the failed check by name, the one console line, the
frame-count reading — and the second attempt passed in 35 s with 1,302 tokens in and 674
out. Two attempts, 1 m 45 s planner-to-held; entry 2 published with its own commit and the
index re-rendered behind it. Spec §3.3 as written, observed once.

**The first agent verdict.** With two published entries the local judge had a pair.
`gemma4:e4b`, given both strips as images and both briefs and nothing else (the blind
list is enforced in code before the prompt is sent), answered *brief: tie, look: A* on
entries 1 and 2, recorded with `judge-v1`, its model id and the artefact hash of what it
saw, 63 s end to end including the model swap from the 30B, slot fenced. That is
`MEASURE[e4b-as-critic]`'s first row; it says nothing yet, because no human has answered
the same pair — `agreement` reports n = 0, as it should. The compare page now offers the
pair; the first human answers make n = 1.

**The write path, closed.** The first real like — by the instructor, on entry 1, through a
GitHub sign-in — reached the Worker's database and was pulled into the node's by the
five-minute sync. Two things it took to get there, both invisible to 300 green tests:
Cloudflare's browser integrity check refuses Python's default user agent (error 1010), so
the sync client names itself; and a `SameSite=Lax` cookie set on the Worker's domain is
never sent by a `fetch` from the gallery's domain, so the session now travels as a bearer
token handed over in the URL fragment and kept in the gallery origin's storage, which is
also the only design that survives browsers blocking third-party cookies. A third, smaller
one: Pages caches assets for ten minutes, so a script change needs a hard reload until the
templates version their asset URLs.

**The critic's first real run, and its template's bug.** Asked for one sentence on
entry 2, a silent grid of breathing squares, `gemma4:e4b` wrote *"The flash should happen
when the sound reaches the lowest frequency"*: well-formed, 13 tokens, five seconds, and
about a sound the sketch does not have. The cause was the template, not the model: its
example sentence was this document's own §8.1 line, *"the motion should answer the bass
rather than the treble"*, and a small model echoed the example rather than the work.
`critic-v2` replaces the example with a shape-with-blanks and forbids introducing an
input or medium the sketch does not use; re-run on the same entry it wrote *"the same
grid, and this time the pulse colors are randomized upon impact"*. Two lessons: an example
in a prompt is a bias, and the smaller the model the more literally it is copied; and the
lineage pipeline did exactly what §8.1 says even with the bad critique — job 3 was
spawned as generation 1 of entry 2 with the critique and its author on the record, which
is how the bad sentence became visible in the first place. The critic and judge commands
also need the worker's fence: a critique run while the worker held the slot took minutes
instead of seconds. MEASURE[critic-quality]: how often `critic-v2`'s sentence is about
something the sketch actually has, over the first fifty entries.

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
laptop's existing Claude Code session claims the plan/review steps when it is up. **No key
ever reaches the node.** Unattended still works for everything local: the local reviewer
(§5) writes briefs and assertions well enough to keep the drip going, and jobs the operator
marked *paid plan* or *paid review* wait in a `needs-laptop` state until it reconnects.

**B is the better default**, and it costs less than it appears: the gate is deterministic
and does not need a paid model, so the overnight pipeline is unaffected. What the paid
model adds is a second agent judge and a better planner, and both are upgrades to a
pipeline that already runs without them. A is the opt-in for someone who has read what it
means. The Pages deploy key (§4) is the worked example of what a credential on the node
*can* reasonably be: scoped to one repo, write-only, revocable in one click, and worth
nothing to anyone who takes it.

## 7. Metadata and attribution

Course policy (`ATTRIBUTION.md`) already requires naming the specific model that
co-authored work. This system can do it automatically and completely, which is a better
argument for it than the gallery is.

Every entry carries: the prompt and the planner's expanded brief; the **executor's own
statement**, captured from the same response as the code and shown unedited under its
model id (`qwen3-coder` explains what it built whether or not it is asked; keep it, label
it as a claim rather than a finding, and note when the gate contradicted it — both judge
populations see it, or neither does); the **source**, which is the entry's directory in
the gallery repository, public by construction because Pages serves it, linked as the
repository path for history and diffs and as the raw `sketch.js` for a fallback that
cannot disagree with it, since it is the file the entry's frame loads; every attempt's
source, so a repair turn is a diff; planner / executor / reviewer model ids and versions;
the rules file (§9); the assertions and what each attempt's gate run said; retry count;
prompt-eval and generation token counts, wall time, and the node shape it ran on
(`VM.Standard.A1.Flex 16/96` — which will not be true after ~10/1); the seed; the
**lineage** (§8.1); and the submitting **GitHub username only**.

No emails, no real names, no IP or `sslip.io` hostnames — the repo's no-personal-data rule
applies to a public gallery at least as strongly as it does to the repo.

MEASURE[cost-per-sketch]: tokens and wall time per published entry, which turns
`cost.py`'s hourly rate into a per-artwork figure. That number is the whole Plan B argument
made concrete, and no one has it yet. At 4/24 the dollar figure is zero and the wall time
is the number; report both shapes.

## 8. What "unattended" can actually mean here

The first draft's arithmetic assumed an OpenCode-style agent loop — a growing transcript
re-sent every turn, 127–177 s of prefill per turn, an hour to a broken sketch — and got
20–60 jobs a day. That was the wrong execution model, and the first-day dossier's own §5
says why: the agent loop is a different machine from the benchmark.

A sketch is one file. **Execute it single-shot.** One prompt of roughly 2k tokens in, one
`sketch.js` of roughly 3k tokens out, at the measured 70.7 tok/s prefill and 33.5 tok/s
decode, is about two minutes per attempt on the 30B. A repair turn adds the evidence and
runs again; it does not re-send a transcript. With a gate launch and bounded repair,
MEASURE[job-wall-time] is plausibly **5–10 minutes**, and the ceiling is **hundreds of
jobs a day**, not tens. The queue stops being the scarce resource; the *prompts* are.

That changes what the scheduler is for:

- it is still a drip, because one slot is one slot, but a steady one;
- the job list needs a source, not just curation — §8.1;
- and the same-day number at 4/24 is roughly a third of this, from the measured 4→16
  scaling, not zero. Shrinking is boring by construction.

### 8.0 Measured, 2026-09-14: one brief, two executors (packet 2.2)

Single-shot, as §8 specifies, on the node at 16/96 with the slot fenced (no OpenCode
session; the 30B warm, the 4B cold). Brief: *a field of sixty circles, each drifting on its
own noise path over a dark ground, one warm hue; a click scatters them from the cursor and
they drift back.* Assertions `motion(idle)`, `responds(click)`. Rules file `treatment`,
seed 1, `num_ctx` 8192, thinking off. Times UTC.

| | `qwen3-coder:30b-a3b-q4_K_M` | `qwen3.5:4b` |
|---|---|---|
| start | 03:34:52 | 03:36:01 |
| prompt / completion tokens | 1,066 / 628 | 1,095 / 1,522 |
| prefill / decode tok/s | 94.8 / 25.4 | 108.6 / 21.0 |
| wall | 67.9 s | 130.9 s |
| output | a `js` block, 65 lines, and a statement | no fence at all: a Vue single-file component (`<template>`, `<script>`, `<style>`), `Math.random`, no statement |
| executor | ok | exit 1, raw response kept |
| gate | **exit 0, both assertions pass** | refused: nothing to gate |

One sample each, so this is a data point and not a verdict, but it is a clean one. The 30B
did the job in under seventy seconds and its statement is exactly the kind of text §7 wants
kept verbatim. The 4B ignored the output contract entirely and took twice as long doing it.
`node-delegation.md`'s recommendation of the 4B as executor was made at 4/24 for an agent
loop that reads files; single-shot generation of a whole sketch under a strict contract is a
different task, and on this shape the 30B is the executor. The comparison is
`MEASURE[executor-at-96gb]`'s first real point; the second should be a brief with an audio
assertion, where the treatment rules file has the most to say.

Two further notes. The 30B's decode here is 25.4 tok/s against 33.5 in `bench.py`: the
prompt is a 1k-token rules-plus-brief and the context is 8,192, so this is the number to
plan with, not the benchmark's. And the executor exited 1 on the 4B's response with the raw
text saved rather than crashing, which is the parser control from packet 2.2 paying for
itself on the first real call.

### 8.1 Where the prompts come from, and why the title is now true

Two sources, both recorded in the lineage:

1. **Students**, through the UI, GitHub username only. The queue becomes a class
   participation surface and the gallery a class record.
2. **The gallery itself.** The reviewer's critique of an entry becomes the prompt for its
   child: *the same brief, and this time the motion should respond to the bass rather than
   the treble.* Each entry stores its parent. The provenance graph — which prompt begat
   which, through which model, past which gate — is the most interesting view the gallery
   has, and it is what "generates itself" means. Without it the first draft's title was a
   claim about a queue.

DECIDE[lineage-depth]: how many generations a self-prompted line may run unattended
before a human has to touch it. Recommended: three, then it waits.

**Decided 2026-09-14 (day two).** A line grows from a *held* entry too, not only from a
published or kept one; only a rejected entry is closed. The instructor's reason: asking
for a revision is how a person finds out whether a held parent is worth publishing, a
primary use of the gate rather than an edge case. The child holds at the gate like any
other. Also decided: a child that died (its job failed or was rejected) frees its parent
for one more critique per critic version; before this, one dead child blocked a parent
for good (entries 2, 10, 14, 35). Measured the same day: the critic reads the prompt,
the brief, the executor's statement and the assertions, never the pixels, and six of the
instructor's nine rejections were the sketch drifting from what was asked (dossiers/
sketchgen-day-two.md §4). A sighted critic (critic-v3, the strip attached as the judge
already does) is built to the tests and parked; when it lands, the re-critique of every
published entry under the new version is a burst to hold back with
`SKETCHGEN_IDLE_CRITIQUE=0` until wanted.

## 9. Risks

- **The shape is temporary.** 16/96 is trial credit; the tenancy's trial ends about 10/1.
  Documented behaviour at 4/24: throughput drops to about a third (§8), the vision reviewer
  costs a cold load per review (§4), and queue depth grows. Nothing breaks. Build it so
  shrinking is boring, and test it at 4/24 *before* 10/1 by setting the model list and
  `MAX_LOADED_MODELS` to the small shape for a night.
- **Unattended publication.** A pipeline that publishes without a human in the loop will
  eventually publish something unintended. The gate checks that a sketch *passes its
  assertions*, not what it depicts. DECIDE[publication-gate]: auto-publish with takedown,
  or hold in a review queue. For a course gallery with the instructor's name on it, the
  second. Self-prompted lineages (§8.1) make this decision more urgent, not less.
  **Decided 2026-09-14 (day two):** the hold applies to kept rejections as well. The
  worker marks a rejection `failed-kept` the moment the gate gives up; it reaches the
  rejections page only when a person publishes it, and the Held page is where that
  happens. Two functions had read the state instead of the publish timestamp and put
  unpublished rejections on the site as cards with 404s behind them (PR #33). The
  timestamp, set by a successful push and nothing else, is what "public" means. A kept
  rejection can also be judged on the compare page against a random published entry when
  a person starts from it (PR #42); the balanced pairs offered to the agent stay
  published-only.
- **Disk.** Chromium already took 1 GB of the 32 GB free, with 72 GB in models. Frame
  strips instead of video, a retention policy from day one, and the canonical copy of every
  artefact lives in the Pages repo, not on the node.
- **The gate becomes the aesthetic.** If `motion(idle)` is the bar, the system will produce
  sketches that move. The first draft said write it down; the revision says **measure it**:
  a fraction of jobs run under a control gate and a control rules file, every entry records
  which it had, and the gallery's own pairs (§5) score the difference. That is
  `MEASURE[agents-md-ab]` at scale, with the gate as the scoring function, and it is the
  reason to record the rules file in every entry.
- **Self-preference.** Agent judges favouring their own model's output is a documented
  effect, not a hypothesis. It is a variable in §5's design, and a result if it shows up.

## 10. Build order

Each step is useful alone, which matters because the trial clock is running.

1. **The gate, standalone.** `sketch-gate.py <dir> [assertions]` → exit code + PNG + strip +
   console log + assertion report. The fixed checks alone would have caught both of the §7
   bugs, and `delegate.py --test './sketch-gate.py .'` works with no other change. The
   browser is already installed. **This step belongs in this repo**, under
   `examples/week11-self-hosted-ai/` or beside `delegate.py`, because it makes an existing
   course tool work for sketches; everything after it does not.
2. **Queue + slot-fenced worker as a systemd user service**, driving single-shot execution
   with the gate as its test. Still no web UI; `sqlite3` on the command line is a fine
   interface. First numbers for MEASURE[job-wall-time] fall out of the log.
3. **Gallery as generated static files, pushed to Pages.** Survives everything.
4. **Web UI**: the console (§4), job creation, live transcript over SSE, progress,
   gallery view, the `needs-laptop` queue.
5. **Paired judgment and lineage.** Last, because it is the research and it needs
   everything above to produce data worth having.

Stopping after 1 and 2 already leaves the course better off than it is today.

## 11. Open questions

- MEASURE[audio-residual] — §3.6
- MEASURE[critic-quality] — §5.1
- MEASURE[playwright-arm64] — **cold launch only** as of 2026-09-14; the warm numbers are
  measured in §3.5, and cold stays open because measuring it evicts someone's model.
  MEASURE[parallel-at-96gb], MEASURE[job-wall-time], MEASURE[cost-per-sketch],
  MEASURE[agent-human-correlation], MEASURE[e4b-as-critic].
- **Closed:** MEASURE[gate-false-negatives]. Argued closed by this revision via
  `isLooping()` (§3.1); actually closed 2026-09-14 by the `good-static-noloop` fixture and
  the decision to read `isLooping()` at the end of the idle window rather than at load
  (§3.5).
- DECIDE[credential-model] — §6, and it gates everything the paid model touches
- DECIDE[audio-policy] — §3, with a recommendation
- DECIDE[publication-gate] — §9
- DECIDE[lineage-depth] — §8.1
- DECIDE[gallery-backend] — §4; the compare page cannot exist without it
- Where it lives: the gate in this repo (§10 step 1); the rest is a substantial piece of
  software and `CLAUDE.md` is clear that project code does not belong in the class repo.
  Its own repo, linked from `projects/`, with the Pages site as its gallery.
