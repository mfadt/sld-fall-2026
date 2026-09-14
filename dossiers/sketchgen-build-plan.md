# sketchgen — delegation plan for the build

**Orchestration note · PSAM 5600 B, Fall 2026 · written 2026-09-13**

<!--
STATUS: PLAN. Companion to dossiers/sketchgen-gallery.md rev. 1 (the spec, PR #56) and
the click-through wireframe. Pre-installs in §2 were done on the node on 2026-09-13 and
checked; nothing else is built. Written for the orchestrating model (Claude Fable 5.1)
to hand task packets to executing agents (Claude Opus 5), and for the instructor to
read what those agents will be told.

Conventions:
  ASK-FIRST     the instructor said to ask before doing this. Do not infer consent.
  ACCEPT        a deterministic check the orchestrator runs itself before a packet is
                marked done. An agent's own claim of success does not count.
  MEASURE[...]  as in the spec; a number the build produces rather than guesses.
-->

## 0. How this document is used

**Roles.** The orchestrator is a Claude Code session on the instructor's laptop with the
SSH tunnel up (`ssh sld-cloud`, `preview` on 8080). It hands each packet in §5 to a fresh
Opus 5 agent through the Agent tool, verbatim, together with §1 and the files the packet
names. It runs the packet's ACCEPT itself. It never lets an agent advance a phase.

**Why packets, not a brief.** The delegation dossiers measured a free model endorsing 1
in 5 broken diffs, stably, and the fix was a test written before the work starts. The
same rule applies one level up: every packet here has an ACCEPT written before any agent
sees it, and the orchestrator is the one who runs it. A packet without an ACCEPT is not
ready to hand out.

**Added 2026-09-14, from packet 1.3 (spec §3.6): an ACCEPT that asserts something about
a model's output must come with a control that passes it before any model is asked.**
The first 1.3 run failed a correct fix on the orchestrator's own threshold and spent the
whole budget on it; `delegate.py`'s closing line, "a contradiction between them is
indistinguishable from a hard task", is the reason. A control costs a minute and is the
only thing in the loop that can tell a wrong test from a hard task. Packets 2.2, 2.5, 5.1
and 5.2 below inherit this rule: their ACCEPTs name a control first.

**Where agents run.** Agents work in the laptop session, editing a git checkout and
reaching the node over `ssh sld-cloud`. Code that runs on the node is deployed by `git
pull` into `~/sketchgen/app` or `scp` into `~/sketchgen/`; nothing is edited in place on
the node. Agents that need the model must fence the slot first (§1).

**Order.** Phases follow the spec's §10 build order. Each phase ends with a gate the
orchestrator runs (§7). Phase 1 alone leaves the course better off; stopping there is a
valid outcome.

## 1. Ground rules — copied into every packet, verbatim

```
RULES FOR THIS TASK (PSAM 5600 sketchgen build)

Repository norms
- Branch, then pull request. Never push to main. One PR does one thing.
- Every commit ends with:  Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
  (name the model actually doing the work; this is course policy, ATTRIBUTION.md).
- No personal data anywhere: GitHub usernames only. No emails, real names, IPs,
  internal hostnames, or sslip.io names in code, fixtures, logs, or commit messages.
  The node is "the node" or "sld-cloud" in prose; never its instance hostname.

Node rules (ssh sld-cloud)
- Bind 127.0.0.1 only. Nothing you write listens on 0.0.0.0.
- Do not touch /etc/systemd/system/ollama.service.d/, do not restart ollama, do not
  `ollama pull` or `ollama rm`. The service settings are deliberate (node-harness.md).
- Before any request to Ollama: fence the slot. Refuse and report if
  `pgrep -af opencode | grep -v pgrep` finds a session or `ollama ps` shows a model
  you did not load. One inference slot; a second client makes both 9x slower and
  the numbers worthless (node-16x96-first-day.md §6).
- Never start a long-lived process from a tool call; it dies with the call (§7 of the
  same dossier). Long-lived means a systemd --user unit, and creating one is ASK-FIRST.
- sudo only for what §2 of the plan already did. Any new apt install is ASK-FIRST.
- git init before pointing anything with bash access at a directory. rm has no undo.
- Timestamps in logs and filenames are UTC and say so. The node is UTC; the laptop is
  EDT; two files about one event can disagree by four hours.

Code rules
- Python 3.12, stdlib only, plus playwright inside ~/sketchgen/.venv. No frameworks,
  no npm, no new dependencies without asking.
- Every script has --help, exits 0 on success, 1 on failure, 3 on refusal (the
  delegate.py convention), and prints machine-readable output under --json.
- Deterministic where the spec says deterministic: seeds fixed, clock frozen, same
  input gives byte-identical output. The ACCEPT will run it twice.
- Do not build smoke tests, demo scripts, or "quick checks" beyond the packet's
  deliverable. Those are ASK-FIRST for the instructor. Say what you would test.

Report back, in this order, under 300 words
1. What you built, as paths.
2. The ACCEPT command from your packet and its exact output, unedited.
3. What you could not do, and why, in one sentence each.
4. Any number you measured (launch time, tokens, seconds), with the UTC time and
   whether the slot was free.
5. Nothing else. No summary of the codebase, no recommendations unless asked.
```

## 2. Environment, as checked on 2026-09-13

| | state | source |
|---|---|---|
| Node | `sld-cloud`, Ubuntu 24.04 aarch64, A1.Flex **16 OCPU / 96 GB**, trial credit until ~10/1 | first-day §2 |
| Ollama | 0.34.0; drop-in: `NUM_PARALLEL=1`, `MAX_LOADED_MODELS=1`, `KEEP_ALIVE=30m`, `CONTEXT_LENGTH=32768` | checked |
| Models on disk | `qwen3-coder:30b-a3b-q4_K_M`, `gemma4:e4b`, `gemma4:26b`, `qwen3.5:{0.8b,4b,9b}`, `qwen3:{8b,14b}`, `qwen2.5-coder:7b`, `nomic-embed-text` | `ollama list` |
| Slot | routinely held by interactive OpenCode sessions for an hour at a time; assume busy | checked twice today |
| **`~/sketchgen/.venv`** | **created today.** Python 3.12.3, `playwright==1.62.0` | done |
| Browser | `~/.cache/ms-playwright/chromium-1234` + `chromium_headless_shell-1234`, 984 MB, installed 09-11 by an `npx` run of playwright-core 1.62.1. The Python 1.62.0 binding **reuses it, no download**. Launch + render of a canvas page from Python: **0.66 s** (page-cache state unknown; first data point for MEASURE[playwright-arm64]) | done, `~/sketchgen/pwcheck.py` |
| **`sqlite3` CLI** | **installed today**, 3.45.1; Python's `sqlite3` module 3.45.1 | done |
| `node` | v20.20.2 under nvm, not on a non-interactive PATH; not needed | checked |
| `Linger` | yes for `ubuntu`; one user unit already runs (`openclaw-gateway`) | checked |
| sudo | `NOPASSWD:ALL` from cloud-init | first-day §5 |
| Disk | 32 GB free of 140; 72 GB models, 1 GB browser | checked |
| Rules files for the A/B | `~/p5-bench/control/AGENTS.md`, `~/p5-bench/treatment/AGENTS.md`; the treatment file already states the p5.sound and user-gesture rules | checked |
| The §7 sketch | `~/sketches/091326/{index.html,sketch.js}` — the audio-without-gesture bug, kept | checked |
| `bench.py` | `~/bench/bench.py`, and in this repo under `examples/week11-self-hosted-ai/` | repo |
| `delegate.py` | `examples/week13-delegation/delegate.py`; `--test` required; exit 0/1/2/3; identifies the test file from the command and snapshots it for tamper detection | repo |
| Existing fence | `~/p5-bench/p5-bench.sh` lines 18–27: `pgrep -af opencode`, refuse with a message | checked |

Not done, and ASK-FIRST: creating the two repositories (§3), generating a deploy key,
any systemd unit, any crontab, any apt install, the first real model run.

## 3. Repositories and layout

| repo | holds | who creates |
|---|---|---|
| this one, `mfadt/sld-fall-2026` | **Phase 1 only:** `examples/week11-self-hosted-ai/sketch-gate/` — the gate, its fixtures, its README | exists |
| `sketchgen` (app) | phases 2–5: queue, worker, planner, executor, gallery generator, web UI, judges. Checked out on the node at `~/sketchgen/app` | instructor, ASK-FIRST; private or public is the instructor's call |
| `sketchgen-gallery` (Pages) | `e/<id>/{index.html,sketch.js,strip.png,meta.json,statement.md}` plus the generated index, compare and lineage pages. **Public by construction.** The node pushes with an ed25519 deploy key scoped to this repo, write access, nothing else | instructor creates, ASK-FIRST; the key is generated on the node by packet 3.2 |

App repo layout the packets assume:

```
sketchgen/
  sketchgen/            package: db.py  worker.py  executor.py  planner.py
                                 gate/ (vendored copy of phase 1, or a submodule)
                                 gallery.py  publish.py  web.py  console.py
                                 judge.py  pairs.py  lineage.py
  migrations/           001_init.sql …
  prompts/              executor.md  planner.md  judge.md   (versioned; ids in entries)
  systemd/              sketchgen-worker.service  sketchgen-worker.timer
  tests/                unit tests with stubbed model and stubbed browser
  bin/sketchgen         one CLI:  db init | worker --once | publish <id> | web | judge
```

## 4. Decisions the instructor makes, and when

| decision | default the packets assume | needed before |
|---|---|---|
| DECIDE[audio-policy] | fake audio device in the gate; entry says so | 1.2 |
| repo names and org | `sketchgen`, `sketchgen-gallery` under the instructor's account | 2.1, 3.2 |
| DECIDE[credential-model] | **B** — no paid key on the node; `needs-laptop` state | 2.3 |
| default executor | `qwen3-coder:30b-a3b-q4_K_M`, with `MEASURE[executor-at-96gb]` re-run in 2.2 | 2.2 |
| DECIDE[publication-gate] | hold for a person | 3.2 |
| licence on entries | CC BY 4.0, attribution line generated from provenance | 3.1 |
| web UI port | 8081 on 127.0.0.1 (8080 is `preview`) | 4.2 |
| DECIDE[lineage-depth] | 3, then waits for a person | 5.3 |
| DECIDE[gallery-backend] | free-tier edge worker + store behind GitHub OAuth, username only; node pulls, never listens | 3.3 |
| who the paid judge is | the laptop's Claude Code session, claiming pairs over ssh | 5.2 |

## 5. Work breakdown — the packets

Each packet is handed out as: the block in §1, then this packet, then the named files.
Sizes are the orchestrator's estimate of one Opus agent's work, not a promise.

### Phase 1 — the gate, standalone, in this repo

**1.1 Fixtures.** *Goal:* six minimal p5 sketches with known verdicts, so the runner is
tested against reality, not against itself. *Inputs:* `~/sketches/091326/` (the §7
sketch), `~/p5-bench/treatment/index.html` (a correct index), spec §3. *Deliverable:*
`sketch-gate/fixtures/<name>/{index.html,sketch.js}` for `good-motion`,
`good-static-noloop` (calls `noLoop()`), `bad-missing-p5sound` (uses `p5.AudioIn`, no
addon tag), `bad-audio-no-gesture` (the §7 sketch, verbatim, hostname-free),
`bad-console-error` (throws in `draw()`), `bad-frozen` (draws once, never calls
`noLoop()`), and `fixtures/expected.json` mapping each to the fixed-check results it must
produce. p5 pinned from cdnjs at one version throughout. *ACCEPT:* `python3 -c` loads
`expected.json`; six directories; `grep -L noLoop` matches only the two it should; no
hostname string anywhere (`grep -r instance- fixtures` empty). *Do not:* write the runner.
*Size:* small.

**1.2 Runner.** *Goal:* `sketch_gate.py` — the fixed checks and the assertion vocabulary
from spec §3.1–3.2, Playwright sync API, chromium from the cache. *Inputs:* spec §3, the
1.1 fixtures and `expected.json`, `~/sketchgen/pwcheck.py` for the launch idiom.
*Deliverable:* `sketch_gate.py <dir> [--assert motion(idle) …] [--seed N] [--out DIR]
[--timeout S] [--json]`; writes `gate.png`, `strip.png` (four frames), `console.log`,
`report.json`; exits 0 pass / 1 fail / 3 refused (no browser, bad assertion word).
Fixed checks: console/exception capture; `frameCount` advancing unless `isLooping()` is
false; `p5.sound` present when the source references `p5.AudioIn|p5.FFT|p5.Oscillator|
loadSound`; `getAudioContext().state` after the click probe; seeds and frozen clock via
`add_init_script` before p5 loads. Assertions: `motion(idle)`, `responds(click)`,
`responds(drag)`, `responds(audio)` with a generated 440 Hz WAV on the fake device,
`uses(webgl)`, `size(w,h)`, `no_motion`. Frame difference computed in-page from
`getImageData`, not by PNG comparison. *ACCEPT:* for every fixture, the exit code and the
fixed-check results equal `expected.json`; run twice on `good-motion`, `sha256sum
gate.png` identical; whole fixture set under 60 s; `--assert bogus()` exits 3 with a
one-line reason. *Do not:* call any model; start a server; write a p5 sketch beyond the
fixtures. *Size:* the largest packet in the plan; consider splitting fixed checks (1.2a)
from assertions (1.2b) if the first report comes back partial.

**1.3 Gate as `delegate.py --test`.** ASK-FIRST: this is a smoke test and it spends a
real model run. *Goal:* prove the gate is a test in `delegate.py`'s sense. *Inputs:*
`examples/week13-delegation/delegate.py`, fixture `bad-audio-no-gesture` in a scratch
`git init` copy on the node. *Deliverable:* one run of `delegate.py --test "python3
sketch_gate.py . --assert responds(audio)" "make the audio start on a user gesture"`
with `--model qwen3-coder:30b-a3b-q4_K_M`, slot fenced, and the packet JSON it emits.
*ACCEPT:* `delegate.py` did not warn that it could not identify a test file (if it does,
1.2 must name the gate script so `snapshot_tests` finds it, and 1.3 re-runs); exit 0 or a
documented 1; the diff touches `sketch.js` only. *Size:* small, but blocks on a free slot.

**1.4 README and dossier addendum.** *Goal:* a student can run the gate on their own
sketch in three commands, and the spec's measurements are updated. *Deliverable:*
`sketch-gate/README.md` in the guide's voice with a "You know this worked when…";
an addendum to `dossiers/sketchgen-gallery.md` closing MEASURE[playwright-arm64] with
cold and warm launch numbers from 1.2's runs and confirming MEASURE[gate-false-negatives]
closed by `good-static-noloop`. *ACCEPT:* orchestrator follows the README on the node
against `~/sketches/091326` and gets exit 1 with the AudioContext line in the report.

### Phase 2 — queue and worker, in the app repo

**2.1 Schema and CLI skeleton.** *Deliverable:* `migrations/001_init.sql` with tables
`jobs` (state machine: queued, planning, executing, gating, repairing, needs-laptop,
held, published, rejected, failed), `attempts` (one row per execute+gate, with prompt
and response token counts, seconds, gate report path, source path), `entries`,
`judgments`, `lineage`; `bin/sketchgen db init|status`; `db.py` with typed helpers.
*ACCEPT:* `sketchgen db init` on a temp path then `sqlite3 … .schema` shows the tables;
inserting a job and walking every legal transition through `db.py` passes a unit test
that also rejects one illegal transition. *Size:* small.

**2.2 Single-shot executor.** *Goal:* one prompt in, `sketch.js` + `index.html` +
statement out, via `/api/generate` with `num_ctx` 8192, thinking off, the rules file as
the system prompt, response parsed from fenced blocks, token counts and durations kept
from Ollama's response. *Inputs:* `prompts/executor.md` (agent writes v1),
`~/p5-bench/{control,treatment}/AGENTS.md`. *Deliverable:* `executor.py` with a `--stub
FILE` mode that replays a saved response. *ACCEPT:* unit tests on three saved responses
(clean, code-only-no-statement, two-fence-order-swapped) produce the expected files; a
malformed response exits 1 with the raw text saved, never a crash. **The first real
call is ASK-FIRST** and, when approved, also re-measures MEASURE[executor-at-96gb]: the
30B against `qwen3.5:4b`, same prompt, same fixture brief, slot fenced, both numbers
reported. *Size:* medium.

**2.3 Worker.** *Goal:* the loop — claim the oldest queued job, fence the slot, plan
(2.5), execute (2.2), gate (phase 1), repair up to N with the evidence text from spec
§3.3, move to `held` or `failed`, record everything. `--once` runs one job and exits.
Backs off when fenced. Honours a `control` row in the DB: `pause` finishes the attempt
in flight then releases the slot, `stop` aborts it and re-queues the job, `resume`
clears it; the state survives a worker restart. *ACCEPT:* with executor and gate stubbed, `worker --once` on a
queued job walks queued → executing → gating → repairing → gating → held in the DB and
writes one attempt row per gate run; with the fence tripped (a fake `opencode` process
name), it exits 3 and touches nothing; with `control=pause` set mid-run it finishes the
attempt and stops, and with `stop` the job is queued again with no attempt row lost. *Do not:* create the systemd unit. *Size:* medium.

**2.4 systemd user unit and timer.** ASK-FIRST to install; writing the files is not.
*Deliverable:* `systemd/sketchgen-worker.service` (Type=simple, runs `worker`, restarts
on failure, `Environment=` for paths, no secrets) and a timer if the instructor wants a
drip rather than a daemon; `bin/sketchgen install-unit` that copies and `daemon-reload`s
under `--user`. *ACCEPT:* `systemd-analyze --user verify` clean; after approved install,
`systemctl --user status sketchgen-worker` active and a log line with a UTC timestamp.

**2.5 Local planner.** *Goal:* `gemma4:e4b` turns a prompt into a brief and an
assertion list drawn only from the runner's vocabulary. *Deliverable:* `planner.py` with
`prompts/planner.md` v1 and a validator that rejects any word not in the vocabulary
(the model does not get to invent assertions). *ACCEPT:* on five saved model outputs,
including one with a made-up assertion and one with none, the validator does the right
thing; the real call is ASK-FIRST and costs a model swap (`MAX_LOADED_MODELS=1`).

### Phase 3 — gallery and publication

**3.1 Static generator.** *Deliverable:* `gallery.py` renders `e/<id>/` from an entry
row and its attempt directory, plus `index.html`, `failed.html`, per-line pages, using
`string.Template`; meta.json carries the full spec §7 provenance including statement,
source commit, seed, rules file. *ACCEPT:* generates from three fixture entries (one
failed-kept) into a temp dir; every page validates as HTML by a stdlib parser with no
unclosed tags; `grep -r` for an email pattern and for `instance-` is empty.

**3.2 Publisher and deploy key.** ASK-FIRST for the key and the first push.
*Deliverable:* `publish.py`: commit the entry directory to the gallery checkout and push
with `GIT_SSH_COMMAND` pointing at the deploy key; `sketchgen publish <id>` moves
held → published only on push success. *ACCEPT:* dry-run mode shows the commit it would
make; after approval, one entry appears on the Pages URL and the DB row records the
commit hash the site shows.

**3.3 Gallery write path.** ASK-FIRST to create the service; writing it is not.
*Goal:* the one place the static site can write: compare votes, likes, view beacons,
behind GitHub OAuth that stores the username and nothing else. *Deliverable:* a small
edge worker (per DECIDE[gallery-backend]) with three endpoints and a pull endpoint the
node's worker reads on its schedule; `sync.py` on the node that pulls into the DB.
*ACCEPT:* a vote, a like and a view posted with a test identity appear in the node DB
after one `sync.py` run; the stored identity is a username string only (a unit test
greps the schema and a sample row for `@` and for anything that is not the username);
the node opens no listening port (`ss -ltn` unchanged).

### Phase 4 — web UI, on 127.0.0.1:8081

**4.1 Console collector.** *Deliverable:* `console.py` returning one JSON document from
`/proc/stat` (per-core), `/proc/meminfo`, `free`, `df /`, `/proc/loadavg`, top three by
CPU from `/proc/*/stat`, `ollama ps` via `/api/ps`, the fence state, and the DB's
odometer and funnel counts; no sudo. *ACCEPT:* runs on the node in under 200 ms; every
field on the wireframe's Console screen has a source key in the JSON.

**4.2 Server and pages.** *Deliverable:* `web.py` on `ThreadingHTTPServer`, bound
127.0.0.1, routes for console, queue, new job (POST creates a queued row), job detail,
held (publish/reject buttons call 3.2 / update state), and the **pause / stop now /
resume** control on every page's header, writing the `control` row 2.3 reads. No
framework, no JS build.
*ACCEPT:* starts under `--once-for-test` on a random port, `curl` each route 200, POST
creates a job, POST to the control route flips the DB row and the header shows the new
state on every page, and it exits; running it as a service is ASK-FIRST.

**4.3 Live transcript.** *Deliverable:* an SSE endpoint tailing the job's log;
the job page renders it. *ACCEPT:* `curl -N` shows events appended as a test writer
appends lines.

### Phase 5 — judgment and lineage

**5.1 Pairs and scores.** *Deliverable:* `pairs.py` picks pairs (same seed, both
published, balanced by rules file), records human answers to the two questions, fits
Bradley–Terry per population in stdlib; the compare page and gallery scores. *ACCEPT:*
on a synthetic set with a known ordering the fit recovers it; the agent column is empty
until 5.2 exists and the page says why.

**5.2 Agent judges.** *Deliverable:* `judge.py`: the local judge (`gemma4:e4b`, image +
identical questions via `/api/chat`), blind to human scores and producing model; a
`needs-laptop` claim protocol for the paid judge (the laptop session runs `sketchgen
judge --claim` over ssh). ASK-FIRST for the first real run of either. *ACCEPT:* the
judge prompt contains no field that could carry the human score or the producing model
(a unit test greps the rendered prompt); verdicts store model id, prompt version, and
artefact hashes.

**5.3 Lineage.** *Deliverable:* `lineage.py`: a critique becomes a child job with
`parent`; depth counted; at DECIDE[lineage-depth] the child is created in `held` and
waits. The lineage page from 3.1 renders the line. *ACCEPT:* three generations from one
root in a stub run; the fourth is created held; the page shows all four.

## 6. What can run in parallel

- Phase 1: **1.1 and 1.2 together**, after the orchestrator writes `expected.json`'s
  schema in one paragraph both packets receive. 1.3 waits on both and on a free slot.
  1.4 last.
- Phase 2: 2.1 first, alone. Then **2.2, 2.4, 2.5 together**. 2.3 after 2.2 and 2.5.
- Phases 3 and 4 in parallel after phase 2; within 3, 3.3 is independent of 3.1 and
  3.2; within 4, 4.1 and 4.2 together, 4.3 after.
- Phase 5 last, 5.1 before 5.2 and 5.3.

Never two packets that both need the slot at once, and never any packet that needs the
slot while an interactive session holds it. The orchestrator checks `pgrep -af opencode`
and `ollama ps` before handing out 1.3, 2.2-real, 2.5-real, 5.2-real.

## 7. Phase gates the orchestrator runs

| after | the orchestrator itself does | advances only if |
|---|---|---|
| 1 | runs the gate on `~/sketches/091326` and on `good-static-noloop`; runs `good-motion` twice | 1 and the AudioContext line; 0; identical PNG hashes |
| 2 | `worker --once` against a stubbed executor on the node, then reads the DB | every state transition has a row and a UTC time; no process left behind (`pgrep -f sketchgen` empty) |
| 3 | opens the Pages URL for one held→published entry | the page's commit hash equals the DB's; `sketch.js` link serves the same bytes as the iframe |
| 4 | `curl` the console JSON while the slot is busy and while it is free; flip the control to pause during a stubbed job | the fence field flips; the job finishes its attempt and the worker stops; no listener on 0.0.0.0 (`ss -ltn`) |
| 5 | votes on five pairs, then reads the agent column | agent verdicts appeared only after both answers; judge prompt contains no human score |

## 8. Measurements the build produces

| MEASURE | closed by | how |
|---|---|---|
| playwright-arm64 | 1.2 / 1.4 | cold vs warm launch from `report.json` timings |
| gate-false-negatives | 1.2 | `good-static-noloop` passes |
| executor-at-96gb | 2.2 (real run) | 30B vs 4B on one brief, same slot state |
| job-wall-time | 2.3 in service | attempts table, first fifty jobs |
| cost-per-sketch | 4.1 | odometer × `cost.py` rate, both shapes |
| e4b-as-critic | 5.2 | agreement with the paid judge on the same pairs |
| agent-human-correlation | 5.1 + 5.2 | Bradley–Terry per population, first hundred pairs |
| agents-md-ab | 2.2 + 5.1 | rules-file column against gate pass rate and scores |

## 9. Timebox

The trial shape ends about 10/1. Phase 1 is the only phase that needs nothing the
16/96 shape provides, and it is the one with course value on its own. Phases 2–3 are
worth having before the shrink so the 4/24 behaviour can be tested for one night before
it is the only behaviour. Phases 4–5 are fine at 4/24; the console will simply show
fewer cores.

## 10. The ASK-FIRST list, in one place

Creating either repository. Generating the deploy key. Creating the gallery write
service (3.3) or its OAuth app. Installing or starting any
systemd unit or crontab. Any apt install. The first real model call in each of 1.3,
2.2, 2.5, 5.2. Any smoke test, demo, or check that is not a packet's named ACCEPT.
Running the web server as anything but `--once-for-test`. Anything that would put a
paid-model credential on the node, which this plan never does.

## 12. Status, 2026-09-14: built through phase 5, one entry live

Written at the end of the build day, for the record. Everything below happened between
2026-09-13 ~22:30 and 2026-09-14 ~07:00 EDT (02:30–11:00 UTC), one orchestrating session
handing packets to Opus agents, with the instructor merging.

**What exists.** Phase 1 in this repo (`examples/week11-self-hosted-ai/sketch-gate/`,
PR #58). Phases 2–5 in `profcarroll/sketchgen`: schema and state machine (#1), single-shot
executor (#2), planner (#3), systemd unit and keys (#4), publisher (#5), worker (#6),
gallery write path (#7), console collector (#8), gallery generator (#9), operator web UI
(#10), live transcript (#11), publisher fixes (#12, #13), tagline and `publish-index`
(#14), the rejections rename (#15), pairs and Bradley–Terry (#16), lineage (#17), blinded
agent judges (#18). 308 tests at the top of the stack, green on the laptop's 3.14 and the
node's 3.12. The gallery is public at `https://profcarroll.github.io/sketchgen-gallery/`
with entry 1 on it.

**What ran for real.** Packet 1.3: the 30B fixed the §7 audio sketch behind the gate as
`delegate.py --test` in one attempt, 238 s (spec §3.6). Packet 2.2: one brief, two
executors — the 30B passed the gate in 68 s, the 4B emitted a Vue component with no fence
(spec §8.0). The first end-to-end job on the installed worker: queued → held in 1 m 45 s
(planner 42 s including its model swap, executor 61 s, gate 1.4 s), rules file drawn at
random to `control`. The first real publish: two integration bugs surfaced and were fixed
before the push (#13), then entry commit + index commit, Pages built on the first try.

**Deployed on the node.** `~/sketchgen/app` is a clone over a read-only deploy key;
`~/sketchgen/gallery` a clone over a write-only one, committing under a GitHub no-reply
identity; `~/sketchgen/.venv` with Playwright reusing the cached chromium; the real DB and
jobs directory; the `sketchgen-worker` user unit enabled in daemon mode, fenced and
pausable from the operator UI.

**Lessons the plan should carry.** (1) §0's control rule, from packet 1.3. (2) A packet
that says "the contract below" must contain the contract: packet 4.2's did not, the agent
invented key paths, and the combined suite caught it — the orchestrator's error, fixed by
resuming the agent with the real contract. (3) Parallel packets that each add a CLI
subcommand collide in one file; the discovery hook in `sketchgen/cli/` (added on #6) ended
that. (4) A PR can be merged before its later commits arrive; #12 was, and three commits had
to be re-opened as #13 — check the merge commit's parent, not the PR's commit list.
(5) The first real run of anything finds what stubs cannot: the generator refusing to
render a held entry that the publisher must render before the push; the publisher
copying the wrong directory; a static site with no way to update its own index. Each was
a one-commit fix once seen, and none was visible in 300 green tests.

**Still ASK-FIRST, in the order that makes each observable.** The Cloudflare Worker, its
D1 database and the GitHub OAuth App for the write path, then the pull token on the node
and `sketchgen sync`; the first real local judge run (`MEASURE[e4b-as-critic]`) and the
critic's first real run; wiring judging and syncing into the worker's schedule; and one
small cleanup, choosing one home for `reject()` (the publisher's leaves the job row in
`held`; the UI's transitions both).
