# D12 lab cluster — idle GPU workstations as self-hosted AI infrastructure

**Instructor research note · PSAM 5600 B, Fall 2026 · written 2026-09-23**

<!--
STATUS: INVENTORY PENDING. One machine powered up and measured; five or more to
inspect. Conventions same as other dossiers: MEASURE[...] marks something the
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

## 2. First machine: `d12-node-profcarroll`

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

## 3. Remaining inventory

The lab contains **at least five more machines** to inspect. Based on the instructor's
knowledge of the hardware:

| Machine | Expected spec | Status |
|---|---|---|
| Box 2 | Probably identical to box 1 (9800X3D, RTX 5070 Ti) | MEASURE[d12-box-2] |
| Boxes 3–4 | Larger — possibly dual GPUs | MEASURE[d12-box-3], MEASURE[d12-box-4] |
| Boxes 5–6 | Unknown, expected at this level or better | MEASURE[d12-box-5], MEASURE[d12-box-6] |

The inventory step is: power up each box, enter BIOS to confirm CPU/RAM/GPU, install
the OS and Tailscale, and run the standard benchmark. This requires physical presence
in the lab.

## 4. Why this replaces the Oracle GPU track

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
2. MEASURE[d12-model-100toks]: run `bench.py` on box 1 with the same model and
   parameters as the OCI benchmarks, for a clean comparison table.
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
- The `bench.py` results from D12 box 1, appended to or filed alongside the existing
  OCI benchmark results in `dossiers/sld-benchmark-results-*.md`, so the CPU-vs-GPU
  comparison is one table.

---

*The best infrastructure is the infrastructure you already have and forgot about.*
