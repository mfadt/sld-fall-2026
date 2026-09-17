# Benchmark Results

<!--
STATUS: RAW ARTEFACT of the 2026-09-11 run, kept for the record. Read the note
below before quoting anything from it.

The node's internal hostname has been replaced with `node` throughout (10
occurrences); nothing else in the captured output is altered.
-->

> **This file's model table was not measured on 2026-09-11.** The run that produced
> this file benchmarked `qwen3:14b` and nothing else, because
> `run_sld_benchmark_v2.sh` expanded its model array locally inside an ssh string
> (see `dossiers/node-16x96-first-day.md` §1). Everything below the baseline is
> either raw capture from that run or a table carried over from the 2026-09-02 and
> 2026-09-04 sessions. The one genuine result here is the `qwen3:14b` row, which
> agrees with the 09-04 measurement within noise — an accidental reproducibility
> check. For measured numbers on this hardware, use `dossiers/self-hosted-ai-kit.md` §6.
>
> **Correction, 2026-09-13:** there is no inherited table in this file. Rebuilt from the
> five raw `results/` files (`baseline.txt`, `setup.log`, `ollama.log`, `models.log`,
> `benchmark_raw.md`) with the hostname redacted, the body below diffs clean against
> them: everything is raw capture from the 09-11 run. The only table is the empty header
> `bench.py` prints plus its one `qwen3:14b` row; the 09-02 / 09-04 table that row is
> compared against lives in `dossiers/self-hosted-ai-kit.md` §6, not here. Two more things
> that look like corruption and are not: the pull block repeats three times because
> `models.log` was appended to (`>>`) across three invocations of the script, with the
> models already on disk (hence 0.25 s per pull); the benchmark block appears twice
> because `benchmark_raw.md` was appended to across two, and the first attempt's long
> prompt died with "Remote end closed connection" when a concurrent invocation
> re-installed Ollama and restarted the service. The literal `\n` before each heading
> is `echo` without `-e`.

## Baseline
aarch64
4
Model name:                              Neoverse-N1
Flags:                                   fp asimd evtstrm aes pmull sha1 sha2 crc32 atomics fphp asimdhp cpuid asimdrdm lrcpc dcpop asimddp
               total        used        free      shared  buff/cache   available
Mem:            23Gi        11Gi       279Mi       5.5Mi        11Gi        11Gi
Swap:           15Gi        28Ki        15Gi
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1       140G  107G   34G  77% /
Chain INPUT (policy ACCEPT)
num  target     prot opt source               destination         
1    ACCEPT     0    --  0.0.0.0/0            0.0.0.0/0            state RELATED,ESTABLISHED
2    ACCEPT     1    --  0.0.0.0/0            0.0.0.0/0           
3    ACCEPT     0    --  0.0.0.0/0            0.0.0.0/0           
4    ACCEPT     6    --  0.0.0.0/0            0.0.0.0/0            state NEW tcp dpt:22
5    REJECT     0    --  0.0.0.0/0            0.0.0.0/0            reject-with icmp-host-prohibited
\n## Prerequisites
Hit:1 http://ports.ubuntu.com/ubuntu-ports noble InRelease
Hit:2 http://ports.ubuntu.com/ubuntu-ports noble-updates InRelease
Hit:3 http://ports.ubuntu.com/ubuntu-ports noble-backports InRelease
Hit:4 http://ports.ubuntu.com/ubuntu-ports noble-security InRelease
Reading package lists...
Building dependency tree...
Reading state information...
All packages are up to date.
Reading package lists...
Building dependency tree...
Reading state information...
Calculating upgrade...
Get more security updates through Ubuntu Pro with 'esm-apps' enabled:
  libzvbi-common python3-pip-whl libcjson1 libavdevice60 ffmpeg libpostproc57
  python3-wheel libmbedcrypto7t64 libavcodec60 libzvbi0t64 libavutil58
  libswscale7 python3-pip libswresample4 gh libavformat60 libavfilter9
Learn more about Ubuntu Pro at https://ubuntu.com/pro
0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.
Reading package lists...
Building dependency tree...
Reading state information...
docker.io is already the newest version (29.1.3-0ubuntu3~24.04.2).
docker-compose-v2 is already the newest version (2.40.3+ds1-0ubuntu1~24.04.1).
unattended-upgrades is already the newest version (2.9.1+nmu4ubuntu1).
htop is already the newest version (3.3.0-4build1).
curl is already the newest version (8.5.0-2ubuntu10.13).
git is already the newest version (1:2.43.0-1ubuntu7.3).
build-essential is already the newest version (12.10ubuntu1).
0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.
\n## Ollama Service
WARNING: No NVIDIA/AMD GPU detected. Ollama will run in CPU-only mode.
● ollama.service - Ollama Service
     Loaded: loaded (/etc/systemd/system/ollama.service; enabled; preset: enabled)
    Drop-In: /etc/systemd/system/ollama.service.d
             └─override.conf
     Active: active (running) since Sat 2026-09-12 00:04:00 UTC; 7ms ago
   Main PID: 690255 (ollama)
      Tasks: 1 (limit: 28649)
     Memory: 2.2M (peak: 2.2M)
        CPU: 2ms
     CGroup: /system.slice/ollama.service
             └─690255 /usr/local/bin/ollama serve

