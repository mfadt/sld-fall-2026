# sketchgen — the build day

**Instructor research note · PSAM 5600 B, Fall 2026 · written 2026-09-14**

<!--
STATUS: RECORD of one session, 2026-09-13 ~22:00 EDT to 2026-09-14 ~05:00 EDT
(02:00–09:00 UTC). What was built, what ran for real, what it measured, what broke and
why. Numbers here are measured; MEASURE[...] marks what still is not. Companion to
dossiers/sketchgen-gallery.md (the spec, with §3.5, §3.6, §5.1 and §8.0 measured) and
dossiers/sketchgen-build-plan.md (the packets and their lessons, §12).
-->

One session: a spec, a wireframe, a delegation plan, and then the whole system — built
by an orchestrating model handing packets to executing models, merged by the
instructor, and running unattended on the free node by the end of it. This note is
the record, in the order it happened, with the numbers.

## 1. What existed at the start, and what exists now

At the start: a design note with nothing built, a Playwright chromium build sitting
unused in a cache on the node, and a stuck benchmark artefact from 09-11 that nobody
could explain. At the end:

| | where | state |
|---|---|---|
| The gate | this repo, `examples/week11-self-hosted-ai/sketch-gate/` | six fixtures, deterministic, closes `MEASURE[gate-false-negatives]` |
| The system | `profcarroll/sketchgen`, private | 32 PRs merged, 357 tests, schema at migration 6 |
| The gallery | `profcarroll/sketchgen-gallery`, public, on Pages | 8 entries, one 5-deep line, 24 agent verdicts, 2 human votes, 2 likes |
| The node | `~/sketchgen/` | worker, web UI and sync as user units; app and gallery as clones over scoped deploy keys |
| The write path | a Cloudflare Worker + D1 under a neutral subdomain | GitHub sign-in, votes, likes, views; the node pulls every five minutes |

Nothing in the wireframe is missing from the running UI except cosmetics.

## 2. The order things happened, with what each step measured

**Phase 1, the gate** (spec §3.5, §3.6). Two agents in parallel: fixtures and runner.
The fixtures agent reproduced the §7 audio bug and found it only reproduces on a
secure-context origin; the runner serves each sketch from `http://sketch.localhost/`
through request interception, no socket. Two sampling decisions came from the first
ACCEPT run: read `isLooping()` at the end of the idle window, and call a loop
"advancing" only if it advances between the window's midpoint and its end. Packet 1.3
put the gate behind `delegate.py` with a real 30B run: the first run **failed a correct
fix** on the orchestrator's own brightness threshold and burned the budget; with
`responds(audio)` decided pixel-wise between a tone run and a silent run, the second run
passed in one attempt, 238 s. The rule that produced: an assertion needs a control that
passes before a model is asked (build plan §0).

**Phase 2, the engine.** Schema and state machine; a single-shot executor; a planner
with a closed assertion vocabulary; systemd units and deploy-key generation; the
fenced, pausable worker. The executor comparison (spec §8.0): on one brief, the 30B
produced a passing 65-line sketch with a statement in 68 s; `qwen3.5:4b` produced a Vue
component with no fence in 131 s. The 30B is the executor on this shape.

**Phases 3 and 4.** Publisher, gallery generator, write path, console collector, web
UI, live transcript. Every packet's ACCEPT passed with stubs. The first real end-to-end
job: queued → held in 1 m 45 s (planner 42 s with its model swap, executor 61 s, gate
1.4 s). The first real publish found two integration bugs in 300 green tests (the
generator refusing to render a held entry the publisher must render before the push;
the publisher copying from the temp root); the first real like found two more
(Cloudflare refuses Python's default user agent; a cross-site cookie is never sent, so
the session became a bearer token in the URL fragment).

**Phase 5, the research half.** Pairs with Bradley–Terry per population and an
agreement measure; blinded agent judges with a code-enforced blind list; lineage with
a depth a person must approve. First agent verdict on entries 1 and 2: brief tie, look
A; the instructor's answer to the same pair: entry 2 on both. Agreement 0 of 1, which
is exactly the kind of row §5 exists to collect. The critic's first sentence was about
a sound the sketch did not have, because the template's example sentence said "answer
the bass" and a small model copied the example; `critic-v2` fixed it and its next
sentence was grounded.

