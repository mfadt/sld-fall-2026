# Dossiers — the working record behind the guides

A **dossier** is a development document: what was tried on the demo node, what it
measured, what turned out to be wrong, and what is still open. They are written for the
instructor and for the AI models developing course material, in the order the work
happened. They are not written for students, and they are not step-by-step.

**Students start in [`docs/`](../docs/).** Every dossier here has a short, current
student-facing version there; the dossier is where a guide's claims come from, and where
you go when you want to know *why* a guide says what it says.

## Conventions

- **`STATUS:`** in an HTML comment at the top: what was run, when, on what.
- **`MEASURE[name]`** marks an open question the node has not answered yet. Nothing
  marked `MEASURE` goes into a student guide as fact. A closed one stays in place with
  the date and the answer.
- **Corrections stay in the text.** When a finding expires or a claim was wrong, the
  correction is added beside the original, dated, rather than the original being
  silently edited. The mistake is usually the lesson.
- **Generated tables are not hand-edited.** `node-harness.md` is produced from
  `examples/week13-delegation/exp/node-harness.tmpl.md` by `exp/summary.py --inject`;
  edit the template and regenerate, or the numbers drift from their evidence.
- **`dossiers/private/`** is git-ignored for the instructor's teaching notes and
  anything roster-adjacent. Nothing under it is ever committed.

## The node-coding dossiers

Student guide: [`docs/coding-on-your-node.md`](../docs/coding-on-your-node.md).

| Dossier | Question it answers | Measured | Kit |
|---|---|---|---|
| [`node-coding-assistant.md`](node-coding-assistant.md) | Can the node run a coding assistant, and what makes it fast? | 2026-09-07/08 | `examples/week12-node-agent/` |
| [`node-delegation.md`](node-delegation.md) | Can a paid model hand grunt work to the node, and trust what comes back? | 2026-09-09 | `examples/week13-delegation/` |
| [`node-harness.md`](node-harness.md) | What is the node good for, measured: reading speed, overflow, the two service profiles, which model, where it stops | 2026-09-09 to 09-11 | `examples/week13-delegation/` |
| [`node-delegation-in-anger.md`](node-delegation-in-anger.md) | One real task in a real repository, with a paid-model control | 2026-09-09 | `examples/week13-delegation/exp/in-anger/` |
| [`node-coder-tools.md`](node-coder-tools.md) | Which of Ollama's eighteen launchable coder tools run here, and how each breaks | 2026-09-11, §3.4 09-13 | `examples/coder-tools/` |
| [`node-tuning-candidates.md`](node-tuning-candidates.md) | What the five dossiers have not tried yet: load timeout, boot-volume throughput, UI background tasks, embedder eviction, page-cache warming; hugepages closed | 2026-09-12 | — |

Read them in that order; each one corrects something in the one before.

## The self-hosted kit dossier

Student guide: [`docs/self-hosted-ai-kit.md`](../docs/self-hosted-ai-kit.md).

[`self-hosted-ai-kit.md`](self-hosted-ai-kit.md) is Plan A: what one student can run on
the free 4 OCPU / 24 GB node, the model ladder, the results tables (§6), and the three-step
front door. It lived in `docs/` until 2026-09-17, when the Week 4 survey (10 of 15 called
the guides "understandable but too dense") made the case for separating the record from
the procedure. Section numbers are unchanged; other files cite them. Its runbook and Plans
B and C are still in `docs/` and are the same genre.

## The course-feedback dossier

[`week4-pulse-survey.md`](week4-pulse-survey.md) is the baseline student survey
(2026-09-16, n = 15): the instrument verbatim, aggregate counts, readings with the
instructor's corrections, what was done, and the `MEASURE[...]` questions the Week 7, 10
and 13 re-runs should answer. Read it before writing or revising anything in `docs/`.
The second run (2026-09-30, Week 6, n = 15) is in the same file as a second results
column, with the changes to the instrument in §1.1 and its readings in §3.1.

## What is current

The dossiers disagree with each other, because later ones re-measured earlier ones.
This table says which statement stands as of 2026-09-13. When a guide and a dossier
disagree, the guide should match this table, and this table should match the newest
measurement.

