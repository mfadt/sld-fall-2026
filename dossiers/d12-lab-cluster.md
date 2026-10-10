# D12 lab cluster — idle GPU workstations as self-hosted AI infrastructure

**Instructor research note · PSAM 5600 B, Fall 2026 · written 2026-09-23**

**Box numbers follow the D12-Compute checkout desk** (since 2026-10-07): box 1 is `d12-node-flux`
(RTX 5080), box 2 is `d12-node-profcarroll` (RTX 5070 Ti). Before that this dossier numbered them
the other way round, and a student's Box 2 test on 2026-10-01 found the two disagreeing; older
commits and transcripts use the old numbers. The marker MEASURE[d12-box-2] keeps its name: it was
closed by measuring `d12-node-flux` (§2a). Neither number is a hostname: students reach both boxes
through the desk at `d12-compute`, which is `d12-node-flux`'s tailnet name since 2026-09-27.

<!--
STATUS: INVENTORY PENDING. Three machines powered up and measured (box 1,
`d12-node-flux`, on 2026-09-23 — §2a; both boxes and the rented A10 on one bench,
2026-09-24 — §2b; `d12-node-mosiac` on 2026-09-23 — §2c); more to inspect. Conventions same as other dossiers: MEASURE[...] marks something the
hardware must answer, and nothing marked MEASURE goes into a guide.

This dossier is a planning and measurement document for what may become the course's
primary self-hosted AI infrastructure, replacing the Oracle GPU track (Plan B Track 2)
and complementing the OCI free node (Plan A).
-->

## 1. What happened

The D12 lab at Parsons contains departmental workstations that have been sitting idle.
They are **not IT-managed assets** — they are fully under faculty control, which means
no procurement process, no support tickets, and no risk of reimaging. On 2026-09-23
the first machine was powered up, connected to the instructor's personal Tailscale
network (GitHub login, separate from the New School org Tailnet), and measured.

The numbers from this one machine change the infrastructure picture for the course.

## 2. First machine: `d12-node-profcarroll` (box 2)

| Component | Spec |
|---|---|
| CPU | AMD Ryzen 7 9800X3D, 8 cores / 16 threads, 3D V-Cache (96 MB L3) |
| RAM | 64 GB (59 Gi reported) |
| GPU | NVIDIA GeForce RTX 5070 Ti, 16 GB VRAM (16,303 MiB) |
| OS | Linux x86_64 (MEASURE[d12-os-version]: confirm distro and version) |
| Network | Tailscale, direct connection, 8 ms ping from `sld-cloud` |
| Tailscale IP | `100.107.156.77` |
| SSH user | `dave` |

**Measured performance:** approximately **100 tok/s on decode** running the sketchgen
server on Ollama. MEASURE[d12-model-100toks]: which model, which quantisation, what
context length — the 100 tok/s claim needs a `bench.py` run with the same parameters
used on `sld-cloud` for a clean comparison.

For context, the OCI node at 16 OCPU / 96 GB produces 5–25 tok/s on the same class of
models (CPU-only, Ampere Altra). The Oracle A10 GPU (which we cannot obtain — §4)
was estimated at 40–60 tok/s for the 30B-A3B coder model. This machine exceeds the
A10 estimate, for free, in a room the instructor can walk to.

**2026-09-23, later:** `bench.py` run against this box over the Tailnet (from
`d12-node-flux`, `--host http://100.107.156.77:11434`), `gemma4:e4b` only, ctx 8192,
thinking off: **168.3 tok/s generation, 8,913 tok/s prompt eval, 0.5 s TTFT on the
~4,000-token prompt**, Ollama 0.34.3. Only that model was run because it was already
resident with a live keep-alive (someone was using it); loading any other would have
evicted it. So MEASURE[d12-model-100toks] is half-answered: the box does far better than
100 tok/s on the course's chat model; which model and settings produced the original
~100 figure is still open. Single run, possibly lightly contended.

## 2a. Second machine: `d12-node-flux` (box 1)

Probed 2026-09-23 from the machine itself. **Not identical to box 2: same CPU, RAM and
VRAM, one GPU tier up.** Closes MEASURE[d12-box-2].

