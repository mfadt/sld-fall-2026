# The node at 16 OCPU / 96 GB — first day

**Instructor research note · PSAM 5600 B, Fall 2026 · written 2026-09-13**

<!--
Conventions, as in dossiers/self-hosted-ai-kit.md:
  MEASURE[...]  a number we will not guess; the machine tells us.
  CONTAMINATED  a number taken while something else held the inference slot. Recorded
                because deleting it would hide how it was got, not trusted.

Companion to dossiers/node-coder-tools.md (the 4-OCPU coder-tool measurements this
supersedes in part) and dossiers/node-harness.md (the context-window work).
-->

The demo node was resized from 4 OCPU / 24 GB to 16 / 96 and then used for a day: first
to re-measure the whole model ladder, then to drive a real coding task through OpenCode.
This is what came out. The short version is that the benchmark and the agent loop are
measuring two different machines, and the second one is the one students will meet.

## 1. The 2026-09-11 benchmark never ran

`run_sld_benchmark_v2.sh` step 5 expands `${MODELS[@]}` and `$m` **locally**, inside a
double-quoted `ssh` string. The remote loop therefore sees one joined word, and `bench.py`
receives the last value of the *previous* loop. `results/benchmark_raw.md` from that run
contains `qwen3:14b` twice and nothing else.

Its two siblings are worse: `run_sld_benchmark.sh` and `run_sld_benchmark_fixed.sh` both
fail `bash -n` on an unbalanced quote at line 10 and have never been runnable at all.

The 2026-09-11 results file therefore carries a table **inherited from the 09-02 and 09-04
sessions**, not measured on 09-11. One thing survives as a genuine result: that run's
`qwen3:14b` row (8.7 prompt-eval, 3.6 generation, 464 s TTFT) sits within noise of the
09-04 table's 14B row (8.8 / 3.7 / 456.6), eight days apart on the same shape. A free
reproducibility check, obtained by accident.

**Correction, 2026-09-13:** the results file carries *no* inherited table. Its body is the
raw `results/` capture and nothing else — verified by rebuilding it from the five log files
and diffing — and the only table in it is `bench.py`'s own header plus that one 14B row.
The 09-02 / 09-04 table the row is compared against is `dossiers/self-hosted-ai-kit.md` §6.
The comparison stands; the claim about where the older table lives was wrong.

All three scripts also re-install Ollama and overwrite the service drop-in, which would
have reset `OLLAMA_CONTEXT_LENGTH` to 8192 — undoing the tuning in `node-harness.md`.
Replaced by `examples/week11-self-hosted-ai/sld-battery.sh`, which touches neither the
package nor the service.

## 2. The resize, dated

The machine has had exactly **two boots in its life**, which makes this unambiguous:

| | boot −1 | boot 0 |
|---|---|---|
| started | 2026-09-01 21:26 EDT | **2026-09-13 00:02:28 EDT** |
| kernel saw | `smp: Brought up 1 node, 4 CPUs` | `smp: Brought up 1 node, 16 CPUs` |
| memory | 24,432,000K ≈ 23.3 GiB | 98,542,784K ≈ 94 GiB |

Shutdown is logged at 00:00:43 EDT and boot at 00:02:28 EDT — **a two-minute stop/start at
midnight, New York time.** Same instance (`timeCreated` unchanged), same boot volume, same
reserved IP; the 72 GB of pulled models came through intact.

**The trap worth writing down:** the node runs on UTC and the instructor's laptop on EDT.
On the node that reboot timestamps as `04:02`, which reads as early morning until you
subtract four hours, and `results/` filenames are laptop-local while `journalctl` is UTC.
Two files about the same event can appear to disagree by four hours. Label the zone.

## 3. The ladder at 16 / 96

Nine models, no failures, `--ctx 8192`, thinking off, one resident at a time, page cache
dropped before each so **Load** stays comparable with 09-04.

