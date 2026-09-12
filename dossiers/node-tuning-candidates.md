<!-- STATUS: 2026-09-12. Read-only survey of the demo node (Ampere A1, 4 OCPU / 24 GB,
Ubuntu 24.04, Ollama 0.34.0, Open WebUI 0.11.3) plus the ollama journal back to
2026-09-02, the kernel log, the Open WebUI config table, and one A/B run of transparent
hugepages on qwen3.5:4b. Nothing here has been applied to the node; the THP setting was
restored to `madvise` after the run. Every claim below is either measured today (marked
**measured**), read from a log (**journal**), or arithmetic (**arithmetic**). -->

# Node tuning candidates — what the five dossiers have not tried yet

The five node dossiers settled the big knobs: context length, keep-alive, flash
attention, q8_0 KV, swap, one model at a time, and which model. This document lists
what is left, ranked by how much it would change a student's afternoon, with the
evidence for each. It was produced by reading the docs and dossiers first, so nothing
here repeats a knob that is already in a profile.

Three of the items are not tunings but discrepancies between what the guides say and
what the demo node is doing (§1.3, §1.4, §2.2). Those are the cheapest wins.

## 1. Measured on the node today

### 1.1 Three model loads died at Ollama's 5-minute load timeout

**Journal.** `OLLAMA_LOAD_TIMEOUT` is unset, so the default `5m0s` applies (visible
in the `server config` line at every service start). The journal has three
`msg="Load failed" ... error="timed out ..."` entries:

| When | Model | Cold load measured elsewhere |
|---|---|---|
| 2026-09-06 22:38 | `qwen3-coder:30b-a3b-q4_K_M` | 226.8 s (`bench-30b.log`), ~280 s (harness) |
| 2026-09-09 04:07 | `qwen3-coder:30b-a3b-q4_K_M` | same |
| 2026-09-11 00:20 | `gemma4:26b` | ~4.5 min (harness §3.1) |

The 30b's cold load sits within 20–70 s of the timeout, and the boot volume's
throughput is shared, so it will lose that race some mornings. This is one mechanism
behind "a cold start that lies" (coder-tools): the client gives up, *and* Ollama
gives up, and `Restart=always` starts the read again from zero.

**Candidate:** add `Environment="OLLAMA_LOAD_TIMEOUT=15m"` to both profiles. No cost
when the load is fast. Any model that genuinely needs 15 minutes does not belong on
the node, so the number can be that generous.

### 1.2 Cold-load speed is the boot volume's size, and the volume is not at the free-tier maximum

**Measured.** A 2 GiB direct read (`iflag=direct`, page cache bypassed) from an
uncached model blob ran at 76.0 MB/s; the same read buffered, with the current 2 MiB
read-ahead, ran at 69.6 MB/s. Read-ahead is not the limit. The device is.

**Arithmetic.** OCI's Balanced block-volume tier is rated at 480 KB/s per GB of
volume. The boot volume is 145 GB: 145 × 0.48 = 69.6 MB/s. The measured number *is*
the rating. Always Free allows 200 GB of block storage in total, and this node uses
145 GB of it.

**Candidate:** resize the boot volume to 200 GB (online resize in the console, then
`sudo growpart /dev/sda 1 && sudo resize2fs /dev/sda1`). Expected: 96 MB/s, i.e.
every cold load about 28 % shorter (the 30b from ~245 s to ~195 s), plus 55 GB of
disk on a volume that is 77 % full (see §3.2). Cost: none within the free tier;
it is the same 200 GB allowance the guides already mention. `MEASURE[volume-200]`:
re-run the direct read after the resize; the tier rating predicts 96 MB/s.

### 1.3 Open WebUI is still generating titles, tags and follow-ups with the chat model

**Measured** from the `config` table in `webui.db`:

```
task.model.default   = ""      (empty = use the chat model itself)
task.title.enable    = true
task.tags.enable     = true
task.follow_up.enable = true
task.autocomplete.enable = false
```