**Unattended.** Judging and critiques were scheduled inside the worker's idle cycle
rather than on a second timer, so one process owns the slot. Eighty seconds after the
restart the worker judged a pair, critiqued entry 1 with a grounded sentence, spawned
its child and built it. Over the next forty minutes, with the instructor publishing
from the Held screen, one line grew to generation 4 before the depth rule and the
instructor's rejections stopped it; 24 agent verdicts accumulated on their own.

## 3. What broke, and what each break taught

- **A stuck job.** The planner's reply for one child prompt had no "Brief" heading;
  the exception escaped the loop; the job froze in `planning` while the process went on
  working. Requeued by hand, it failed identically, because the planner's seed was a
  constant. Fix (#32): planner failures are job outcomes with one retry on a
  job-derived seed and a lenient recovery, and a sweep requeues anything stuck for
  thirty minutes. The stuck job was left on the node as the sweep's first real case.
  MEASURE[sweep-first-case]: whether it recovered on the next idle cycle; the session
  ended before the threshold was crossed. `sketchgen db status` will say.
- **Two processes, one file.** Three times a merge changed a service's code while the
  old process kept running: the worker before the lineage merge (a missing lineage
  row, backfilled), the worker before the idle-work merge (a restart that loaded the
  old code because the pull came second), and the web UI before the preview merge.
  Rule: pull, then restart, and say which unit with every PR that touches one.
- **Early merges.** A PR merged before its later commits arrived stranded three
  commits, re-opened as their own PR. Check the merge commit's parent, not the PR's
  commit list.
- **A guard on binary bytes.** The publisher's personal-data scan matched an
  email-shaped sequence inside a PNG and refused a real publish. Scan text only.
- **A publisher that flipped state.** Publishing a kept rejection made it `published`,
  moving it onto the grid; and neither publish nor reject moved the job's row, so the
  queue called public work "held". Both fixed; the tests had enshrined the first.
- **A subdomain with a name.** The Cloudflare account's existing `workers.dev`
  subdomain carried a persona name; the first deploy went live under it for about a
  minute, was taken down, and the subdomain was renamed before the second. The URL is
  the only public string a Worker exposes; check it before the first deploy.
- **A packet without its contract.** The web UI's packet said "the contract below" and
  did not contain it; the agent invented key paths and the combined suite caught it.
- **Pages caches for ten minutes.** Every script or template change needs a hard
  reload until asset URLs are versioned. MEASURE[asset-versioning]: not done.

## 4. Numbers worth keeping

| | value | where measured |
|---|---|---|
| gate, warm launch / page load / per sketch | 0.06 s / 0.25 s / 1.1–1.6 s | spec §3.5 |
| gate with `responds(audio)` (two launches) | ~5 s | spec §3.5 |
| 30B single-shot, 1k prompt | 95 prefill, 25 decode tok/s, 68 s | spec §8.0 |
| planner, `gemma4:e4b`, incl. swap | 30–42 s | worker log |
| one job, prompt → held, one attempt | 1 m 32 s – 1 m 45 s | jobs 1, 4 |
| one job with one repair | 2 m 15 s | job 2 |
| local judge, one pair incl. swap | 63 s first; ~60–90 s in the idle cycle | judgments |
| critic, one sentence | 5 s | critiques |
| console collector, single shot | 156 ms busy node; 10–40 ms with a previous sample | PR #8 |
| first sync pull, node → Worker | under a second; Cloudflare error 1010 for `Python-urllib` | PR #21 |
| Pages build after a push | 1–4 min | observed |

## 5. What is open

MEASURE[sweep-first-case], MEASURE[asset-versioning], MEASURE[critic-quality],
MEASURE[agent-human-correlation] (n = 1 per question; the compare page is the lever),
MEASURE[e4b-as-critic] (24 verdicts, no human counterpart on most pairs yet), and the
two cleanups from the plan: one home for `reject()` (the publisher's now moves the job
too, so the web UI's copy can go), and versioned asset URLs.

The shape is still the 16/96 trial. Everything here runs at 4/24 with fewer cores on
the console and slower jobs; the units do not encode the shape.