| Claim | First stated | Current answer | Where |
|---|---|---|---|
| `qwen3-coder:30b-a3b` cannot emit tool calls | coding-assistant §1 | It can, since Ollama 0.33.2 | delegation §0 |
| The executor to run for agent work | coding-assistant: `qwen3.5:4b`; delegation §0: the 30b | **`qwen3.5:4b`.** Equal on 14 tasks, 1.26× slower per task, a fifth of the memory | harness §3 |
| `delegate.py`'s default `--model` | — | Still the 30b in code; every recommendation says pass `--model qwen3.5:4b` | `examples/week13-delegation/README.md` |
| The context window is 8,192 | coding-assistant §2, as a hardware limit | A service setting. Chat profile 8,192; coder profile 65,536 | harness §2, §2.1 |
| Overflow truncates to half the window | harness §1.2, first version | Window minus whatever the client reserved for its answer | harness §1.2 correction |
| Raising the window is pointless | harness §2 | True for chat; mandatory for a third-party coder tool | harness §2 (closed `MEASURE[knob-in-anger]`) |
| Which model hosts a 64k coder tool | — | `gemma4:e4b`. `gemma4:26b` will not fit; drop the window before loading anything bigger | harness §3.1 |
| MCP on this node | coding-assistant §3: the schemas do not fit | Still no, for a better reason: schemas are re-read every turn at ~15 tok/s | harness §6 |
| A free model can be the safety net | delegation, first pipeline | No. The test is the gate; the reviewer is evidence | delegation §4, harness §4 |
| Reviewer scores are a property of the model | delegation §3 | Partly a property of the prompt: two words moved one reviewer from 9/20 to 15/20 | harness §4 |
| The node was contended during measurement | delegation §6, harness §8, early drafts | It was dedicated; the timings are measurements | harness §8 |
| `ollama ps` empty means the model unloaded | — | It may mean the model is *loading*; check `dmesg` for OOM kills | harness §2.1 |
| Interleaving coder tools evicts their caches | coder-tools, early reading | It does not; 32 checkpoints are kept | coder-tools §4 |
| The window is the per-tool setting that matters | coder-tools §1 | For Hermes it is not: `agent.reasoning_effort` on a model without `thinking` is an instant 400, whatever the window | coder-tools §3.4 |
| A coder tool failing in the first second | — | Not a cold start. Check `ollama show <model>` for `thinking` against the client's reasoning setting | coder-tools §3.4 |
| The free node saves money | delegation §5: 12–36× fewer paid tokens | About $0.19 per task at list price, and no difference in quality; what it saves is credits, headroom and dependence | in-anger §5 |

## The D12 lab cluster dossier

[`d12-lab-cluster.md`](d12-lab-cluster.md) is the inventory and planning document for
repurposing idle departmental GPU workstations in the D12 lab as self-hosted AI
infrastructure for the course. Three machines measured: box 2 `d12-node-profcarroll`
(Ryzen 9800X3D, RTX 5070 Ti, 168 tok/s on `gemma4:e4b`), box 1 `d12-node-flux` (same
CPU and RAM, RTX 5080, 182 tok/s on the same model; §2a), and `d12-node-mosiac` (Ryzen 5
3600, RTX 2070 SUPER 8 GB, 58–86 tok/s on the 4B–9B models, Ollama pre-installed; §2c);
more pending physical inspection. Replaces Plan B Track 2 (the Oracle GPU that could not be obtained).
§2b puts both boxes and the rented A10 on one `sketchgen bench`: on the 30B
executor the 5080 is no faster than the 5070 Ti (the CPU-side spill sets the pace),
and whole residency on the A10 is worth about 20%. The box numbers are the checkout
desk's since 2026-10-07 (box 1 flux, box 2 profcarroll), the reverse of the dossier's
first ones. `d12-box-2` (flux, under the old numbers) is closed;
`d12-model-100toks` is half closed; the other MEASURE markers are open pending the
full inventory.

## The first-build dossier

[`first-build-video.md`](first-build-video.md) is the production record behind
[*Your first build on a device*](../docs/first-build-on-a-device.md) and its three-minute
video: the script and shot list, what was validated against an emulated Raspberry Pi 3B
and what the emulator hides, and the record of the recorded take (§9), including each
place it departs from the plan. The guide is **beta** until a student runs it on a real
device (`MEASURE[student-run]`).

## Still open

The `MEASURE[...]` markers across the five dossiers, as of 2026-09-13:
`confirm-prompt`, `concurrency`, `9b-agent`, `variance`, `real-negatives`, `whitespace`,
`context-knob`, `knob-for-a-week`, `spec-bugs`, `static-gates`, `hermes-cache-survival`,
`hermes-toolsets`, `thinking-400-floor`, `upgrade-window`, `coder-tools-remaining`,
`non-swa-model`, `tool-quality`. Grep for the name to find the question.

## Promoting a finding into a guide

A finding is ready for `docs/` when it has been measured more than once, when the
number a student needs is a range rather than a point, and when the sentence a student
must act on fits in one line. Write that line in the guide's voice, with a **"You know
this worked when…"** after it, and leave the evidence here.
