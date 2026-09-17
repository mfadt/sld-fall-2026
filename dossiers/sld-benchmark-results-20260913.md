<!--
STATUS: MEASURED 2026-09-13, 13:49–14:22 UTC, on the demo node at 16 OCPU / 96 GB
(Ollama 0.34.0), by examples/week11-self-hosted-ai/sld-battery.sh: ctx 8192, thinking
off, one model resident at a time, page cache dropped before each model. Nine models,
no failures. The node was otherwise idle (baseline shows 2.3 GiB used before the run).

Verbatim copy of ~/bench/results-20260913-134952/sld-battery-20260913-134952.md from
the node. The node's internal hostname has been replaced with `node` (1 occurrence);
nothing else is altered. The report was written by the script, not by hand.

This is the measured counterpart to sld-benchmark-results-20260911.md, the 09-11
artefact whose script never benchmarked more than one model. The rows here are the
source of dossiers/self-hosted-ai-kit.md §6 "The same battery on a resized node" and of
node-16x96-first-day.md §3, which also carry the analysis (what scales, the decode
ceiling, why the MoE wins). Numbers are not repeated in prose there beyond what is here.

Known misreport, recorded not corrected: `gemma4:26b`'s RAM loaded of 1.4 GB is what
Ollama's /api/ps returned for a model that peaked at 22.2 GiB (first-day §3).

Not the free tier. The 4 OCPU / 24 GB table in dossiers/self-hosted-ai-kit.md §6 is still
the one that applies to a student's node.
-->

# Model battery — sld-cloud at 16 OCPU / 96 GB

Run 2026-09-13T14:22:31+00:00 by `sld-battery.sh`, ctx 8192, thinking off, one model resident at a time.
Page cache dropped before each model, so `Load` is cold and comparable with the 2026-09-04
numbers in `dossiers/self-hosted-ai-kit.md` §6; `warm load` is the same load out of page cache.

### Baseline — 2026-09-13T13:49:52+00:00
```
host:    node   Linux 6.17.0-1020-oracle aarch64
cores:   16
               total        used        free      shared  buff/cache   available
Mem:            94Gi       2.3Gi        90Gi       5.5Mi       1.6Gi        91Gi
Swap:           15Gi          0B        15Gi
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1       140G  108G   32G  78% /
ollama:  ollama version is 0.34.0
service: active
--- drop-in ---
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_KEEP_ALIVE=30m"
Environment="OLLAMA_CONTEXT_LENGTH=32768"
--- lscpu ---
CPU(s):                                  16
Model name:                              Neoverse-N1
Flags:                                   fp asimd evtstrm aes pmull sha1 sha2 crc32 atomics fphp asimdhp cpuid asimdrdm lrcpc dcpop asimddp
```

## Results

| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Notes |
|---|---|---|---|---|---|---|---|
| `qwen3.5:0.8b` | 1.0 GB | 1.5 GB | 413.0 | 68.9 | 9.7 | 15.2 | peak 4.1 GiB; warm load 3.6 s |
| `qwen3.5:4b` | 3.4 GB | 3.9 GB | 101.4 | 23.4 | 39.6 | 47.5 | peak 6.9 GiB; warm load 6.4 s |
| `qwen2.5-coder:7b` | 4.7 GB | 5.5 GB | 67.3 | 19.2 | 59.9 | 65.7 | peak 7.5 GiB; warm load 8.4 s |
| `qwen3:8b` | 5.2 GB | 6.7 GB | 57.8 | 17.3 | 69.5 | 73.7 | peak 8.6 GiB; warm load 7.9 s |
| `qwen3.5:9b` | 6.6 GB | 6.3 GB | 61.2 | 14.2 | 65.6 | 91.4 | peak 9.5 GiB; warm load 9.9 s |
| `gemma4:e4b` | 9.6 GB | 9.6 GB | 103.4 | 20.4 | 39.6 | 57.2 | peak 7.2 GiB; warm load 8.2 s |
| `qwen3:14b` | 9.3 GB | 10.9 GB | 33.2 | 10.1 | 121.3 | 130.7 | peak 12.6 GiB; warm load 13.4 s |
| `gemma4:26b` | 18.6 GB | 1.4 GB | 76.5 | 21.5 | 53.6 | 263.6 | peak 22.2 GiB; warm load 23.6 s |
| `qwen3-coder:30b-a3b-q4_K_M` | 18.6 GB | 19.6 GB | 70.7 | 33.5 | 56.8 | 262.0 | peak 20.6 GiB; warm load 26.4 s |