| Model | Prompt eval | Generation | TTFT long | Load cold | Peak | Load warm |
|---|---|---|---|---|---|---|
| `qwen3.5:0.8b` | 413.0 | 68.9 | 9.7 | 15.2 | 4.1 GiB | 3.6 |
| `qwen3.5:4b` | 101.4 | 23.4 | 39.6 | 47.5 | 6.9 GiB | 6.4 |
| `qwen2.5-coder:7b` | 67.3 | 19.2 | 59.9 | 65.7 | 7.5 GiB | 8.4 |
| `qwen3:8b` | 57.8 | 17.3 | 69.5 | 73.7 | 8.6 GiB | 7.9 |
| `qwen3.5:9b` | 61.2 | 14.2 | 65.6 | 91.4 | 9.5 GiB | 9.9 |
| `gemma4:e4b` | 103.4 | 20.4 | 39.6 | 57.2 | 7.2 GiB | 8.2 |
| `qwen3:14b` | 33.2 | 10.1 | 121.3 | 130.7 | 12.6 GiB | 13.4 |
| `gemma4:26b` | 76.5 | 21.5 | 53.6 | 263.6 | 22.2 GiB | 23.6 |
| **`qwen3-coder:30b-a3b`** | **70.7** | **33.5** | **56.8** | 262.0 | 20.6 GiB | 26.4 |

`gemma4:26b` reported `RAM loaded` of 1.4 GB for a model that peaked at 22.2 GiB —
Ollama's `/api/ps` is wrong for that tag. Recorded, not corrected.

## 4. What scales, what does not, and the ceiling

| | 4 → 16 OCPU | efficiency |
|---|---|---|
| Prompt eval (prefill) | 3.3–3.8× | ≈ 90% |
| Generation (decode) | 2.3–2.7× | ≈ 65% |
| Cold load from disk | 0.9× — *slower* | — |

Prefill is matrix-matrix and rides the cores. Decode is matrix-vector — it reads the
weights once per token — so it hits memory bandwidth instead. Multiply each dense model's
generation rate by its resident size and every one lands in **89–116 GB/s whatever the
model**. When bytes-per-second stops depending on which model you run, that number is the
machine. That is the decode ceiling on this shape and more cores will not move it.

**The MoE breaks the pattern and shows why it is the right daily driver.**
`qwen3-coder:30b-a3b` implies 657 GB/s, which the box cannot do. Against the measured
~115 GB/s ceiling it is touching about **3.4 GB of its 19.6 GB per token — roughly 18%**,
the active-expert fraction plus shared layers. It is not reading most of itself. 30B-class
answers at 33.5 tok/s, faster than the 4B.

**Cold load is disk-bound and the upgrade did nothing for it** — 227 s → 262 s for the
30B, 73–84 MB/s either way. What the extra RAM bought is the *warm* reload: 26.4 s, a
**9.9×** cut. Model switching became cheap; first load did not.

## 5. The agent loop is a different machine than the benchmark

`bench.py` sends three fixed prompts, one turn each, no tools, no file reads. An agent
re-sends a growing transcript every turn and makes tool calls that each cost a round trip.
The numbers do not carry over.

**Prefill decays inside a single request**, measured on one 7,044-token OpenCode prompt:

| tokens in | 1,024 | 3,072 | 5,120 | 7,044 |
|---|---|---|---|---|
| tok/s | 100.9 | 78.7 | 65.6 | 55.6 (avg) |

`bench.py` reports 70.7 on its ~4,000-token prompt. **§6's prefill column therefore
flatters coder tools by ~20%**, because agent prompts are bigger than the benchmark's.

**`ollama launch <tool> --model X` overrides the tool's `small_model` as well as its main
model.** With `opencode.jsonc` correctly setting `small_model: ollama/qwen3.5:0.8b`, the
session-title call still went to the 30B, which generated **8,547 tokens** for a title:
262.6 s of a 426 s first turn, pure waste. The 32.55 tok/s decode rate is the fingerprint —
that is the MoE's rate, not the 0.8B's 68.9. Running `~/.opencode/bin/opencode -m ...`
directly, so the config governs, took the first turn to **161 s** (CONTAMINATED, see §6).

**A per-request `keep_alive: -1` does not stick.** Any later request that omits the field
resets the timer to the service default, and OpenCode omits it. `OLLAMA_KEEP_ALIVE` is the
default *applied to requests that don't specify one*, which is precisely why the
service-level setting works and a wrapper's pin does not. Given a 262 s cold load, this
matters. Sudo is available on the node (`ubuntu ALL=(ALL) NOPASSWD:ALL`, cloud-init); the
drop-in is the right place.

**`OLLAMA_MAX_LOADED_MODELS=1` makes `small_model` evict the main model.** At 24 GB there
was no alternative; at 96 GB, 2 is affordable (20.6 + 1.5 GiB).

## 6. Two sessions on one slot do not queue politely

`OLLAMA_NUM_PARALLEL=1` is one inference slot. Running a benchmark probe against a live
OpenCode session did not interleave politely — decode fell to **3.67–4.22 tok/s against
33.5 on an idle box**, roughly 9×, for both parties.