The kit guide recommends these off, or pointed at `qwen3.5:0.8b`. On the demo node
they are on. What that costs on a 4-core CPU: after every assistant turn the UI sends
the whole conversation back to `qwen3.5:4b` with a follow-up-suggestions prompt
appended (prefix-cached, so mostly generation: ~60–100 tokens at 7–9 tok/s, 8–14 s of
full CPU), and after the first turn of each chat it does the same twice more for a
title and tags. The student's *next* prompt queues behind those (`NUM_PARALLEL=1`).
None of this is visible in the UI except as a slow second turn.

**Candidate:** Admin Panel → Settings → Interface: turn off Follow-up, Tags, and
Title generation (three switches). If titles are wanted, set the task model to
`qwen3.5:0.8b` *and* raise `OLLAMA_MAX_LOADED_MODELS` to 2 (§1.4), or the task model
evicts the chat model every turn.

### 1.4 `OLLAMA_MAX_LOADED_MODELS=1` makes every document upload evict the chat model

**Journal + config.** Open WebUI's embedding engine is Ollama with
`nomic-embed-text` (274 MB). With one loaded model allowed, the first chunk of any
uploaded file or knowledge query loads `nomic-embed-text`, which evicts the chat
model; the next chat turn reloads it — 47 s warm for the 4b today (`load_duration` in
the A/B run below), one to four minutes cold for anything larger. The config also has
`rag.embedding_batch_size = 1`, so a 100-chunk PDF is 100 separate embedding requests.

The kit guide floats `MAX_LOADED_MODELS=2` for a task model but never adopted it. The
embedder is the stronger reason: it is a quarter of a gigabyte, it never competes for
CPU with generation (embedding calls are short), and its presence in RAM costs
nothing measurable.

**Candidate:** chat profile `OLLAMA_MAX_LOADED_MODELS=2`; Open WebUI Admin →
Documents → embedding batch size 32. `MEASURE[embed-evict]`: upload a ten-page PDF
with each setting and time the next chat turn.

### 1.5 Transparent hugepages: the weights live in 4 KB pages

**Measured.** `/sys/kernel/mm/transparent_hugepage/enabled` is `madvise` (Ubuntu's
default). llama.cpp's CPU buffers are plain allocations without `madvise(MADV_HUGEPAGE)`,
so the 10.5 GB of repacked weights for `qwen3:14b` sit in 2.7 million 4 KB pages
(`AnonHugePages: 0 kB` while it was loaded). Token generation on this node is a memory
stream over those pages at ~30 GB/s; a TLB miss per 4 KB is the classic cost.

A/B on `qwen3.5:4b`, 1,000-token prompt, 160-token answer, temperature 0, three
runs each, model reloaded between settings:

| Setting | Prompt eval (tok/s), runs 1–3 | Generation (tok/s), runs 1–3 | `AnonHugePages` |
|---|---|---|---|
| `madvise` (current) | 31.5 / 31.5 / 31.3 | 7.48 / 9.11 / 8.95 | 0 kB |
| `always` | 31.8 / 31.9 / 31.3 | 9.02 / 8.95 / 8.79 | 4,646,912 kB (the whole model) |
| `madvise` again | 30.6 / 31.3 / 31.8 | 8.90 / 8.85 / 9.09 | 0 kB |

The 7.48 in the first row is the first generation after a load, not the setting; the
same dip does not recur. With `always`, the kernel did back the entire 4.4 GB of
weights with 2 MB pages, and it changed nothing: prompt eval and generation are
within run-to-run noise (about ±2 %) in both directions. Caveat: another model was
running benchmarks on the node during at least part of this window, so treat these
as "no large effect", not as a precise null.

**Candidate:** **none.** Leave `madvise`. The N1's memory stream through repacked
Q4 blocks is not TLB-bound at this size; the classic hugepage win does not apply.
Closed today, so it need not be reopened. (If anyone wants to retry on the 30b, the
knob is `echo always | sudo tee /sys/kernel/mm/transparent_hugepage/enabled` before
the load; it is not persistent across reboots and was restored after this run.)

### 1.6 The shipped CPU library is already the right one for Neoverse-N1