## Per-prompt detail

```
### gemma4_26b
== gemma4:26b  (ctx 8192, think off)
  short  in    30 tok @   78.3 tok/s   out   79 tok @  17.3 tok/s   ttft    0.4s   wall    5.0s
  code   in    50 tok @   85.4 tok/s   out  300 tok @  25.7 tok/s   ttft    0.6s   wall   12.3s
  long   in  4103 tok @   76.5 tok/s   out  182 tok @  15.0 tok/s   ttft   53.6s   wall   65.8s

### gemma4_e4b
== gemma4:e4b  (ctx 8192, think off)
  short  in    26 tok @   87.2 tok/s   out   90 tok @  20.2 tok/s   ttft    0.3s   wall    4.8s
  code   in    46 tok @   93.2 tok/s   out  300 tok @  20.6 tok/s   ttft    0.5s   wall   15.0s
  long   in  4099 tok @  103.4 tok/s   out  289 tok @  18.5 tok/s   ttft   39.6s   wall   55.3s

### qwen2.5-coder_7b
== qwen2.5-coder:7b  (ctx 8192, think off)
  short  in    46 tok @  143.8 tok/s   out   96 tok @  19.4 tok/s   ttft    0.3s   wall    5.3s
  code   in    64 tok @  122.9 tok/s   out  256 tok @  18.9 tok/s   ttft    0.5s   wall   14.0s
  long   in  4035 tok @   67.3 tok/s   out   68 tok @  15.1 tok/s   ttft   59.9s   wall   64.5s

### qwen3-coder_30b-a3b-q4_K_M
== qwen3-coder:30b-a3b-q4_K_M  (ctx 8192, think off)
  short  in    25 tok @  109.7 tok/s   out   93 tok @  34.6 tok/s   ttft    0.2s   wall    2.9s
  code   in    43 tok @  114.1 tok/s   out  300 tok @  32.5 tok/s   ttft    0.4s   wall    9.6s
  long   in  4014 tok @   70.7 tok/s   out  213 tok @  16.8 tok/s   ttft   56.8s   wall   69.5s

### qwen3.5_0.8b
== qwen3.5:0.8b  (ctx 8192, think off)
  short  in    29 tok @  477.5 tok/s   out   82 tok @  68.6 tok/s   ttft    0.1s   wall    1.3s
  code   in    47 tok @  545.4 tok/s   out  300 tok @  69.3 tok/s   ttft    0.1s   wall    4.4s
  long   in  4018 tok @  413.0 tok/s   out  297 tok @  60.8 tok/s   ttft    9.7s   wall   14.7s

### qwen3.5_4b
== qwen3.5:4b  (ctx 8192, think off)
  short  in    29 tok @   87.0 tok/s   out   90 tok @  23.8 tok/s   ttft    0.3s   wall    4.2s
  code   in    47 tok @   92.2 tok/s   out  300 tok @  22.9 tok/s   ttft    0.5s   wall   13.7s
  long   in  4018 tok @  101.4 tok/s   out  300 tok @  16.3 tok/s   ttft   39.6s   wall   58.1s

### qwen3.5_9b
== qwen3.5:9b  (ctx 8192, think off)
  short  in    29 tok @   53.5 tok/s   out   85 tok @  14.1 tok/s   ttft    0.5s   wall    6.6s
  code   in    47 tok @   59.3 tok/s   out  300 tok @  14.2 tok/s   ttft    0.8s   wall   21.9s
  long   in  4018 tok @   61.2 tok/s   out  300 tok @  13.1 tok/s   ttft   65.6s   wall   88.6s

### qwen3_14b
== qwen3:14b  (ctx 8192, think off)
  short  in    33 tok @   40.5 tok/s   out   74 tok @  10.3 tok/s   ttft    0.8s   wall    8.0s
  code   in    51 tok @   42.3 tok/s   out  169 tok @   9.8 tok/s   ttft    1.2s   wall   18.5s
  long   in  4022 tok @   33.2 tok/s   out  110 tok @   7.5 tok/s   ttft  121.3s   wall  136.0s

### qwen3_8b
== qwen3:8b  (ctx 8192, think off)
  short  in    33 tok @   71.4 tok/s   out   61 tok @  18.1 tok/s   ttft    0.5s   wall    3.8s
  code   in    51 tok @   77.7 tok/s   out  300 tok @  16.6 tok/s   ttft    0.7s   wall   18.8s
  long   in  4022 tok @   57.8 tok/s   out  150 tok @  11.8 tok/s   ttft   69.5s   wall   82.3s

```