Everything measured in that window is CONTAMINATED, and context growth is confounded with
contention in it — both were increasing and neither can be separated after the fact.
`p5-bench.sh` now refuses to start if any other `opencode` process is alive.

## 7. Effort is not quality

The clearest result of the day, and it was not a benchmark.

Given *create a p5.js sketch to show off your skills*, the 30B agent read the course repo,
found an existing sketch, ran `rm` on it and on `index.html`, stood up its own
`python3 -m http.server 8000`, and rebuilt the sketch at 215 lines with two classes and a
`windowResized()`. Visibly more competent work than what it replaced.

It also wrote `new p5.AudioIn()` at line 20 and `new p5.FFT()` at line 24, against an
`index.html` that loads p5.js and **not** p5.sound — **the identical bug the sketch it
deleted had.** A bigger model with more context produces a more elaborate version of the
same failure as readily as a fix.

**Then it found the bug, which this dossier first recorded as impossible.** At 16:23:53 it
added the matching `p5.sound` addon tag to `index.html` — correct cdnjs path, same p5
version as the core library — and left `sketch.js` untouched. It diagnosed a missing
*library*, not broken code, and applied the minimal fix. It did this with no access to the
browser console where the error lives; `curl` returns a clean 200 on that page. It reasoned
from the symptom rather than observing it, which is the harder route.

**It could not keep a server alive, and the reason is worth stating exactly.** The first
`python3 -m http.server 8000` died. The second, `--bind 127.0.0.1`, came up as its own
session leader (`sid == pid`) serving both files at 200 — and died too, after at least 83
seconds. Both were direct children of the OpenCode process (`ppid 49720`), and both went
when their bash call ended.

`sid == pid` detaches a process from a *controlling terminal*; it does nothing about a
parent that kills its children by pid. What survives is a process **init has adopted**, which
is what `setsid nohup … &` from a shell that then exits achieves. `preview`, started that
way, was still serving after 43 minutes with both of the agent's attempts long gone. The
agent reached for the first property and needed the second, and nothing in the loop told it
the difference — the server answers 200 right up until the tool call returns.

MEASURE[server-detach] is closed by this: the tool call's lifetime is the server's lifetime,
and localhost-binding and session leadership are both irrelevant to it.

**And the sketch still does not work.** Confirmed in a browser after the fix: no change,
interaction still dead. There is a second bug, and it is a different species:

```
21  audioInput.start();      ← inside setup(), no user gesture
109 function mousePressed()  ← adds particles and force fields; never touches audio
```

Nothing calls `userStartAudio()` or resumes the AudioContext, and browsers keep it suspended
until a gesture. So `fft.analyze()` returns a flat spectrum, `bass`/`mid`/`treble` are all 0,
and `map(0, 0, 255, …)` pins hue to 0, saturation to 50, brightness to 50 — a constant
background, every frame. Each audio-driven parameter is frozen at the bottom of its range.
The sketch is not erroring any more; it is running correctly on silence.

**The line this draws is the useful result.** Two bugs, and the model's reach differs
sharply between them:

| | missing library | audio without a gesture |
|---|---|---|
| evidence lives | in the source — a call with no matching `<script>` | in the running page — a suspended AudioContext |
| findable by reading? | **yes, and it did** | no: the code is correct in isolation |
| what would catch it | a rule in `AGENTS.md`, or reasoning | running it and looking |

So the earlier claim here — that it could not close the loop — was too broad. It closed the
loop on the bug that is *inferable from the artefact*. It remains blind to the one that only
exists at runtime, and no amount of context or compute changes that; it needs an eye on the
canvas. Both bugs are, as it happens, explicit rules in the p5 `AGENTS.md` written for the
A/B in §10.

**An accident worth keeping:** reaching the sketch over an SSH tunnel at
`http://localhost:8080` is *why* a microphone sketch can work at all. `getUserMedia` requires
a secure context and browsers grant that to localhost. Served from the node's public IP over
plain HTTP the mic would have been blocked, and the debugging would have chased a second,
unrelated ghost.

Two operational notes from the same episode: the files it deleted were **untracked**, so
`rm` had no undo. `git init` before pointing an agent with bash access at a directory is
the cheapest insurance available. And the agent's server, like Open WebUI on 3000, bound
`0.0.0.0` rather than localhost — harmless while the security list allows only 22, and one
rule away from not being.

## 8. Why the box feels more capable, separated into its three causes

Reported by the instructor as "I've never seen this much effort from the free models on
4×24; it's new capability, not just speed." That is right, and it decomposes:

1. **The model changed class.** The 30B MoE fit in 24 GB the way a person fits in a car
   boot — 18.8 GiB, 4.4 GiB spare, 8k context, nothing else running. At 96 GB it is a
   working model with a real KV cache.
2. **The context window went 8,192 → 32,768**, and this is probably the bigger half.
   OpenCode's fixed overhead alone is 6,700–8,000 tokens; at 8k the agent could not hold a
   plan, a file and a transcript simultaneously. At 32k it carries a plan across steps,
   which from outside looks exactly like trying harder.
3. **Speed is patience economics, not capability.** Ten tool calls at six minutes each is
   not something anyone waits for, so on the free node the student interrupted and never
   saw multi-step behaviour. The model may have been willing all along.

Written up for students in `docs/self-hosted-ai-kit-plan-b.md` §4, with `cost.py` figures:
$166.44/month always-on, $55.48 at 8 h/day, $27.74 at 4 h/day.

## 9. Measurement errors made in this session

Recorded because each is a trap a future session will otherwise re-enter.

- **`grep -c` exits 1 on zero matches but still prints `0`.** A trailing `|| echo 0`
  appends a *second* zero and breaks every integer test downstream. This silently made the
  p5.sound check report "no trap" on a sketch that had one. It was latent in
  `p5-bench.sh`'s headline check too.
- **`$(cmd_a || cmd_b && cmd_c)` parses as `(a || b) && c`.** On success this ran `pwd`
  *as well*, returning two lines where one was expected.
- **Benchmarked against a busy server** and reported the result as a context-decay finding
  before noticing the other session. See §6.
- **Predicted an OpenCode first turn at ~95 s from `bench.py`'s prefill rate; it was
  426 s** — a 4.5× miss, because the prediction used a 4k-prompt rate for an 8k prompt and
  ignored the auxiliary call entirely.
- **Claimed prefill and decode both scaled ~3.7×.** Decode scaled 2.59×. The conclusion
  drawn from it ("compute-bound, not bandwidth-bound") was backwards.
- **Claimed a per-request `keep_alive` was more robust than the service setting.** It is
  less robust, for the reason in §5.
- **Wrote that the agent "could not detect" the missing-library bug.** It detected and fixed
  it forty minutes later. The claim conflated two different bugs — one inferable from the
  source, one only visible at runtime — and asserted the model's limit at the wrong one. §7
  now separates them.
- **Attributed the first dead server to OpenCode's synchronous bash tool,** then retracted
  it when the second server appeared to survive, then reinstated it when that one died too.
  The original account was right; the retraction was made on 83 seconds of uptime. Waiting
  for a process to *stay* up costs nothing and would have avoided both errors. The refined
  version — session leadership is not adoption by init — is in §7.

## 10. Still open

- **MEASURE[agents-md-ab]** — `p5-bench.sh` A/B, same prompt and model across two repos
  differing only in `AGENTS.md`. Built and waiting on an idle node.
- **MEASURE[moe-at-agent-context]** — does `qwen3-coder:30b-a3b` still beat the dense
  models at 8k+ context? The ladder was measured at 4k. Its advantage is over *weight*
  streaming and does nothing for KV-cache attention, so the ranking may narrow.
- **MEASURE[decay-vs-contention]** — separate context decay from slot contention with a
  clean single-session run.
- **MEASURE[visual-gate]** — `examples/week13-delegation/delegate.py` makes a test the
  gate, on the finding that a free model endorsed 1 in 5 broken diffs *stably*. A p5.js
  sketch has no test, which is exactly why §7 happened: nothing deterministic stood between
  the model and "done". A headless browser that fails on any uncaught exception would be
  that gate, and `--test './sketch-gate.sh'` would need no other change. The node has no
  browser installed (no chromium, no firefox; `node` v20.20.2 under nvm only).
- **MEASURE[executor-at-96gb]** — `node-delegation.md` recommends `qwen3.5:4b` as the
  executor over the 30B because "at 3.4 GB it leaves room for the rest of your harness, and
  it is *faster* than the 18 GB model on anything with a long file in it." That was measured
  at 4/24, where room was scarce. At 96 GB "leaves room" is moot and the 30B decodes at 33.5
  against the 4B's 23.4. `delegate.py`'s own default is already the 30B, so the code and the
  dossier currently disagree. Re-measure before Week 13.
- The 16/96 shape is trial credit, not Always Free. The tenancy's trial ends about 10/1.
  Everything here describes a machine that stops existing in this shape.