| Component | `d12-node-flux` | vs. box 2 |
|---|---|---|
| CPU | AMD Ryzen 7 9800X3D, 8C/16T, 96 MB L3, 5.27 GHz max | same |
| RAM | 64 GB (59 Gi reported), 8 GiB swap; DIMM layout not captured | same |
| GPU | **NVIDIA GeForce RTX 5080**, 16 GB (16,303 MiB), 360 W cap, Blackwell sm_120, PCIe 5.0 x16 | **5070 Ti** in box 2 |
| iGPU | AMD Radeon (Granite Ridge), unused | not recorded |
| Board | MSI MAG X870 Tomahawk WiFi (MS-7E51), firmware 1.A30 | not recorded |
| Disk | 2 TB Crucial P3 NVMe: ~815 GB Windows (NTFS), 1 TB Ubuntu ext4 | not recorded |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-34, NVIDIA driver 595.91.07 / CUDA 13.2 | MEASURE[d12-os-version] still open |
| Network | Realtek 5GbE (wired, campus DHCP), Wi-Fi 7 (unused); Tailscale `100.95.113.72`, 1–6 ms to box 2 | |
| Login user | `d12-node-flux` (in `sudo`) | `dave` on box 2 |

Both cards have 16 GB, so **the same models fit on both boxes**; the 5080 is just faster.
The campus address is a routable public IP and is deliberately not recorded here.

**Set up on 2026-09-23:** `openssh-server` (socket-activated: `ssh.service` reads
`inactive` while `ssh.socket` listens on :22 — not a fault), Ollama 0.34.3 (official
installer, systemd service), Tailscale joined to the instructor's Tailnet. SSH still
accepts passwords from the campus network; key-only is not yet configured.

**The box dual-boots, and Windows was first.** Firmware boot order was Windows Boot
Manager, then Ubuntu, with a 1-second menu, so any reboot came back in Windows and off
the Tailnet. Fixed with `efibootmgr -o 0002,0000` (Ubuntu first; Windows kept, reachable
from the F11 boot menu). **Check this on every D12 box** — box 2 may have the same trap.

**Measured** with `examples/week11-self-hosted-ai/bench.py`, ctx 8192, thinking off,
one model resident at a time, box otherwise idle:

| Model tag | Disk | Loaded (VRAM) | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | GPU draw |
|---|---|---|---|---|---|---|---|
| `qwen3.5:4b` | 3.4 GB | 3.3 GB (all GPU) | 9,955 | 196.7 | 0.4 | 2.6 | 244 W |
| `gemma4:e4b` | 9.6 GB | 3.4 GB (all GPU) | 10,986 | 181.8 | 0.4 | 22.3 | 234 W |
| `gpt-oss:20b` | 13.8 GB | 12.7 GB (all GPU) | 11,338 | 185.8 | 0.3 | 15.2 | 253 W |
| `gemma3:12b` | 8.1 GB | 8.3 GB (all GPU) | 1,036 | 99.5 | 4.0 | 4.7 | 279 W |
| `qwen3-coder:30b` | 18.6 GB | 19.6 GB (15.0 on GPU, rest CPU) | 2,182 | 112.3 | 1.8 | 3.8 | 139 W |

GPU draw is one `nvidia-smi` sample taken just after each model's run, not an average.
Load times are first loads from disk (`gemma4:e4b`'s 22 s was the very first load after
install). `nomic-embed-text` is also pulled, not benchmarked.

Readings, one run each:

- **Box 1 vs. box 2 on the same model:** `gemma4:e4b` 181.8 vs. 168.3 tok/s generation
  (+8%), 10,986 vs. 8,913 tok/s prompt eval (+23%). The generation gap is about the
  memory-bandwidth gap between the cards (960 vs. 896 GB/s, +7%, vendor figures); the
  prompt-eval gap is compute. Box 2's run may have been lightly contended.
- **`gpt-oss:20b` is the largest model that sits entirely in 16 GB**, and runs as fast as
  the 4B models (it is MoE). It is the strongest thing either box serves at full speed.
