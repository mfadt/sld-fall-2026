# sketchgen — job 166: the sketch that would not finish a frame

**Instructor research note · PSAM 5600 B, Fall 2026 · written 2026-09-15**

> **Dossier.** A development record, kept for the instructor and the models developing
> the course, with its mistakes left in place. Companion to
> [`sketchgen-day-two.md`](sketchgen-day-two.md) (the operator's day),
> [`sketchgen-gallery.md`](sketchgen-gallery.md) (the spec) and
> [`sketchgen-build-day.md`](sketchgen-build-day.md) (the night it was built).

<!--
STATUS: RECORD of one job, 2026-09-14 23:48 to 2026-09-15 00:05 UTC, and its
forensics the following morning. Every number was measured on the node from the job
directory (~/sketchgen/jobs/166/, kept whole, originals renamed), the database, the
worker's journal, and a 60 s instrumented re-run of each attempt in the gate's own
chromium. The fix is live: sketchgen executor prompt executor-v2 and the treatment
rules file both carry a frame budget as of 2026-09-15. MEASURE[...] marks what is not
yet measured.
-->

Day two ended with a system that had generated over 160 entries unattended and a list of
things that were open. This is the first job that did what the spec said the design
was for: it produced a failure that no reviewer would have caught, the gate's record
made the failure legible hop by hop, and the evidence changed the harness. It is also
the first time the gate itself was found blind to something, and the blindness was
measured before it was fixed.

## 1. What happened, in the order it happened

| UTC | step | what the record says |
|---|---|---|
| 23:48:02 | idle critique of entry 112 (`gemma4:e4b`, critic-v2) | *the same complex data flowing through a digital network, and this time the glowing grids are rendered as volumetric particle fields* |
| 23:48:32 | job 166 claimed; rules file **control** (inherited from the parent) | |
| 23:49:09 | planned (planner-v1) | brief: *"…filled with **thousands of glowing particles** forming **volumetric**, interconnected grids and abstract tendrils of light … **highly detailed** … the **overwhelming scale** of global data transmission"*; assertions `motion(idle)`, `uses(webgl)` |
| 23:50:30 | attempt 1 gated, exit 1 | `depth is not defined` at setup — a variable the sketch never declared; nothing drew |
| 23:51:13 | attempt 2 gated | the gate never returned |
| 00:01:13 | worker's 600 s subprocess timeout fired | evidence to the next attempt: *"gate did not finish and wrote no report.json"* — a sentence with no cause in it |
| 00:05:26 | attempt 3 gated, exit 0 after **209 s** | entry 165 created, held, generation 1 of entry 112 |
| later | the instructor opened entry 165 from the Held page | the laptop's browser tab ran out of memory |

Entry 112, the parent, is *a broadcast graphics package for a TV network in 2010* —
published, 105 lines, one attempt, 86 s wall. Three hops later its child could not
draw a frame in under a second.

## 2. The escalation, hop by hop

Each stage of the pipeline is a model reading prose and writing prose, and each one
made the picture bigger:

1. the **critic** turned "glowing linear grids" into "volumetric particle fields";
2. the **planner** turned "volumetric particle fields" into "thousands of glowing
   particles … highly detailed … overwhelming scale";
3. the **executor** turned the adjectives into an object count.

Nothing in the chain said what a frame may cost. The control rules file is the class
repo's own `AGENTS.md`, which says nothing about p5 by design; the treatment file's one
size rule is "keep `sketch.js` under ~150 lines", which is about source length, and all
three attempts were under 82 lines. The executor prompt described the gate, which
"cannot see what the sketch depicts, only whether the canvas changed" — true, and read
as a licence.

## 3. What each attempt cost, measured

Each attempt's `sketch.js` was re-run for 60 s in the gate's own headless chromium
(SwiftShader, no GPU, 1280×900, p5 1.11.3), with p5's `line()` and `redraw()` wrapped to
count calls and time frames, and the browser process tree's RSS sampled once a second.

| attempt | particles | `push`/`translate`/`sphere`/`pop` per frame | pair loop per frame | `line()` per frame | ms per frame | frames in 60 s | browser RSS | gate |
|---|---|---|---|---|---|---|---|---|
| 1 | 5,000 | 5,000 | 500k `dist()` | — | — | 0 | 615 MB | exit 1 at setup |
| 2 | 5,000 | 5,000 | **12.5M** `dist()` | **118,481** | **9,800** | 6 | 1,404 MB | 150 frames ≈ 25 min; killed at 600 s |
| 3 | 2,000 | 2,000 | 2M `dist()` | 19,493 | 1,093 | 55 | 1,137 MB | exit 0 in 209 s |

The median gate run across all 225 attempts on the node is **2.0 s**. Attempt 3 took a
hundred times that and passed, because the gate measures whether pixels change and not
what a frame costs; the worker's 600 s timeout is the only ceiling and attempt 3 slid
under it. Attempt 2 is the same code with more particles, on the other side of the
ceiling.

The crash was not on the node. p5's WEBGL `line()` is immediate mode: every call builds
and uploads its own vertex buffers, so 118,481 calls a frame is 118,481 buffer
allocations a frame. In the gate that costs time; in a real browser tab, unseeded and at
full speed, it costs memory until the browser or the OS kills the tab. Two things were
checked and ruled out: the worker's `subprocess.run(timeout=600)` does **not** leave
chromium behind (re-tested with a 20 s timeout: zero chrome or playwright processes 10 s
later), and there is no kernel OOM line in the node's journal for the window. The
node's cost was bounded at 1.4 GB; the machine that ran out of memory was the viewer's.

## 4. Against p5's own guidance

The p5.js wiki page *Optimizing p5.js Code for Performance* and the `buildGeometry()`
reference say, in order:

| p5 says | attempts 2 and 3 did |
|---|---|
| target a consistent 30–60 FPS | 0.1 FPS and 0.9 FPS |
| compare squared distances rather than `dist()` | `dist()` with a square root on every pair |
| front-load work into `setup()`; do not allocate in `draw()` | a `push`/`translate`/`sphere`/`pop` block per particle per frame; attempt 1 also a `createVector()` per particle per frame |
| "creating a p5.Geometry object once and then drawing it will run faster than repeatedly drawing the individual pieces" | thousands of individual lit `sphere()` meshes at default 24×16 detail |
| use native JS in hot loops | p5 wrappers throughout the N² loop |

Two other jobs on the node are the same failure at lower intensity, found by sorting
every gate report by wall time: job 45 calls `filter(BLUR)` — a full-canvas shader pass
— twelve times per frame inside a loop, and took **504 s** to pass; job 43 took 120 s.
Nobody noticed either, because the gate said yes.

## 5. What changed

**The entry.** All three attempt directories now hold the same bounded rewrite of the
brief: 1,500 particles in one `beginShape(POINTS)` cloud drawn twice for a glow,
neighbours found through a spatial hash and drawn as one `beginShape(LINES)` capped at
900 segments a frame, four tendril curves, `frameRate(30)`, no `sphere()` and no
per-particle `push()`/`pop()`. The originals are kept beside it as
`sketch.unsafe.js.txt`; the `.gate/` evidence directories are untouched.

| | attempt 3 as written | neutralised |
|---|---|---|
| ms per frame, headless, no GPU | 1,093 | 15 |
| frames in 60 s | 55 | 1,799 |
| gate `total_s` | 208.8 | 5.4 |
| verdict | pass | pass, console clean |

**The harness.** The executor prompt is now `executor-v2`, with a "frame budget"
section that both arms of the A/B receive: at most ~2,000 shape calls a frame in 2D and
~300 in WEBGL, a particle is a point or a `vertex()` and never a `sphere()` block, no
all-pairs loop over the same array, lines and points batched into one shape per frame in
WEBGL, no full-canvas pass inside a loop, allocate in `setup()`, any growing array
capped. The treatment rules file carries a longer version of the same section with the
worked reading of "thousands of particles" as a point cloud. The version bump means
every entry from here records which prompt it was written under.

**The record.** `~/sketchgen/jobs/166/forensics.md` on the node holds the same
numbers beside the job, per the operations rule that the job directory is the
canonical record and the database only points at it.

## 6. What this validates, and what it does not

The spec's claim (§3) was that the gate is the whole design: a deterministic check,
written before the work, whose evidence feeds the next attempt. Job 166 is the case
for it. The failure was invisible to a reviewer — the statement the model wrote for
attempt 3 is fluent, on brief and true — and would have been invisible to a sighted
critic too, since `gate.png` looks fine. What made it findable was that every hop left
its text in one directory: the critic's sentence, the brief, three prompts, three
responses, three gate reports, the job log. The escalation could be read rather than
guessed, and the cost could be measured rather than argued.

What it does not validate is the gate as it stands. The gate answered the question it
was asked and was never asked about cost. A 209 s pass and a 600 s hang are both
"the gate did not object", and the hang fed the next attempt a sentence with no cause in
it, which is the repair loop's known weakness from day two — "the repair loop cannot
read its own error" — in a new form.

## 7. What is open

- `MEASURE[frame-cost-ceiling]` — the gate has no per-frame time ceiling. It should
  fail fast, with the frame time in the evidence ("frame 12 took 9,800 ms; the budget
  is 100 ms"), rather than let the worker's 600 s timeout produce a report-less
  attempt. The gate already times its own idle window; the number exists and is not
  read.
- `MEASURE[budget-effect]` — does executor-v2 move the distribution of gate
  `total_s`? Before 2026-09-15 the median is 2.0 s and the tail is 504 s over 225
  attempts. The same query a week later is the answer.
- `MEASURE[control-arm]`, from day two, is now confounded a second way: the treatment
  file carries the budget twice (its own section and the executor's) and control once.
  If the arms are meant to differ only by the rules file, the treatment section should
  be trimmed back to the p5-specific detail the executor version leaves out.
- The entry-page and Held-page previews run any held sketch unseeded at full speed in
  the operator's browser. A sketch that hangs the gate should not be previewable
  without a warning; the gate's `total_s` is enough to draw one.
- The critic and the planner both amplify. A brief that says "thousands" is a brief
  the executor will obey. Whether the planner should carry the budget too, so that it
  writes "a field of particles" rather than a count, is a prompt change and a
  `MEASURE`, not a decision to make from one job.
