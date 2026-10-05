# Edge0 on the 8 GB M1 Air — test protocol

**Dossier · prep for Week 11 · PSAM 5600 B, Fall 2026**

<!--
STATUS: PROTOCOL, not results. Written on the Asahi side on 2026-09-12; the run
happens after rebooting into macOS. Nothing here has been executed.

Conventions, same as dossiers/self-hosted-ai-kit.md:
  MEASURE[...] — a number we will not guess; the machine tells us.
  CHECK[...]   — a claim written without the hardware in front of us; confirm on
                 first run before it goes anywhere near a student guide.

Script: dossiers/edge0-bench.sh (run it from the macOS side).
-->

## The question

[Edge0](https://github.com/Edge0-AI/Edge0) is an MLX inference framework for
mixture-of-experts models built on "SSD expert offload": expert weights are mmapped and
streamed from storage per token, so peak memory tracks *active* parameters rather than
total. The README claims **~1.0 GB peak for edge0-8b** and **~2.9 GB peak for edge0-35b**,
against checkpoints of 4.2 GB and 23 GB.

If that holds, it is the most direct answer this course has found to its own title. So:

> **Does the streaming-MoE claim survive on a machine that cannot cache the model —
> an 8 GB M1 Air — and how does it compare to the same 30B-class MoE running resident
> on the free Ampere node?**

The upstream numbers (14.9–17.7 tok/s for 35b, 23.9–25.3 for 8b) were taken on an M4 Pro.
A machine with that much RAM keeps a large share of the expert working set in page cache,
which quietly flatters any claim about reading from disk. **The 8 GB Air is the adversarial
case their benchmark cannot produce.** That is the reason to run this, and it is also why
a bad result is still a result.

## The hardware, as measured

Read off the Asahi side on 2026-09-12. This corrects the assumption that started the
conversation — that there is no room for the models:

```
nvme0n1     465.9G
├─nvme0n1p1   500M apfs   iBootSystemContainer
├─nvme0n1p2 368.8G apfs   Container              ← full macOS install
├─nvme0n1p3   2.3G apfs                          ← Asahi stub
├─nvme0n1p4   500M vfat   EFI - ALX
├─nvme0n1p5     1G ext4   BOOT
├─nvme0n1p6  87.8G btrfs  fedora    /home        ← 94% full, 5.9 GB free
└─nvme0n1p7     5G apfs   RecoveryOSContainer
```

It is a 500 GB drive. **The cramped partition is the Linux one.** macOS has a 368.8 GB
container and it is a real install, not the 2.3 GB Asahi stub — so both tiers fit on that
side with room to spare. MEASURE[free space on the macOS volume: `df -h /` once booted].

RAM is 8 GB, shared between CPU and GPU. On the Linux side the machine currently runs with
zero available memory and ~8 GB in zram; that is compressed swap in RAM, not SSD writes,
but it is a fair signal of how little headroom this machine has for anything.

## What is actually under test

Three claims, in order of how much we care:

1. **Peak memory tracks active parameters.** If the 35b really runs in ~2.9 GB, an 8 GB
   machine hosts a 30B-class model. MEASURE[peak RSS, both tiers].
2. **The SSD can feed it.** Streaming only works if reads keep ahead of compute. With 8 GB
   there is no cache to hide behind, so this is the honest test.
   MEASURE[GB read from disk per benchmark run; cold sequential read rate].
3. **It holds up for ten minutes.** The Air is fanless. MEASURE[tok/s in the first minute
   vs the last minute of a 10-minute soak, and minimum `CPU_Speed_Limit`].

**The design that makes it rigorous: run both tiers on the same machine.** The 8b at 4.2 GB
is roughly cache-resident on an 8 GB box; the 35b at 23 GB cannot be. The ratio between them
isolates the streaming penalty from the M1-versus-M4-Pro gap — four GPU generations sit
between this machine and the upstream table, so comparing our numbers straight to theirs
would tell us nothing on its own. Compare 8b-to-35b *within* this machine; use upstream only
as a ceiling.

## Running it

Boot into macOS. Then:

```bash
brew install python@3.12 git
git clone https://github.com/mfadt/sld-fall-2026.git ~/sld-fall-2026
cd ~/sld-fall-2026
./dossiers/edge0-bench.sh
```

The script clones Edge0 to `~/Edge0`, builds its venv, fetches the checkpoints, and writes
`results/edge0-m1-<stamp>.md`. It asks for `sudo` once, up front — `purge` is how the page
cache gets dropped between cold runs, and `pmset -g therm` is the throttle sample.

Useful variables: `TIERS="edge0-8b"` to do the cheap half first, `SOAK_MIN=0` to skip the
thermal run, `MAX_NEW` to change the output cap (default 300, matching the node).

**Do the 8b tier first and completely.** It is 4.2 GB against the 35b's 23 GB, it exercises
every code path, and if the CHECK markers below turn out to be wrong you will find out after
a 4 GB download rather than a 23 GB one.

## Comparability with the node

The script imports `PROMPTS` from `examples/week11-self-hosted-ai/bench.py` — the same
`short` / `code` / `long` strings the Ampere node answered, with the same 300-token cap.
The two machines are answering literally the same prompts. That is deliberate and it is the
only reason the table below means anything.

TTFT is measured as wall time to the first streamed token; the generation rate is computed
over the remaining tokens only, so model load and prompt eval do not leak into it. That
mirrors how the node's numbers were taken from Ollama's own timing fields.

| | free Ampere node | M1 Air, macOS |
|---|---|---|
| RAM | 23 GB, model resident (22 GB) | 8 GB, experts streamed |
| compute | 4× Neoverse-N1, CPU only | 8-core GPU via Metal |
| model | `qwen3-coder:30b-a3b-q4_K_M` | `edge0-35b` (35B-A3B) |
| generation | MEASURE[not yet benchmarked — see below] | MEASURE[ ] |
| TTFT, long prompt | MEASURE[ ] | MEASURE[ ] |
| peak RAM | 22 GB | MEASURE[ ] |
| disk | 18 GB | 23 GB |
| steady state, 10 min | n/a (datacentre cooling) | MEASURE[ ] |

Different models, so answer *quality* is not comparable and we will not pretend otherwise.
The systems comparison is.

> **Loose end on the node side.** `run_sld_benchmark_v2.sh` benchmarked five dense models;
> `qwen3-coder:30b-a3b-q4_K_M` was already pulled but never included, so the capability map
> in `results/sld-benchmark-results-20260911.md` is dense-only. The MoE row has to exist
> before this comparison can be finished. One line in the `MODELS` array.

## Known unknowns

- CHECK[`edge0 serve` port flag]. The README documents `edge0 serve edge0-35b` but not how
  to set the port. If `--port` is rejected, read `edge0 serve --help` and fix the one line
  in `serve_start`.
- CHECK[the server is OpenAI-compatible in the shape the client assumes] — streaming
  `/v1/chat/completions` with `data:` lines and `[DONE]`. The README says
  "OpenAI-compatible"; the client is written to that and will need adjusting if it differs.
- CHECK[MLX reports unified-memory allocations in RSS]. If peak RSS comes back implausibly
  low, cross-check with `footprint -p <pid>` before believing the 2.9 GB claim.
- The script has never been executed. It was written on the Linux side with no macOS to
  test against; it is syntax-clean and nothing more.

## Pitfalls

- **Let macOS finish any update it insists on, but do not touch partitions.** The Asahi
  install shares this disk.
- **Measure the disk before trusting a spec sheet.** The script reads a real checkpoint with
  a cold cache. On a streaming design that rate is the denominator for everything else.
- **Report the throttled steady state, not the first burst.** For a course about small
  devices the ten-minute number is the honest one, and the drop is itself a finding.
- **Identity.** If anything here is worth filing upstream at Edge0, file it as a plain
  M1 Air / macOS report. The Linux side of this machine runs a private kernel and does not
  belong in a public issue.

## Picking this up in a fresh session

Everything needed is in this repo: this file, `dossiers/edge0-bench.sh`, the node's baseline
in `results/sld-benchmark-results-20260911.md`, and the shared prompts in
`examples/week11-self-hosted-ai/bench.py`. Point a fresh assistant at this dossier, say which
tier you are starting with, and work the CHECK markers first — they are the only things
standing between the script and a real number.