- **`qwen3-coder:30b` does not fit**: 4.6 GB spills to system RAM, the GPU idles at half
  power waiting on the CPU, and it still does 112 tok/s — about 5–20× the OCI node.
  Usable, but at ctx 8192 only; a larger window spills more.
- `gemma3:12b` is dense and the slowest per parameter here; nothing recommends it over
  `gemma4:e4b` or `gpt-oss:20b` on this hardware.
- The two short-prompt prompt-eval figures of 6–7 tok/s (`gemma4:e4b`, `gemma3:12b`) are
  first-call artefacts on a 26-token prompt and are omitted from the table.

## 2b. Three GPU nodes, one bench (2026-09-24)

A second instrument, not the same as §2a's: `sketchgen bench` (profcarroll/sketchgen,
`bench_version` 1, prompt set `7550528ecb6f`). It cold-loads each model at the context
the sketch pipeline uses (16,384 for the executor, 8,192 for the planner), sends fixed
prompts of about 1k, 5k and 15k tokens, 512 out, three runs each, and reports the
median from Ollama's own counters and where the model landed. Same model digests on
every node (`qwen3-coder:30b` `06c1097efce0`, `gemma4:e4b` `c6eb396dbd59`), Ollama
0.34.3, generator paused. Box 2 on 2026-09-23; box 1 on 2026-09-24 02:34Z, right after
it was set up with sketchgen's `install.sh`; the A10 is the rented OCI node `sld-gpu`
(below and §4).

Decode, tok/s (prefill in brackets):

| Model | Case (prompt tok) | Box 2, 5070 Ti | Box 1, 5080 | `sld-gpu`, A10 24 GB |
|---|---|---|---|---|
| `qwen3-coder:30b` | short (1,226) | 102 (1,388) | 99.1 (1,406) | 124 (2,312) |
| | rules (4,984) | 93.0 (1,749) | 92.3 (1,786) | 114 (2,512) |
| | source (15,029) | 87.4 (1,754) | 86.2 (1,810) | 92.6 (2,208) |
| | share on GPU | 75% | 74% | 100% |
| `gemma4:e4b` | short (1,273) | 165 (8,527) | 178 (10,131) | 94.1 (4,241) |
| | rules (5,177) | 161 (9,242) | 173 (11,037) | 91.5 (4,556) |
| | share on GPU | 100% | 100% | 100% |

Readings:

- **The faster card buys nothing on the executor.** A quarter of `qwen3-coder:30b`
  sits in system RAM on both boxes, the CPU half sets the pace, and the two boxes have
  the same CPU: box 1 is within 3% of box 2, in both directions. §2a's 112 tok/s on
  box 1 was at ctx 8,192, which spills less.
- **Where the model fits, the 5080 shows**: `gemma4:e4b` decodes 7–8% faster than box 2
  and prefills about 19% faster, the same split §2a found with `bench.py`.
- **Whole residency is worth about 20% on the executor**: the A10 has less memory
  bandwidth than either card (600 GB/s) but holds all 20 GB, and decodes 124 against
  about 100. On a model that fits both, the lab cards are nearly twice the A10.
- So for this workload a box is sized by **VRAM, not by the card's tier**: a third
  16 GB box adds throughput, a faster 16 GB card does not.
- The load column read 0.0 s on both boxes (the models were already resident, so
  these were not true cold loads) and 40.4 / 24.5 s on the A10; load times are not
  compared here.

This settles which model the "about 100 tok/s" in §2 was: `qwen3-coder:30b` Q4_K_M at
ctx 16,384 (102, short prompt). See §8, item 2.

## 2c. Third machine: `d12-node-mosiac`

Probed and pre-installed 2026-09-23 by Claude Code running on the box itself. A
smaller, older machine than box 2 — roughly half of it on every axis that matters for
inference.

