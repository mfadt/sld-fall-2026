# Plan B — spend the $300 trial credit on a bigger self-hosted AI kit

**Week 11 preparation, alternate path · PSAM 5600 B, Fall 2026**

<!--
STATUS: PLAN, not yet a guide. Companion to dossiers/self-hosted-ai-kit.md (Plan A, the
free node as built). Same conventions: MEASURE[...] marks a number the node or the
console must supply; nothing marked MEASURE goes into a student guide as fact.

Prices in §1 are Oracle's published pay-as-you-go list prices as of 2026-09, from
secondary sources (Oracle's own pricing pages were unreachable from the session that
drafted this — re-check them in the console's cost estimator before publishing).
examples/week11-self-hosted-ai/cost.py does the arithmetic; edit its PRICES when they move.
-->

## The idea, and the honest version of it

Every Oracle account starts with **US$300 of credit that expires 30 days after signup**
— separate from, and on top of, the Always Free allowance. Plan A ignores the credit and
builds only on what is free forever. Plan B *spends* it, deliberately, on a more capable
kit for one month, and turns the end of that month into the lesson:

> **On day 25 you will know what the bigger machine cost per hour, what it gave you for
> that, and what it would cost to keep. Then you decide — shut it down, shrink it back to
> free, or fund it yourself with a budget you set.**

That decision is the deliverable. A student who shrinks back to the free node has lost
nothing and learned to read a bill. A student who keeps paying has done a cost/benefit
analysis with real numbers and their own money, which is a rarer skill in this field
than running a model.

Two things make this plan more than "rent a GPU for a month," and both are worth reading
before anything else:

**1. The clock is already running.** The credit starts at *signup*, not at first use. A
student who followed the Week 3 guide on time signed up around 9/9–9/16, so their credit
expires around **10/9–10/16 — Week 7 or 8**, a month *before* the Week 11 workshop. The
demo node's own credit runs out about **10/1**. So Plan B is not a Week 11 activity. It
is either:

- a **September/October elective** — "the cost lab" — that students opt into while their
  credit is alive, with Week 11 then being the *review* of what it taught them; or
- a **self-funded option at Week 11** for students who choose it with open eyes, priced by
  the table in §1; or
- the **instructor's demo, run now**, so Week 11 can show real numbers from `profcarroll`
  even if no student does it.

All three are useful. The plan below is written for the demo run first, with the student
variants marked.

**2. The free tier may have been cut in half, and this plan may be a rescue.** Several
independent reports (InfoQ, Linuxiac and others, July–August 2026) say Oracle reduced the
Always Free Ampere allowance from **4 OCPU / 24 GB to 2 OCPU / 12 GB** effective
**2026-06-15**, with over-limit Always Free instances shut down or terminated from
**2026-08-18**. Against that, the console on the demo tenancy on **2026-09-02** still
printed *"3,000 OCPU hours and 18,000 GB hours … equivalent to 4 OCPUs and 24 GB"* — the
banner in `docs/images/ch04-instance-list-with-ip.png` — and the 4/24 instance is running.
The likeliest reconciliation is that a *trial* tenancy sees the old numbers for 30 days
and the cut lands when the trial ends. If so, **every student's Week 3 node is at risk on
day 31**, and the choice on day 25 is not optional: shrink to 2/12 for free, or pay about
**$28/month** to keep 4/24. This is re-opened as an ASK-OPERATOR item in the Week 3
guide and the shot list; §7 says how to settle it. Nothing in this plan assumes either
answer — the cost table shows both.

## 1. What the credit can buy

Two very different ways to spend $300. They are not exclusive, and §3 proposes a split.

| | **Track 1 — the bigger bench** | **Track 2 — rent the GPU** |
|---|---|---|
| What | The *same* A1 node, resized in place to more cores and memory | A second instance, `VM.GPU.A10.1`: one NVIDIA A10 (24 GB), 15 OCPU, 240 GB RAM |
| Price (list) | $0.01 per OCPU-hour + $0.0015 per GB-hour | $2.00 per hour |
| Needs a paid upgrade? | **No, up to 16 OCPU / 96 GB.** Measured 2026-09-02 on the demo tenancy's Limits page, regional scope: `standard-a1-core-regional-count` 16 (4 in use), `standard-a1-memory-regional-count` 96 (24 in use). The per-AD rows read *Dynamic*; the regional rows carry the number | **Yes.** There are no GPUs on a trial account: upgrade to Pay As You Go first, *then* request a GPU limit increase, which can take days and may be refused on a brand-new tenancy |
| What survives | Everything: disk, models, UI, reserved IP. Only the shape changes, across one reboot | Nothing is shared with the free node; a fresh Ubuntu, drivers to install, models to pull again |
| Way back | Resize down to the free size. Same reboot, same address | Terminate the instance (keep a backup of its boot volume for a fast rebuild) |
| Best for | Big *memory*: 70B-class dense models at Q4, or 100B+ mixture-of-experts models, on CPU, slowly but privately | Speed and concurrency: 30–50 tok/s per stream, a whole class chatting at once through vLLM, plus speech, images, vision — the Week 12 modalities |
| The lesson | Cost scales in two knobs you can *read* on the shape page; more memory is what unlocks bigger models, more cores what makes them tolerable | A GPU is a meter that runs whether or not you are using it; the discipline is *turning it off* |

**The scenario table** (`python3 cost.py`; 730 hours a month; assumes the free allowance
is still 4 OCPU / 24 GB — run `cost.py --free 2/12` for the halved case, shown in the
last column):

| Setup | Hours/day | $/hour gross | $/hour you pay | $/month | Days the $300 lasts | $/month if free is 2/12 |
|---|---|---|---|---|---|---|
| A1 2 OCPU / 12 GB | 24 | 0.038 | 0.000 | 0.00 | ∞ | 0.00 |
| A1 4 OCPU / 24 GB — *the Week 3 node* | 24 | 0.076 | 0.000 | 0.00 | ∞ | **27.74** |
| A1 8 OCPU / 48 GB | 24 | 0.152 | 0.076 | 55.48 | 164 | 83.22 |
| A1 8 OCPU / 96 GB | 24 | 0.224 | 0.148 | 108.04 | 84 | 135.78 |
| **A1 16 OCPU / 96 GB** — *the big bench* | 24 | 0.304 | 0.228 | 166.44 | 55 | 194.18 |
| A1 24 OCPU / 144 GB | 24 | 0.456 | 0.380 | 277.40 | 33 | 305.14 |
| VM.GPU.A10.1, always on | 24 | 2.000 | 2.000 | 1,460.00 | **6** | 1,460.00 |
| VM.GPU.A10.1, three hours a day | 3 | 2.000 | 2.000 | 182.50 | 50 | 182.50 |
| VM.GPU.A10.1, one hour a day | 1 | 2.000 | 2.000 | 60.83 | 150 | 60.83 |

Read the two rows that matter most. **A 16-core, 96 GB Ampere machine runs for the
entire month inside the credit**, either way the free tier turns out. **An A10 left on
burns the whole credit in six days.** Everything else in this plan follows from those
two facts.

Smaller line items, so nothing surprises anyone:

- **Disk** is $0.0255 per GB-month plus $0.017 per GB-month at the Balanced performance
  setting — about **$0.0425 per GB-month** beyond the free 200 GB total. Extra disk is
  the one thing you *cannot* shrink later; a boot volume only grows. Budget it as
  permanent.
- **A stopped A10 pauses its compute meter** (the A10 series is the exception among GPU
  shapes — most others keep billing while stopped). Its boot volume keeps billing while
  stopped. *Stopped is cheap, not free.* And the A10's boot volume counts toward the same
  200 GB free total as the A1's, so pass `cost.py --disk-gb` the *sum* of both.
- **A reserved IP with nothing attached bills** (chapter 4's rule). Terminating the A10
  after giving it a reserved IP means releasing that IP too.
- **Outbound data** has a large free allowance (terabytes a month); model downloads are
  *inbound* and free. Ignore it.
- **Unused credit expires.** There is no refund for restraint, and paid resources created
  during the trial are reclaimed at day 30 unless the account is upgraded. That
  reclamation is also a safety net: a student who never upgrades cannot run up a bill.

## 2. Two gates that involve the instructor

Chapter 0 of the Week 3 guide lists *upgrading to Pay As You Go* as the one console
action a student must ask about first, because it arms real billing. Plan B walks up to
that gate on purpose, so the rule needs a procedure rather than a prohibition:

1. **Set a Budget before creating anything paid.** Console → **Billing & Cost
   Management → Budgets → Create budget**: monthly amount (the credit, $300, for the trial
   month; the student's own number afterwards), and alert rules at **50%, 80% and 100%
   of *forecast* spend**, emailed to the student. Alerts are evaluated once every 24
   hours, so they are a fence, not a tripwire. This is the first step of Plan B, before
   any resize, and it is the screenshot the guide opens with.
2. **Track 1 needs no upgrade.** ~~if MEASURE[trial-a1-limit] allows the resize on credit~~
   Closed 2026-09-02 (§1, §7): the trial's regional A1 limit is 16 / 96, so the resize
   runs on credit with no gate beyond the Budget. A student can do all of Track 1 with the
   trial's own safety net intact.
3. **Track 2 requires the upgrade** and therefore the instructor's go-ahead, given per
   student, with the Budget in place first. Reasonable house rule: *no GPU without a
   Budget alert at $50 and a calendar reminder to terminate.*

## 3. The recommended split for the demo run on `profcarroll`

Its credit ends about 10/1. Proposed:

| Days | Do | Approximate spend |
|---|---|---|
| 1–2 | Budget + alerts; Plan A phases 0–2 at 4/24 (the baseline numbers) | $0 |
| 3–16 | **Track 1:** resize to 16 OCPU / 96 GB; grow disk +200 GB; re-run the ladder plus the big models | ≈ $105–120 |
| 6–20 | **Track 2, in parallel:** upgrade, request `gpu-a10-count` ≥ 1 (this is the long pole — file it early), then ≈ 40 hours of A10 sessions | ≈ $80 + disk |
| 17–25 | Resize down to 8/48 for a week (the "middle" data point) | ≈ $20–30 |
| 25 | **The decision**, with the filled-in tables: resize to the free size, terminate the A10, release its IP, read Cost Analysis, screenshot the bill | $0 onward |
| 26–30 | Slack for retries, out-of-capacity waits, and the GPU limit request landing late | reserve ≈ $40 |

Total ≈ $260 with a margin; the scenario table is the check. If the GPU limit request is
refused or arrives after day 20, Track 2 becomes a Week 11 *self-funded* option only, and
the credit goes into a longer Track 1 run (16/96 for the whole month is ≈ $195 worst case).

## 4. Track 1 — the bigger bench, step by step

Everything in Plan A carries over unchanged: same Ollama, same compose file, same
front door, same benchmark script. Only the machine underneath grows.

**T1.1 — Resize in place.** Console → the instance → **Edit** (or **More actions →
Edit**) → **Edit shape** → same `VM.Standard.A1.Flex`, set OCPUs and memory → **Save
changes**. The instance **reboots**; the reserved IP, disk and everything on it survive.
MEASURE[resize-minutes], MEASURE[resize-capacity]: whether 16/96 is *available* — the
same out-of-capacity lottery as chapter 3, now with the retry-at-odd-hours advice
applying to a resize.

- **You know this worked when…** `nproc` prints `16`, `free -h` shows ≈ 94 Gi, the SSH
  host fingerprint did *not* change (same machine), and `ollama list` still shows your
  models.

**T1.2 — Re-pin Ollama to the new box.** `OLLAMA_NUM_THREADS=16`, and now
`OLLAMA_NUM_PARALLEL=4` is worth testing: with 16 cores, four classmates at once may
genuinely run in parallel. MEASURE[parallel-scaling].

**T1.3 — Grow the disk if needed.** The models below add ≈ 150 GB. Console → boot volume
→ **Edit** → size, then on the node `sudo growpart /dev/sda 1 && sudo resize2fs
/dev/sda1` (the assistant's job to confirm the device name from `lsblk` first). Or attach a
second block volume for models and symlink Ollama's model directory to it — that one can
be *detached and deleted* later, which a grown boot volume cannot. Prefer the second
volume; it is the reversible choice. MEASURE[disk-path].

**T1.4 — The bigger ladder.** Plan A's rungs plus what 96 GB opens up:

| Rung | Class | Candidates | Disk | Expected on 16 Altra cores | The question |
|---|---|---|---|---|---|
| 5 | 30B MoE (3B active) | `qwen3-coder:30b-a3b`, `qwen3:30b-a3b` | 19 GB | 15–25 tok/s | Plan A's stretch, now comfortable at 32k context — the daily driver of this track |
| 6 | 32B dense | `qwen3:32b`, `gemma4:31b` | ≈ 20 GB | 3–5 tok/s | The best *quality* per gigabyte that a CPU can carry |
| 7 | 70B dense at Q4 | `llama3.3:70b` | ≈ 40 GB | 1.5–3 tok/s | Does a frontier-class model of 2025 run on a free credit? Yes; is it usable? Measure |
| 8 | 120B MoE (5B active) | `gpt-oss:120b` | ≈ 65 GB | 6–12 tok/s | The most interesting row on the sheet: near-frontier weights, small active set, big memory — exactly what this shape has |
| 9 | Larger MoE | `qwen3.5:122b`-class, if a Q4 fits in ≈ 75 GB | ≈ 70 GB | MEASURE | The edge of the box |

Expectations are extrapolated from the 4-core numbers by memory bandwidth; they are
hypotheses. Run `bench.py` on every rung with `--ctx 8192`, and on rungs 5 and 8 also
with `--ctx 32768`, because context is what the extra memory is *for*.

**T1.5 — What to ask it.** Plan A's prompts, plus the ones that only make sense now:
a whole repository pasted as context (prompt-eval at 16 cores — MEASURE), a 40-page PDF
through the UI's RAG, and a real coding-agent session with the 30B coder model behind
Aider. MEASURE[agent-usable-16]: the row that says whether a self-funded 16/96 node is a
credible *only* model for a student at ≈ $170–195 a month, versus a subscription.

**T1.6 — Shrink.** The same Edit-shape dialog, downwards. Then `free -h`, `nproc`, and
`ollama run` the 4B model to prove the small bench still works. Then remove the big
models (`ollama rm`), detach and delete the second volume, and read the bill.

- **You know this worked when…** the instance row on the Instances list reads the free
  size again, **Cost Analysis** shows the month's A1 line flattening to zero for the
  days after the resize, and the Budget alert emails stop.

### What the resize actually bought — measured 2026-09-13

Until now the case for spending the credit was "a bigger machine is faster." That is true,
and it is the least interesting third of it. The demo node was resized 4 OCPU / 24 GB →
16 / 96 on 2026-09-13 and then run as a working coding node for an afternoon against a
real task — *create a p5.js sketch to show off your skills*, driven through OpenCode. Three
separate things changed. Only one is speed.

**1. The model you can run changes class.** On 4/24 the coder pick was `gemma4:e4b` or
`qwen2.5-coder:7b`. The 30B MoE technically *fit* in 24 GB — 18.8 GiB resident with 4.4 GiB
spare — but only at an 8k context, with no web UI, and nothing else running. It fit the way
a person fits in a car boot. At 96 GB it is a working model with room for a real KV cache,
so the box now runs a **30B-class coder where it used to run a 4–7B**. That is a capability
change with no relationship to tokens per second, and it is the one students will notice
first.

**2. The context window goes from "no room" to "room to work."** The service moved
8,192 → 32,768. OpenCode's fixed overhead alone is 6,700–8,000 tokens before the student
types anything. At 8k there was essentially nothing left after the agent's own system
prompt — it could not hold a plan, a file it had read, and a running transcript at the same
time, and `dossiers/node-harness.md` documents the resulting pathologies in detail. At 32k
it can carry a plan across steps. Watched from outside, that is exactly what "the model is
trying harder" looks like. **This is probably the bigger half of the upgrade**, and it is
worth saying plainly because it is the half that looks like magic and is actually just
memory.

**3. Speed matters as patience economics, not capability.** Ten tool calls at six minutes
each is not something anyone waits for, so on the free node a student would interrupt and
never see multi-step behaviour at all. The model may well have been willing before; the
machine never gave it the chance to show you. Speed here does not make the agent smarter,
it makes the agent's existing ambition *affordable*.

**What it costs.** From `examples/week11-self-hosted-ai/cost.py`, at list prices, with the
4/24 free allowance already subtracted:

| 16 OCPU / 96 GB | per month | the $300 credit lasts |
|---|---|---|
| always on, 24 h/day | $166.44 | ≈ 55 days |
| 8 h/day | $55.48 | ≈ 164 days |
| 4 h/day | $27.74 | ≈ 329 days |

The 24 h/day row is the one to quote and the 4–8 h/day rows are the ones to *use*. A node
that is stopped when nobody is working costs nothing while stopped, and a student who
learns to stop it has learned the actual lesson of §6. The credit expires 30 days after
signup regardless, so "329 days" means the rate, not the runway.

**The honest caveat: effort is not quality.** In the same afternoon, the 30B agent found an
existing broken sketch, deleted it with `rm`, and rebuilt it at 215 lines with two classes
and a `windowResized()` — visibly more competent work. It also called `new p5.AudioIn()` and
`new p5.FFT()` against an `index.html` that loads p5.js and **not** p5.sound, which is the
identical bug the sketch it replaced had. Opened in a browser, the page loads and nothing
responds at all. A bigger model with more room produces a more
elaborate version of the same failure just as readily as a fix. What fixed it was not more
compute; it was telling the agent the rule, in an `AGENTS.md` next to the work. Budget for
the machine, but do not expect the machine to buy correctness.

**Two things to tell students, in this order.** Upgrading to Pay As You Go is what unlocks
the credit, and the credit is what makes the 16/96 shape reachable at all — that is the
resourcing argument, and after this measurement it is a real one rather than a hopeful one.
But the reason it is worth the paperwork is not the benchmark column. It is that the bigger
box is the first point at which the whole proposition — **self-hosted, self-sovereign,
self-tuned** — stops being a compromise you tolerate for the principle and starts being a
machine you would actually choose. That is the sentence this section exists to earn.

## 5. Track 2 — the GPU, step by step

**T2.1 — Upgrade and request.** Account → **Upgrade** to Pay As You Go (the credit
carries over for what remains of the 30 days). Then **Governance → Limits, Quotas and
Usage → Compute → `GPUs for A10 based VM and BM instances`** → **Request a service limit
increase** → 1, with a one-line justification (*teaching: self-hosted inference for a
university course, one A10, one month*). MEASURE[gpu-limit-days]: how long, and whether it
is granted at all on a month-old tenancy. This is the reason the split in §3 files it on
day 6, not day 20.

**T2.2 — Create it like chapter 3, with three differences.** Shape series **GPU**,
`VM.GPU.A10.1`; image **Canonical Ubuntu 24.04** (the plain row again — there is also an
Oracle-supplied GPU image with drivers preinstalled, MEASURE[gpu-image] which is the
smoother path for a beginner); boot volume **200 GB** (the model cache for vLLM is large,
and this volume will be deleted with the instance, so its size is not a permanent cost).
Reuse the *same* VCN and subnet the free node has — chapter 3's "select existing" option
finally has something to select. **Do not give it a reserved IP**; an ephemeral one is
correct for a machine you intend to terminate.

**T2.3 — Drivers and the container toolkit.** `sudo ubuntu-drivers install --gpgpu`,
reboot, `nvidia-smi` shows one A10 with 24 GB; then NVIDIA's container toolkit so Docker
containers can see the GPU. One command at a time; the assistant explains each. This is
the most "systems administration" any student does in the course, and it is ninety
minutes, once.

- **You know this worked when…** `nvidia-smi` prints a table with **NVIDIA A10** and
  **24576MiB**, and `docker run --rm --gpus all ubuntu nvidia-smi` prints the same table
  from inside a container.

**T2.4 — Ollama on the GPU** (same install as Plan A; it finds the GPU on its own).
`ollama run qwen3.5:4b --verbose`: the same model, the same prompt, the same statistics
block as Plan A phase 1 — and a number roughly ten times larger. **That side-by-side
screenshot is the whole argument for this track.** Then the 30B-A3B coder at Q4 (18.6
GB fits in 24 GB of GPU memory with room for context) — MEASURE[a10-30b-tok-s], expect
40–60 tok/s.

**T2.5 — vLLM for the class.** Ollama serves one person well; vLLM serves thirty. Run
`vllm/vllm-openai` with an AWQ or FP8 build of the 30B-A3B model (≈ 16 GB), point the
*same* Open WebUI at it (it speaks the same `/v1` dialect), and have the class hit it at
once. MEASURE[vllm-concurrency]: aggregate tokens per second with 10 and 30 simultaneous
chats. This is the time-sharing lecture again, now with the hardware that was built for
it.

**T2.6 — The modalities (Week 12 material).** Each is a container and an afternoon:
speech-to-text (`faster-whisper`), text-to-speech (Kokoro), image generation (a Stable
Diffusion / Flux server), vision through `gemma4:e4b` or the Qwen VL models. Open WebUI
has hooks for all four. MEASURE one latency for each. The design students will decide
which of these earns a GPU-hour.

**T2.7 — Turn it off. Every time.** The A10's meter pauses on **Stop**; its disk does
not. For the demo run: **Stop** between sessions, **Terminate** at the end, having first
taken a **custom image** of it (Compute → Custom images → create from instance) so it can
be rebuilt in ten minutes at Week 12 if self-funded. A calendar reminder to stop it is not
optional; it is the second most important line in this document.

- **You know this worked when…** the Instances list shows the GPU instance **Stopped**
  (or gone), and the next day's Cost Analysis shows the GPU line at zero.

## 6. Day 25 — the decision, as coursework

Each student who ran Plan B (and the instructor, for the demo) fills in one page:

| Question | Where the answer comes from |
|---|---|
| What did the month cost, by line? | Billing → **Cost Analysis**, grouped by service and shape; screenshot, redacted |
| What did each dollar buy? | The `bench.py` tables at each size, side by side; tokens per second per dollar per hour |
| What would keeping it cost, three ways? | `cost.py` for: the free size; the size you actually liked; the GPU for the hours you actually used |
| What is the alternative? | A chat subscription (≈ $20/month is the usual reference point); or metered API use — take your month's token count from the UI's usage page and price it against the provider's per-million-token rate. Do the arithmetic; do not quote a forum |
| What is *not* on the bill? | Privacy (nothing left the machine), ownership (it runs when the company's API is down), the device path (your Pi talks to *your* node), and the transcript of how you built it. Say what these are worth to you, in words, not dollars |
| The decision | Shrink to free / keep at $X with a Budget at $Y / GPU on demand at ≈ $Z per session — and *why* |

The honest expected finding: **self-hosting on a paid node is not cheaper than a
subscription for one person.** It is different — private, owned, programmable, and
educational — and a student who can say exactly how much that difference costs per month
has learned the thing this plan is for. The free node (Plan A) remains the sensible
default; Plan B is how you *know* that rather than assume it.

## 7. Open questions, in priority order

1. **ASK-OPERATOR: is the Always Free A1 allowance 4/24 or 2/12 on this tenancy after
   day 30?** Settle it three ways, any one of which is enough: (a) Oracle's *Always Free
   Resources* documentation page, the Compute row, read today and screenshotted;
   (b) **Governance → Limits, Quotas and Usage → Compute**, the A1 core and memory limits
   for the tenancy, which show the trial and the Always Free figures separately;
   (c) what happens to `profcarroll` at 4/24 on or about **10/2**. If the answer is 2/12,
   the Week 3 guide's chapter 3 arithmetic, its "take the whole allowance" argument, and
   the Plan A memory budget all need a revision, and every student needs the day-25
   choice in §6 by Week 7 — this becomes the most urgent item in the course, not an
   elective.
2. ~~MEASURE[trial-a1-limit]~~ **Closed 2026-09-02:** the trial tenancy's regional A1
   service limit is 16 OCPU / 96 GB, so Track 1 fits inside the trial with no upgrade and
   no instructor gate beyond the Budget alert. (Whether 16 / 96 *provisions* is item 4.)
3. MEASURE[gpu-limit-days] — is an A10 obtainable on a fresh Pay-As-You-Go tenancy inside
   the trial window at all? Decides whether Track 2 exists for students.
4. MEASURE[resize-capacity] — does 16/96 provision, or is capacity as scarce as 4/24 was?
5. Everything else marked MEASURE above; each is a row in a table, not a blocker.

## 8. What lands in the repo afterward

- The results tables from both tracks, appended to the Week 11 guide as *"what the
  credit buys"*, with the day-25 page from the demo run as the worked example.
- `examples/week11-self-hosted-ai/cost.py` with its `PRICES` re-checked against the
  console's estimator on publish day, and a vLLM service added to the compose file behind
  a `gpu` profile.
- A short **"Reading your bill"** chapter — Budgets, Cost Analysis, the stop-versus-
  terminate table extended with the GPU column — which belongs in the Week 3 guide's
  chapter 6 regardless of whether anyone runs Plan B, because of question 1 above.
- Shot-list rows for: the Budget form, the Edit-shape dialog at 16/96, `nvidia-smi`, the
  side-by-side `--verbose` blocks, Cost Analysis on day 25, and the Instances list with
  the GPU row **Stopped**. Same redaction rules; Cost Analysis pages also show the
  tenancy name and must be cropped.

---

*Every phase in this plan ends with something you can see — and this time one of those
things is a bill. Read it the way you read `iptables`: list, change, list again.*