Sep 12 00:04:00 node systemd[1]: Started ollama.service - Ollama Service.
Sep 12 00:04:00 node ollama[690255]: time=2026-09-12T00:04:00.929Z level=INFO source=routes.go:1965 msg="server config" env="map[CUDA_VISIBLE_DEVICES: GGML_VK_VISIBLE_DEVICES: GPU_DEVICE_ORDINAL: HIP_VISIBLE_DEVICES: HSA_OVERRIDE_GFX_VERSION: HTTPS_PROXY: HTTP_PROXY: LLAMA_ARG_FIT: LLAMA_ARG_FIT_TARGET: NO_PROXY: OLLAMA_CONTEXT_LENGTH:8192 OLLAMA_DEBUG:INFO OLLAMA_DEBUG_LOG_REQUESTS:false OLLAMA_EDITOR: OLLAMA_FLASH_ATTENTION:false OLLAMA_GO_TEMPLATE:true OLLAMA_GPU_OVERHEAD:0 OLLAMA_HOST:http://127.0.0.1:11434 OLLAMA_IGPU_ENABLE: OLLAMA_KEEP_ALIVE:30m0s OLLAMA_KV_CACHE_TYPE: OLLAMA_LLM_LIBRARY: OLLAMA_LOAD_TIMEOUT:5m0s OLLAMA_MAX_LOADED_MODELS:1 OLLAMA_MAX_QUEUE:512 OLLAMA_MAX_TRANSFER_STREAMS:4 OLLAMA_MODELS:/usr/share/ollama/.ollama/models OLLAMA_NOHISTORY:false OLLAMA_NOPRUNE:false OLLAMA_NO_CLOUD:false OLLAMA_NUM_PARALLEL:1 OLLAMA_ORIGINS:[http://localhost https://localhost http://localhost:* https://localhost:* http://127.0.0.1 https://127.0.0.1 http://127.0.0.1:* https://127.0.0.1:* http://0.0.0.0 https://0.0.0.0 http://0.0.0.0:* https://0.0.0.0:* app://* file://* tauri://* vscode-webview://* vscode-file://*] OLLAMA_REMOTES:[ollama.com] OLLAMA_SCHED_SPREAD:false OLLAMA_VULKAN:true ROCR_VISIBLE_DEVICES: http_proxy: https_proxy: no_proxy:]"
Sep 12 00:04:00 node ollama[690255]: time=2026-09-12T00:04:00.929Z level=INFO source=routes.go:1967 msg="Ollama cloud disabled: false"
Sep 12 00:04:00 node ollama[690255]: time=2026-09-12T00:04:00.934Z level=INFO source=images.go:957 msg="total blobs: 41"
Sep 12 00:04:00 node ollama[690255]: time=2026-09-12T00:04:00.934Z level=INFO source=images.go:964 msg="total unused blobs removed: 0"
Sep 12 00:04:00 node ollama[690255]: time=2026-09-12T00:04:00.935Z level=INFO source=routes.go:2022 msg="Listening on 127.0.0.1:11434 (version 0.34.0)"
Sep 12 00:04:00 node ollama[690255]: time=2026-09-12T00:04:00.936Z level=INFO source=runner.go:60 msg="discovering available GPUs..."
Sep 12 00:04:01 node ollama[690255]: time=2026-09-12T00:04:01.056Z level=INFO source=types.go:50 msg="inference compute" id=cpu library=cpu compute="" name=cpu description=cpu libdirs=ollama driver="" pci_id="" type="" total="23.4 GiB" available="21.8 GiB"
Sep 12 00:04:01 node ollama[690255]: time=2026-09-12T00:04:01.056Z level=INFO source=routes.go:2072 msg="vram-based default context" total_vram="0 B" default_num_ctx=4096
Sep 12 00:04:01 node ollama[690255]: time=2026-09-12T00:04:01.954Z level=INFO source=model_list_cache.go:112 msg="model list cache hydration complete" models=12 failures=0 elapsed=1.018756042s
\n## Model Pull Log
Pulling qwen3.5:0.8b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠹ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling afb707b6b8fa: 100% ▕██████████████████▏ 1.0 GB                         [K
pulling 9be69ef46306: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling b14c6eab49f9: 100% ▕██████████████████▏  476 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.351s
user	0m0.014s
sys	0m0.009s
Pulling qwen3:8b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling a3de86cd1c13: 100% ▕██████████████████▏ 5.2 GB                         [K
pulling ae370d884f10: 100% ▕██████████████████▏ 1.7 KB                         [K
pulling d18a5cc71b84: 100% ▕██████████████████▏  11 KB                         [K
pulling cff3f395ef37: 100% ▕██████████████████▏  120 B                         [K
pulling 05a61d37b084: 100% ▕██████████████████▏  487 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.251s
user	0m0.015s
sys	0m0.006s
Pulling qwen3.5:9b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling dec52a44569a: 100% ▕██████████████████▏ 6.6 GB                         [K
pulling 7339fa418c9a: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling be595b49fe22: 100% ▕██████████████████▏  475 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.265s
user	0m0.008s
sys	0m0.013s
Pulling qwen2.5-coder:7b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling 60e05f210007: 100% ▕██████████████████▏ 4.7 GB                         [K
pulling 66b9ea09bd5b: 100% ▕██████████████████▏   68 B                         [K
pulling 1e65450c3067: 100% ▕██████████████████▏ 1.6 KB                         [K
pulling 832dd9e00a68: 100% ▕██████████████████▏  11 KB                         [K
pulling d9bb33f27869: 100% ▕██████████████████▏  487 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.242s
user	0m0.012s
sys	0m0.009s
Pulling qwen3:14b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling a8cc1361f314: 100% ▕██████████████████▏ 9.3 GB                         [K
pulling ae370d884f10: 100% ▕██████████████████▏ 1.7 KB                         [K
pulling d18a5cc71b84: 100% ▕██████████████████▏  11 KB                         [K
pulling cff3f395ef37: 100% ▕██████████████████▏  120 B                         [K
pulling 78b3b822087d: 100% ▕██████████████████▏  488 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.275s
user	0m0.011s
sys	0m0.010s
Pulling qwen3.5:0.8b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling afb707b6b8fa: 100% ▕██████████████████▏ 1.0 GB                         [K
pulling 9be69ef46306: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling b14c6eab49f9: 100% ▕██████████████████▏  476 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.286s
user	0m0.015s
sys	0m0.010s
Pulling qwen3:8b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling a3de86cd1c13: 100% ▕██████████████████▏ 5.2 GB                         [K
pulling ae370d884f10: 100% ▕██████████████████▏ 1.7 KB                         [K
pulling d18a5cc71b84: 100% ▕██████████████████▏  11 KB                         [K
pulling cff3f395ef37: 100% ▕██████████████████▏  120 B                         [K
pulling 05a61d37b084: 100% ▕██████████████████▏  487 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.294s
user	0m0.012s
sys	0m0.010s
Pulling qwen3.5:9b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling dec52a44569a: 100% ▕██████████████████▏ 6.6 GB                         [K
pulling 7339fa418c9a: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling be595b49fe22: 100% ▕██████████████████▏  475 B                         [K
verifying sha256 digest [K
writing manifest ⠋ [K[?25h[?2026l[?2026h[?25l[A[A[A[A[A[A[1Gpulling manifest [K
pulling dec52a44569a: 100% ▕██████████████████▏ 6.6 GB                         [K
pulling 7339fa418c9a: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling be595b49fe22: 100% ▕██████████████████▏  475 B                         [K
verifying sha256 digest [K
writing manifest ⠙ [K[?25h[?2026l[?2026h[?25l[A[A[A[A[A[A[1Gpulling manifest [K
pulling dec52a44569a: 100% ▕██████████████████▏ 6.6 GB                         [K
pulling 7339fa418c9a: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling be595b49fe22: 100% ▕██████████████████▏  475 B                         [K
verifying sha256 digest [K
writing manifest ⠹ [K[?25h[?2026l[?2026h[?25l[A[A[A[A[A[A[1Gpulling manifest [K
pulling dec52a44569a: 100% ▕██████████████████▏ 6.6 GB                         [K
pulling 7339fa418c9a: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling be595b49fe22: 100% ▕██████████████████▏  475 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.547s
user	0m0.012s
sys	0m0.013s
Pulling qwen2.5-coder:7b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling 60e05f210007: 100% ▕██████████████████▏ 4.7 GB                         [K
pulling 66b9ea09bd5b: 100% ▕██████████████████▏   68 B                         [K
pulling 1e65450c3067: 100% ▕██████████████████▏ 1.6 KB                         [K
pulling 832dd9e00a68: 100% ▕██████████████████▏  11 KB                         [K
pulling d9bb33f27869: 100% ▕██████████████████▏  487 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.308s
user	0m0.010s
sys	0m0.012s
Pulling qwen3:14b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling a8cc1361f314: 100% ▕██████████████████▏ 9.3 GB                         [K
pulling ae370d884f10: 100% ▕██████████████████▏ 1.7 KB                         [K
pulling d18a5cc71b84: 100% ▕██████████████████▏  11 KB                         [K
pulling cff3f395ef37: 100% ▕██████████████████▏  120 B                         [K
pulling 78b3b822087d: 100% ▕██████████████████▏  488 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.278s
user	0m0.012s
sys	0m0.013s
Pulling qwen3.5:0.8b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠹ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling afb707b6b8fa: 100% ▕██████████████████▏ 1.0 GB                         [K
pulling 9be69ef46306: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling b14c6eab49f9: 100% ▕██████████████████▏  476 B                         [K
verifying sha256 digest [K
writing manifest [K
success ⠋ [K[?25h[?2026l[?2026h[?25l[A[A[A[A[A[A[A[1Gpulling manifest [K
pulling afb707b6b8fa: 100% ▕██████████████████▏ 1.0 GB                         [K
pulling 9be69ef46306: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling b14c6eab49f9: 100% ▕██████████████████▏  476 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.420s
user	0m0.011s
sys	0m0.011s
Pulling qwen3:8b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling a3de86cd1c13: 100% ▕██████████████████▏ 5.2 GB                         [K
pulling ae370d884f10: 100% ▕██████████████████▏ 1.7 KB                         [K
pulling d18a5cc71b84: 100% ▕██████████████████▏  11 KB                         [K
pulling cff3f395ef37: 100% ▕██████████████████▏  120 B                         [K
pulling 05a61d37b084: 100% ▕██████████████████▏  487 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.307s
user	0m0.012s
sys	0m0.013s
Pulling qwen3.5:9b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling dec52a44569a: 100% ▕██████████████████▏ 6.6 GB                         [K
pulling 7339fa418c9a: 100% ▕██████████████████▏  11 KB                         [K
pulling 9371364b27a5: 100% ▕██████████████████▏   65 B                         [K
pulling be595b49fe22: 100% ▕██████████████████▏  475 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.243s
user	0m0.012s
sys	0m0.011s
Pulling qwen2.5-coder:7b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling 60e05f210007: 100% ▕██████████████████▏ 4.7 GB                         [K
pulling 66b9ea09bd5b: 100% ▕██████████████████▏   68 B                         [K
pulling 1e65450c3067: 100% ▕██████████████████▏ 1.6 KB                         [K
pulling 832dd9e00a68: 100% ▕██████████████████▏  11 KB                         [K
pulling d9bb33f27869: 100% ▕██████████████████▏  487 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.243s
user	0m0.012s
sys	0m0.010s
Pulling qwen3:14b
[?2026h[?25l[1Gpulling manifest ⠋ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest ⠙ [K[?25h[?2026l[?2026h[?25l[1Gpulling manifest [K
pulling a8cc1361f314: 100% ▕██████████████████▏ 9.3 GB                         [K
pulling ae370d884f10: 100% ▕██████████████████▏ 1.7 KB                         [K
pulling d18a5cc71b84: 100% ▕██████████████████▏  11 KB                         [K
pulling cff3f395ef37: 100% ▕██████████████████▏  120 B                         [K
pulling 78b3b822087d: 100% ▕██████████████████▏  488 B                         [K
verifying sha256 digest [K
writing manifest [K
success [K[?25h[?2026l

real	0m0.276s
user	0m0.008s
sys	0m0.013s
\n## Benchmark Raw Output
Running benchmark for qwen3:14b
== qwen3:14b  (ctx 8192, think off)
  short  in    33 tok @   10.7 tok/s   out   75 tok @   3.6 tok/s   ttft    3.1s   wall   23.9s
  code   in    51 tok @   10.6 tok/s   out  168 tok @   3.5 tok/s   ttft    4.8s   wall   52.8s
| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Verdict |
|---|---|---|---|---|---|---|---|

  FAILED: Remote end closed connection without response
Running benchmark for qwen3:14b
== qwen3:14b  (ctx 8192, think off)
  short  in    33 tok @    9.3 tok/s   out   77 tok @   3.6 tok/s   ttft    3.7s   wall   25.0s
  code   in    51 tok @   11.0 tok/s   out  174 tok @   3.5 tok/s   ttft    4.6s   wall   53.7s
| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Verdict |
|---|---|---|---|---|---|---|---|
| `qwen3:14b` | 9.3 GB | 10.9 GB | 8.7 | 3.6 | 464.0 | 20.8 | |
  long   in  4022 tok @    8.7 tok/s   out  125 tok @   2.0 tok/s   ttft  464.0s   wall  525.1s