| Component | Spec |
|---|---|
| CPU | AMD Ryzen 5 3600, 6 cores / 12 threads (Zen 2; AVX2/FMA/F16C, no AVX-512) |
| RAM | 32 GB (30 Gi reported), 8 Gi swap |
| GPU | NVIDIA GeForce RTX 2070 SUPER, **8 GB VRAM** (8,192 MiB), compute 7.5, driver 595.91.07 / CUDA 13.2 |
| Storage | `/` on a 3 TB **spinning** HDD (Hitachi HUA5C3030); a 1 TB SSD (Crucial MX500) holds NTFS + EFI partitions — a Windows install, likely dual-boot. Left untouched. |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-34-generic |
| Network | Wired, DHCP, campus address (routable, not RFC1918; deliberately not recorded here, as for box 1) |
| Tailscale | Not installed |
| SSH server | Not installed |
| Local user | `d12-node-mosiac`, in `sudo` group but no passwordless sudo |

**Ollama install.** Without root, Ollama 0.34.3 went in user-space: the release tarball
extracted to `~/.local/ollama`, run as a `systemd --user` unit
(`~/.config/systemd/user/ollama.service`) with linger enabled so it starts at boot with
no one logged in. Bound to `127.0.0.1:11434` only — the campus address is routable, so
exposure waits for a Phase 1 decision. Unit environment: `OLLAMA_FLASH_ATTENTION=1`,
`OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_KEEP_ALIVE=30m`
(long keep-alive because cold loads come off the HDD). Ollama detected CUDA (cuda_v13
libs), 7.2 GiB VRAM available, and chose a 4,096-token default context.

**Models pulled** — the course's standard small lineup; everything fits fully on the GPU:

| Model | Loaded size | Decode (warm) | Prompt eval (warm) | Placement |
|---|---|---|---|---|
| `qwen3.5:0.8b` | 1.1 GB | 147–160 tok/s | 1,711 tok/s | 100% GPU |
| `qwen3.5:4b` | 3.1 GB | 86 tok/s | 493 tok/s | 100% GPU |
| `gemma4:e4b` | 3.2 GB | 83 tok/s | 887 tok/s | 100% GPU |
| `qwen2.5-coder:7b` | 4.6 GB | 76 tok/s | 3,346 tok/s | 100% GPU |
| `qwen3.5:9b` | 5.4 GB | 58 tok/s | 718 tok/s | 100% GPU |
| `nomic-embed-text` | 274 MB on disk | not measured | — | — |

Method: `/api/generate`, `num_predict=300`, `temperature=0`, `think=false`, one short
prompt, 4,096 context, one run cold then one warm. **Not `bench.py`** — these numbers
are not yet comparable row-for-row with the OCI tables. MEASURE[d12-mosiac-bench]: run
`bench.py` with the OCI parameters.

Not pulled: `qwen3:14b`, `gemma4:26b`, `qwen3-coder:30b-a3b`. None fits in 8 GB VRAM;
all would split onto the Zen 2 CPU. MEASURE[d12-mosiac-30b-offload]: if the coder is
wanted here anyway, measure `qwen3-coder:30b-a3b` with partial offload (32 GB RAM is
tight for it).

**Cold loads are the weak spot.** Reloading `qwen3.5:9b` after its pages left the
cache took 50 s (~130 MB/s, consistent with the HDD). The first-ever load of each
Qwen3.5 model took 65–93 s, which includes one-time startup cost; `qwen3.5:0.8b`
reloaded in 3.2 s once cached. Moving the model store to the SSD would fix this but
means reclaiming the Windows disk — MEASURE[d12-mosiac-ssd]: is the Windows install
needed by anyone?

**Blocked on sudo** (needs someone at the box or with the password): Tailscale,
`openssh-server`, and a DHCP reservation for MEASURE[d12-campus-ip].

**Where it fits.** Not a 30B box. A good small-model / modality station — the 4B–9B
chat models, the 7B coder, embeddings, or a Whisper node — which is the "by modality"
strategy in §5.

## 3. Remaining inventory

The lab contained **at least five more machines** to inspect beyond box 2; box 1 (§2a) and `d12-node-mosiac` (§2c) are done. Based on the instructor's
knowledge of the hardware:

| Machine | Expected spec | Status |
|---|---|---|
| Box 1 | Probably identical to box 2 (9800X3D, RTX 5070 Ti) | Measured 2026-09-23: `d12-node-flux`, RTX 5080 — not identical (§2a) |
| `d12-node-mosiac` | — | **Measured 2026-09-23** (§2c): Ryzen 5 3600, 32 GB, RTX 2070 SUPER 8 GB. Smaller than boxes 1–2; which expected slot it filled is unrecorded |
| Boxes 3–4 | Larger — possibly dual GPUs | MEASURE[d12-box-3], MEASURE[d12-box-4] |
| Boxes 5–6 | Unknown, expected at this level or better | MEASURE[d12-box-5], MEASURE[d12-box-6] |

The inventory step is: power up each box, enter BIOS to confirm CPU/RAM/GPU, install
the OS and Tailscale, and run the standard benchmark. This requires physical presence
in the lab.

## 4. Why this replaces the Oracle GPU track

*Correction, 2026-09-24:* the A10 was obtained after all. OCI approved one
`VM.GPU.A10.1` in the week this was written, and it ran as `sld-gpu` from 2026-09-23
(sketchgen `docs/plans/a10-benchmark.md`); §2b has its numbers beside the two boxes.
The argument below still holds on cost: the A10 is $2.00/hour against the trial
credit, and the boxes are free.

Plan B Track 2 proposed spending trial credit on an Oracle A10 GPU instance
(`VM.GPU.A10.1`, $2.00/hour) for speed comparisons and vLLM concurrency testing. That
track is blocked:

- **The 90-day account age gate.** Oracle's GPU limit increase requires accounts to be
  90+ days old. The demo tenancy (`sld-cloud`) was created 2026-09-01; day 91 is
  early December. This is not published policy — it was communicated in a form-letter
  response to the limit request (verbatim text in the instructor's records). A second
  request with a detailed academic justification is under internal review at Oracle as
  of 2026-09-23, but the timeline is uncertain.

- **Dedicated AI clusters are too expensive.** Oracle's managed Generative AI service
  offers a playground and on-demand API (useful for demos, not for projects), but
  dedicated clusters carry a 744 unit-hour minimum commitment (~$2,000+), far beyond
  the $300 trial credit.

The D12 lab machines sidestep all of this: no billing, no trial expiration, no limit
requests, no approval gates. One machine already exceeds the A10's estimated
performance. If even half the remaining boxes are comparable, the lab provides more
GPU capacity than the Oracle credit could have bought.

## 5. Proposed architecture

**Phase 1 — single box, campus-only (current).**
One machine running Ollama + Open WebUI, accessible on the campus network via its local
IP. Students use it from the lab or campus WiFi. No Tailscale on student devices. The
instructor manages the machine remotely over Tailscale.

MEASURE[d12-campus-ip]: confirm the machine gets a stable campus IP (DHCP reservation
or static assignment) and that campus WiFi can reach it.

**Phase 2 — multi-box pool.**
As machines are inventoried and brought online, each runs its own Ollama instance. One
Open WebUI instance fronts the pool — it can point at multiple Ollama backends and
students pick from a model menu without knowing which machine they are on.

Possible allocation strategies:

- **By student group.** Each team has "their" box. Simple, no load balancing.
- **By model size.** Dual-GPU boxes run the 70B models, single-GPU boxes run the
  30B coder, and students choose the model, not the machine.
- **By modality.** One box for the coder, one for vision/multimodal models, one for
  speech (Whisper). A studio with different tools at different stations.

MEASURE[d12-allocation]: which strategy works depends entirely on what the inventory
reveals — core count, VRAM per box, and whether the dual-GPU boxes have enough VRAM
per card to run large models.

**Phase 3 — authenticated access (if demand warrants).**
A Caddy reverse proxy with authentication (the same pattern as the OCI node's front
door) on one designated box, exposing the pool to the campus network or, if the
instructor chooses, the internet. Students log in with a shared token or individual
credentials. This is the same architecture as Plan A's chapter 5, now backed by GPU
instead of CPU.

## 6. Tailscale notes

- The instructor's Tailnet uses **GitHub login**, separate from the `newschool.edu`
  org Tailnet (which has no available seats).
- The free Tailscale plan allows **3 users and 100 devices**. For Phase 1–2, only the
  instructor needs to be on the Tailnet (for remote management). Students access the
  machines through the campus network, not Tailscale.
- If students eventually need Tailscale access (for off-campus use), they could join
  via their GitHub accounts — but this requires upgrading the Tailscale plan for more
  user seats, and is a Phase 3 concern at earliest.
- SSH from `sld-cloud` to the D12 machines requires the Tailnet ACL to permit it.
  As of 2026-09-23, SSH as user `dave` works (Tailscale connects) but hangs on
  command execution — likely a shell init or PAM module blocking on headless
  connections. MEASURE[d12-ssh-headless]: diagnose and fix so the OCI node can
  manage D12 boxes remotely.

## 7. What this means for the course

| Question | Before D12 | After D12 |
|---|---|---|
| Can a student get GPU inference? | Only with $2/hr Oracle credit, blocked by 90-day gate | Yes, for free, on campus |
| How fast is the self-hosted model? | 5–25 tok/s (CPU) | ~100 tok/s (GPU) |
| Can the class use it at once? | 1–4 parallel streams on the OCI node | One box handles 25+ students at 100 tok/s; the pool handles more |
| What happens when the credit expires? | Shrink to free tier (2–4 cores, 12–24 GB) | Nothing changes. The machines were always free |
| Where does the code run? | On Oracle's infrastructure, in another state | In the building, in a room you have a key to |

The last row is the one that matters most at an art school. "Self-hosted" said on a
cloud provider's VM is a white lie. Self-hosted said about a machine in your own lab
is the truth.

## 8. Open questions, in priority order

1. MEASURE[d12-full-inventory]: power up all boxes, record CPU/RAM/GPU for each.
2. MEASURE[d12-model-100toks]: run `bench.py` on box 2 with the same model and
   parameters as the OCI benchmarks, for a clean comparison table.
   *2026-09-24: half closed.* The model and settings are known (§2b): `qwen3-coder:30b`
   Q4_K_M at ctx 16,384, 102 tok/s on `sketchgen bench`. The `bench.py` run matched
   to the OCI tables is still open.
3. MEASURE[d12-dual-gpu]: do boxes 3–4 have dual GPUs? If so, what cards, how much
   VRAM each, and can Ollama use both (it can, via layer splitting)?
4. MEASURE[d12-campus-ip]: stable campus IP for each box, reachable from campus WiFi.
5. MEASURE[d12-ssh-headless]: fix the SSH hang so remote management works from
   `sld-cloud`.
6. MEASURE[d12-vllm]: on the dual-GPU boxes (if they exist), can vLLM serve a 30B+
   model across both cards with the concurrency numbers Plan B Track 2 wanted?
7. MEASURE[d12-power]: power draw per box under load. Free doesn't mean costless —
   the department pays the electricity. Even an estimate (PSU wattage × duty cycle)
   is better than nothing, for honesty.
8. MEASURE[d12-noise-heat]: these are workstation GPUs under sustained load in a
   shared lab. Are they loud? Do they heat the room? Practical constraints for a
   space students and faculty use.

## 9. What lands in the repo afterward

Once the inventory is complete:

- This dossier, updated with the full hardware table and benchmark results.
- A `docs/` guide — likely a section in the self-hosted AI kit or a standalone
  "lab cluster" guide — with the student-facing setup instructions.
- Updates to Plan B acknowledging that Track 2 (the GPU) is now the D12 cluster
  rather than an Oracle A10, and that the $300 credit is freed up for the OCI AI
  services (Speech, Vision, Media Flow) documented in `docs/oci-ai-services.md`.
- The `bench.py` results from D12 box 2, appended to or filed alongside the existing
  OCI benchmark results in `dossiers/sld-benchmark-results-*.md`, so the CPU-vs-GPU
  comparison is one table.

---

*The best infrastructure is the infrastructure you already have and forgot about.*