**Measured.** `/proc/<llama-server>/maps` shows `libggml-cpu-armv8.2_2.so` loaded, and
the runner reports `NEON = 1 | ARM_FMA = 1 | FP16_VA = 1 | DOTPROD = 1 | REPACK = 1`.
The N1 has `asimddp` and no `i8mm`, no `sve`, so the armv8.6 and armv9.2 variants
cannot be used and a `-DGGML_NATIVE=ON` build would select the same instructions.
The Q4_K_M weights are already repacked for dotprod (`CPU_REPACK model buffer size =
8021.85 MiB` of 8,840 for the 14b).

This narrows two open hypotheses from the kit plan: hypothesis 5 (bare llama.cpp,
"~10 % wrapper cost") has no instruction-selection headroom left; whatever it would
buy comes only from flags Ollama does not expose (§4.2). And `MEASURE[q4-ab]`
(Q4_0 vs Q4_K_M) is worth less than it was when Q4_0 was the only repacked format;
expect single digits.

### 1.7 Ollama 0.34.0 now turns flash attention on under `auto`

**Journal.** Every dossier was measured on 0.33.2; the node runs 0.34.0. With no
`OLLAMA_FLASH_ATTENTION` set, the runner is started with `--flash-attn auto` and
llama.cpp logs `resolve_fused_ops: Flash Attention enabled` for `qwen3:14b`. The
harness's "auto is not a promise" stands as advice (keep `=1` in the coder profile),
but the chat profile is already getting flash attention, which means q8_0 KV would
work there too (§2.1).

## 2. Configuration not in either profile

### 2.1 Put `OLLAMA_FLASH_ATTENTION=1` and `OLLAMA_KV_CACHE_TYPE=q8_0` in the chat profile as well

**Arithmetic** from the journal's `llama_kv_cache: size` lines at 8,192:
`qwen3:14b` 1,280 MiB f16 → 640 MiB q8_0; the 30b and `qwen2.5-coder:7b` scale the
same way. That is 0.6–1 GB back inside the 30b's 4.5 GB headroom, and it makes the two
profiles differ in exactly two lines (`KEEP_ALIVE`, `CONTEXT_LENGTH`), which is
easier to teach and harder to get wrong. `MEASURE[q8-kv-chat]`: generation tok/s
with f16 vs q8_0 KV on the 4b at 8k; q8_0 costs a dequantise in attention, expected
within noise on CPU at this window.

### 2.2 needrestart is what restarts Ollama after unattended upgrades

`MEASURE[upgrade-window]` asks whether the nightly restart comes from a package hook
or from `needrestart`. Ollama is not an apt package, so no package hook touches it;
`needrestart`, run by apt's post-invoke hook, restarts any service whose processes map
a library that was just replaced (libc, libstdc++, libgomp). `/etc/needrestart/conf.d/`
contains only the README. The journal shows 22 `Started ollama.service` lines in ten
days; most are profile switches, but the 06:58 one in the harness dossier is this.

**Candidate:** one file, `/etc/needrestart/conf.d/ollama.conf`:

```
$nrconf{override_rc}{qr(^ollama\.service$)} = 0;
```

Ollama then keeps running on its old libraries until someone restarts it on purpose.
The security trade: Ollama links its own vendored llama.cpp and Go runtime, not the
system libc for anything network-facing on 127.0.0.1, so deferring the restart to the
next manual switch is defensible for a node that only listens on loopback.

### 2.3 A warm-up unit, not a warm-up script

The harness dossier notes "pre-warming after upgrades (script exists, effect
unmeasured)". A systemd unit removes the human from the loop:

```
# /etc/systemd/system/ollama-warm.service
[Unit]
Description=Load the default model after Ollama starts
After=ollama.service
PartOf=ollama.service          # restarts whenever ollama restarts
Requires=ollama.service

[Service]
Type=oneshot
ExecStartPre=/bin/sh -c 'until curl -sf http://127.0.0.1:11434/api/version; do sleep 2; done'
ExecStart=/usr/bin/curl -s http://127.0.0.1:11434/api/generate -d '{"model":"qwen3.5:4b","keep_alive":-1}'

[Install]
WantedBy=ollama.service
```

An empty-prompt `/api/generate` loads the model and returns. With `PartOf=`, every
`systemctl restart ollama` (including a profile switch) re-warms without anyone
remembering to. The model name should come from the same place the profile does; the
`coder-node.sh apply` step could write it.

### 2.4 Keep the *next* model's file in the page cache

**Journal.** Warm-versus-cold is the largest ratio on the node: `gemma4:e4b` loads in
12 s from page cache and 2 min 15 s from disk (coder-tools); `qwen3:14b` took 20 s at
00:04 today from a cache still holding it and 90 s cold in `bench.log`. Ollama loads
weights into anonymous memory (`--load-mode none`, "disabling mmap for llama-server
load by default reason=cpu"), so the page cache is *free* to hold something else.
While the 4b (3.9 GB resident) and the UI (0.8 GB) are up, about 18 GB of page cache
is available — enough for the 30b's 18.6 GB blob, nearly.

**Candidate:** after warming the default model, read the second model's blob once:

```
sudo cat /usr/share/ollama/.ollama/models/blobs/$(ollama show qwen3.5:9b --modelfile | awk '/^FROM/{print $2}' | xargs basename) > /dev/null
```

(`vmtouch -t` does the same and reports what stayed.) The switch to that model is then
bounded by repack CPU time (~20 s for 8 GB), not by the 70 MB/s volume. This is the
one that makes "the 30b for the headline demo" usable in a class: warm it during the
first ten minutes. Caveat: once the 30b is *loaded*, its 19 GB of anonymous memory
squeezes the cache, so switching back to the 4b is a 45 s disk read. Note for the
guide: this is why `free` on this node shows "used 12 G, buff/cache 11 G" — the
cache is not the model. `MEASURE[page-warm]`: time `ollama run qwen3.5:9b` cold,
after `cat`, and after a 30b load.

### 2.5 Give Ollama scheduling priority over everything else on the four cores

The `in-anger` runs put `delegate.py`, Open WebUI, Docker, and Oracle's fluentd on the
same four cores as `llama-server` (`n_threads = 4`). Systemd's cgroup v2 weights are
the clean way to say who wins when they collide:

```
# /etc/systemd/system/ollama.service.d/override.conf, [Service]
CPUWeight=1000
IOWeight=1000
```

Default weight is 100, so the runner gets ten shares to each other service's one when
contended and nothing changes when it is not. Zero risk; no restart of anything but
Ollama. `MEASURE[cpuweight]`: gen tok/s on the 4b with and without the weight while
`delegate.py` runs its review pass.

### 2.6 Cold-start clients: the load timeout is the number to match

OpenCode gives up at 5 m 0 s and Claude Code at 5 m 59 s (coder-tools §2). With §1.1
raised to 15 m, the *client* is the only thing that lies. Both tools honour a
request-timeout setting; the guide could pin it to 15 m too, so the first request of
the day waits instead of failing and being retried from cache.

## 3. Housekeeping the memory budget is paying for

### 3.1 Idle residents

**Measured** RSS while the 14b was loaded: Open WebUI 832 MB (the guide's 0.73 GB),
Oracle `unified-monitoring-agent` (fluentd + ruby) 85 MB, `fwupd` 39 MB, `snapd`
30 MB, `multipathd` 25 MB, plus `udisks2`, `rpcbind`, `iscsid`. Roughly 200 MB is
disable-able (`unified-monitoring-agent`, `fwupd`, `udisks2`, `rpcbind`); `iscsid`
and `multipathd` stay because OCI images expect them. On most machines 200 MB is
noise; on this one the 30b leaves 4.5 GB, and the harness watched `gemma4:26b` OOM
with 0.7 GB to spare.

### 3.2 Disk is at 77 % and a third of it is models the ladder rejected

`ollama list` totals 72 GB. Not in any current recommendation: `gemma4:26b` (18 GB,
rejected for OOM), `qwen3:8b` (5.2 GB, lost every column to `qwen3.5:9b`),
`qwen2:latest` (4.7 GB, never in the ladder). Removing the three frees ~28 GB.
`docker system df` also reports 6.5 GB of reclaimable image data; check
`docker images -a` for an untagged older Open WebUI layer before `docker image prune`.

## 4. Model-side findings the dossiers can use

### 4.1 `MEASURE[non-swa-model]`: Qwen3.5 is not the control you want

**Journal.** Every Qwen3.5 load prints `llama_memory_recurrent: size = ...` beside the
KV cache: the 9b has 32 recurrent layers and 8 attention layers (`llama_kv_cache:
512 MiB (16384 cells, 8 layers)`), the 0.8b 24 and 6. Recurrent state cannot be rewound
any more than a sliding window can, so llama.cpp protects it with the same
checkpoints (`context checkpoints enabled, max = 32`), and a prefix invalidation costs
the same full re-process the harness saw with Gemma's SWA. The pure-attention models
on the node are `qwen3:14b` (`is_swa_any = 0`, no recurrent line) and
`qwen2.5-coder:7b` (32k ceiling). **Arithmetic** for the 14b as a 64k coder host:
10.9 GB weights + 5 GB q8_0 KV (1,280 MiB per 8k, f16, halved) ≈ 16 GB. Fits beside
the UI with 6 GB to spare — the "fits on size; untested" line in the harness now has
its number.

The same lines answer why `gemma4:26b` did not fit at 64k when its KV is small: its
per-checkpoint SWA cache is 200 MiB and up to 32 are kept, so a long session can grow
by 6.4 GB on top of the 15.8 GB weights + 1.1 GB projector + 0.4 GB MTP draft. The
harness watched RSS climb from 20 to 22.7 GB; that is the checkpoint ladder. For
`gemma4:e4b` the same ladder tops out at 32 × 53 MiB ≈ 1.7 GB, which is why it
survives. Ollama does not expose llama.cpp's `--ctx-checkpoints`.

### 4.2 Speculative decoding is the only lever above the bandwidth ceiling

**Arithmetic** from `bench.log`: generation tok/s × bytes read per token is constant on
this node — `qwen3:14b` 8.8 GB × 3.7 = 33 GB/s, `qwen3.5:4b` 3.4 GB × 7.5–9 =
26–31 GB/s, the 30b-a3b ~2 GB active × 14 = 28 GB/s. Nothing in the Ollama env can
move that number. Two things can: fewer bytes (a smaller quant, which `MEASURE[q4-ab]`
covers) or verifying several tokens per weight pass. `gemma4:26b` already does the
latter — its runner line carries `--spec-type draft-mtp` and its Modelfile
`draft_num_predict 3` — which is presumably why it looked fast before it ran out of
memory. No Qwen3.5 load shows a draft. Running `llama-server` directly with
`--model-draft qwen3.5:0.8b` under `qwen3.5:9b` (same tokenizer) is the one concrete
gain hypothesis 5's bare-llama.cpp path could still deliver; on paper 1.4–1.8× on
code. That is a Week 13+ experiment, not a guide.

### 4.3 Batch size is exposed and unmeasured

Ollama starts the runner with `-b 1024 -ub 1024` (llama.cpp's own CPU default is
`-ub 512`). The per-request `num_batch` option changes it without a profile switch.
Prompt eval is the node's binding constraint (15–20 tok/s), and the 1,024-token
micro-batch's 300 MiB compute buffer is larger than the N1's shared L3. `MEASURE[ubatch]`:
prefill tok/s on a 4,000-token prompt at `num_batch` 256 / 512 / 1024, 4b and 14b.

## 5. Order to try them

1. §1.3 and §1.4 — UI switches and one env line; students feel these on the second turn.
2. §1.1 — one env line; removes a whole class of "it just failed" mornings.
3. §2.2 + §2.3 — the node is warm every morning without a person.
4. §1.2 — a console click and two commands; every cold load 28 % shorter, disk fixed.
5. §2.4 — a `cat`; makes model switching in class a one-minute affair.
6. §2.1, §2.5 — measurable, small, free. (§1.5 is closed: no effect.)
7. §4 — for the dossiers, not the guides.
