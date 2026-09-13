#!/usr/bin/env bash
# edge0-bench.sh — measure Edge0 streaming-MoE inference on an 8 GB M1 Air, macOS side.
#
# Companion to dossiers/edge0-m1-macos-protocol.md. Read that first; it explains why
# each number here is worth taking and what the expected failure modes are.
#
# House convention: CHECK[...] marks a line that was written without the hardware in
# front of it and must be confirmed against the Edge0 repo on first run. Nothing marked
# CHECK goes into a student guide as fact.
#
#   ./edge0-bench.sh                 # both tiers, 10-minute soak
#   TIERS=edge0-8b SOAK_MIN=0 ./edge0-bench.sh
#
set -euo pipefail

TIERS=${TIERS:-"edge0-8b edge0-35b"}
MAX_NEW=${MAX_NEW:-300}          # matches num_predict=300 in the node's bench.py
SOAK_MIN=${SOAK_MIN:-10}
PORT=${PORT:-8081}
EDGE0_DIR=${EDGE0_DIR:-$HOME/Edge0}
COURSE_REPO=${COURSE_REPO:-$HOME/sld-fall-2026}
MODELS_DIR=${MODELS_DIR:-$EDGE0_DIR/models}
STAMP=$(date +%Y%m%d-%H%M)
OUT_DIR=${OUT_DIR:-$PWD/results}
OUT="$OUT_DIR/edge0-m1-$STAMP.md"
LOG="$OUT_DIR/edge0-m1-$STAMP.log"

mkdir -p "$OUT_DIR"
exec 3>&1
say() { printf '\n\033[1m== %s\033[0m\n' "$*" >&3; }
note() { printf '%s\n' "$*" >&3; }

# ---------------------------------------------------------------- 0. guards

require_macos() {
  [ "$(uname -s)" = "Darwin" ] || { echo "This script is the macOS half. On Linux use the node protocol." >&2; exit 1; }
  [ "$(uname -m)" = "arm64" ] || { echo "Apple Silicon required (MLX has no other Mac target)." >&2; exit 1; }
  command -v python3.12 >/dev/null || { echo "python3.12 not found: brew install python@3.12" >&2; exit 1; }
  # sudo purge is how we drop the page cache between cold runs. Ask once, up front,
  # rather than blocking in the middle of a timed section.
  sudo -v || { echo "sudo is needed for 'purge' (cold-cache runs) and pmset sampling." >&2; exit 1; }
}

# ---------------------------------------------------------------- 1. environment

record_env() {
  say "Environment"
  {
    echo "## Environment"
    echo '```'
    sw_vers
    echo "hw.model         $(sysctl -n hw.model)"
    echo "hw.memsize       $(( $(sysctl -n hw.memsize) / 1024 / 1024 / 1024 )) GB"
    echo "page size        $(sysctl -n hw.pagesize) bytes"
    echo "perf cores       $(sysctl -n hw.perflevel0.logicalcpu 2>/dev/null || echo '?')"
    echo "eff cores        $(sysctl -n hw.perflevel1.logicalcpu 2>/dev/null || echo '?')"
    echo "GPU              $(system_profiler SPDisplaysDataType 2>/dev/null | awk -F': ' '/Total Number of Cores/{print $2; exit}') cores"
    df -h /
    echo '```'
  } | tee -a "$OUT"
}

# ---------------------------------------------------------------- 2. install

ensure_edge0() {
  say "Edge0 install"
  if [ ! -d "$EDGE0_DIR" ]; then
    git clone https://github.com/Edge0-AI/Edge0.git "$EDGE0_DIR"
  fi
  cd "$EDGE0_DIR"
  [ -d .venv ] || python3.12 -m venv .venv
  .venv/bin/pip install -q -e '.[dev,fetch]'
  .venv/bin/python -c 'import mlx.core as mx; print("mlx", mx.__version__ if hasattr(mx,"__version__") else "ok")' | tee -a "$LOG"
}

fetch_tier() {
  local tier=$1
  [ -d "$MODELS_DIR/$tier" ] && { note "$tier already present"; return; }
  say "Fetching $tier (23 GB for 35b — check df first)"
  "$EDGE0_DIR/.venv/bin/python" "$EDGE0_DIR/scripts/fetch_models.py" \
    --tier "$tier" --target-dir "$MODELS_DIR" 2>&1 | tee -a "$LOG"
}

# ---------------------------------------------------------------- 3. disk baseline
# On a streaming design, sequential read throughput is the denominator for everything
# else. Measure it against the real checkpoint with a cold cache, not a synthetic file.

disk_baseline() {
  local tier=$1
  local big
  big=$(find "$MODELS_DIR/$tier" -name '*.safetensors' -size +100M | head -1) || true
  [ -n "$big" ] || { note "no safetensors found for $tier, skipping disk baseline"; return; }
  local bytes; bytes=$(stat -f%z "$big")
  sudo purge
  local t0 t1
  t0=$(python3 -c 'import time;print(time.time())')
  dd if="$big" of=/dev/null bs=1m 2>/dev/null
  t1=$(python3 -c 'import time;print(time.time())')
  python3 - "$bytes" "$t0" "$t1" "$tier" <<'PY' | tee -a "$OUT"
import sys
b, t0, t1, tier = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
print(f"\n- Cold sequential read, {tier}: {b/1e9:.1f} GB in {t1-t0:.1f} s = **{b/(t1-t0)/1e9:.2f} GB/s**")
PY
}

# ---------------------------------------------------------------- 4. server

serve_start() {
  local tier=$1
  # CHECK[ the port flag ]: README documents `edge0 serve edge0-35b` but not the port
  # argument. If --port is rejected, read `edge0 serve --help` and fix this one line.
  "$EDGE0_DIR/.venv/bin/edge0" serve "$tier" --port "$PORT" >>"$LOG" 2>&1 &
  SERVE_PID=$!
  for _ in $(seq 1 120); do
    curl -fsS "http://127.0.0.1:$PORT/v1/models" >/dev/null 2>&1 && return 0
    kill -0 "$SERVE_PID" 2>/dev/null || { echo "edge0 serve died — see $LOG" >&2; exit 1; }
    sleep 1
  done
  echo "server did not come up in 120 s — see $LOG" >&2; exit 1
}

serve_stop() {
  [ -n "${SERVE_PID:-}" ] && kill "$SERVE_PID" 2>/dev/null || true
  wait "$SERVE_PID" 2>/dev/null || true
  SERVE_PID=
}

# ---------------------------------------------------------------- 5. the client
# Streaming client: TTFT is the wall time to the first token, generation rate is
# measured over the remaining tokens only. Same three prompts as the node, imported
# from the course repo so the two machines are answering literally the same strings.

write_client() {
  cat > "$OUT_DIR/edge0_client.py" <<'PY'
import json, os, sys, time, urllib.request

sys.path.insert(0, os.path.join(os.environ["COURSE_REPO"], "examples", "week11-self-hosted-ai"))
from bench import PROMPTS  # short, code, long — identical to the Ampere node run

HOST = f"http://127.0.0.1:{os.environ.get('PORT','8081')}"
MODEL = sys.argv[1]
MAX_NEW = int(os.environ.get("MAX_NEW", "300"))
ONLY = sys.argv[2] if len(sys.argv) > 2 else None

def run(name, prompt):
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": MAX_NEW,
        "stream": True,
    }).encode()
    req = urllib.request.Request(HOST + "/v1/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.time(); ttft = None; n = 0
    with urllib.request.urlopen(req, timeout=3600) as r:
        for raw in r:
            line = raw.decode(errors="replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                delta = json.loads(payload)["choices"][0]["delta"].get("content") or ""
            except (KeyError, IndexError, json.JSONDecodeError):
                continue
            if not delta:
                continue
            if ttft is None:
                ttft = time.time() - t0
            n += 1
    wall = time.time() - t0
    gen = (n - 1) / (wall - ttft) if (ttft is not None and wall > ttft and n > 1) else 0.0
    return {"prompt": name, "out_tokens": n, "ttft_s": ttft, "wall_s": wall, "gen_tok_s": gen}

out = [run(n, p) for n, p in PROMPTS if ONLY in (None, n)]
print(json.dumps(out))
PY
}

# ---------------------------------------------------------------- 6. one tier

pageins() { vm_stat | awk '/Pageins/ {gsub("\\.","",$NF); print $NF}'; }

bench_tier() {
  local tier=$1
  say "Benchmarking $tier"
  local disk; disk=$(du -sh "$MODELS_DIR/$tier" 2>/dev/null | cut -f1)

  # Cold: page cache dropped, so every expert read is a real read from the SSD. This
  # is the number the Edge0 paper's own benchmark machine cannot produce — an M4 Pro
  # has enough RAM to keep most of the working set cached.
  sudo purge
  local pi0; pi0=$(pageins)
  serve_start "$tier"

  # Peak RSS sampler. MLX's unified-memory allocations show up in RSS; the claim under
  # test is ~1.0 GB (8b) / ~2.9 GB (35b) peak regardless of the 4.2/23 GB checkpoint.
  ( peak=0
    while kill -0 "$SERVE_PID" 2>/dev/null; do
      rss=$(ps -o rss= -p "$SERVE_PID" 2>/dev/null | tr -d ' ')
      [ -n "$rss" ] && [ "$rss" -gt "$peak" ] && { peak=$rss; echo "$peak" > "$OUT_DIR/.peak.$tier"; }
      sleep 1
    done ) &
  local sampler=$!

  COURSE_REPO="$COURSE_REPO" PORT="$PORT" MAX_NEW="$MAX_NEW" \
    "$EDGE0_DIR/.venv/bin/python" "$OUT_DIR/edge0_client.py" "$tier" \
    > "$OUT_DIR/.cold.$tier.json"

  local pi1; pi1=$(pageins)
  soak "$tier"
  serve_stop
  kill "$sampler" 2>/dev/null || true

  local peak_kb; peak_kb=$(cat "$OUT_DIR/.peak.$tier" 2>/dev/null || echo 0)
  local pagesize; pagesize=$(sysctl -n hw.pagesize)

  python3 - "$tier" "$disk" "$peak_kb" "$pi0" "$pi1" "$pagesize" \
      "$OUT_DIR/.cold.$tier.json" "$OUT_DIR/.soak.$tier.json" <<'PY' | tee -a "$OUT"
import json, sys
tier, disk, peak_kb, pi0, pi1, pagesize, cold_f, soak_f = sys.argv[1:9]
cold = json.load(open(cold_f))
by = {r["prompt"]: r for r in cold}
read_gb = (int(pi1) - int(pi0)) * int(pagesize) / 1e9
try:
    soak = json.load(open(soak_f))
except OSError:
    soak = None

def g(name, key, fmt="{:.1f}"):
    r = by.get(name) or {}
    v = r.get(key)
    return fmt.format(v) if isinstance(v, (int, float)) else "?"

print(f"\n### {tier}\n")
print("| Model tag | Disk | Peak RSS | Generation (tok/s) | TTFT, long prompt (s) | Disk read, cold run | Verdict |")
print("|---|---|---|---|---|---|---|")
print(f"| `{tier}` | {disk} | {int(peak_kb)/1024/1024:.1f} GB | {g('code','gen_tok_s')} "
      f"| {g('long','ttft_s')} | {read_gb:.1f} GB | |")
print("\n<details><summary>per-prompt, cold</summary>\n")
print("```")
for r in cold:
    print(f"  {r['prompt']:<6} out {r['out_tokens']:>4} tok  "
          f"ttft {r['ttft_s'] if r['ttft_s'] is None else round(r['ttft_s'],1)!s:>7}s  "
          f"gen {r['gen_tok_s']:.1f} tok/s  wall {r['wall_s']:.1f}s")
print("```\n</details>")
if soak:
    print(f"\n- Thermal soak: first minute **{soak['first_tok_s']:.1f} tok/s**, "
          f"last minute **{soak['last_tok_s']:.1f} tok/s** "
          f"({soak['drop_pct']:.0f}% drop), CPU_Speed_Limit min {soak['speed_limit_min']}%")
PY
}

# ---------------------------------------------------------------- 7. thermal soak
# The Air is fanless. The honest number for "can a student work against this" is the
# steady-state rate after ten minutes, not the first burst.

soak() {
  local tier=$1
  [ "$SOAK_MIN" -gt 0 ] || return 0
  say "Thermal soak, $SOAK_MIN min"
  ( while :; do pmset -g therm 2>/dev/null | awk '/CPU_Speed_Limit/{print $NF}'; sleep 5; done ) \
    > "$OUT_DIR/.therm.$tier" &
  local therm=$!

  local end=$(( $(date +%s) + SOAK_MIN * 60 ))
  : > "$OUT_DIR/.soakruns.$tier"
  while [ "$(date +%s)" -lt "$end" ]; do
    COURSE_REPO="$COURSE_REPO" PORT="$PORT" MAX_NEW="$MAX_NEW" \
      "$EDGE0_DIR/.venv/bin/python" "$OUT_DIR/edge0_client.py" "$tier" code \
      >> "$OUT_DIR/.soakruns.$tier" || true
  done
  kill "$therm" 2>/dev/null || true

  python3 - "$OUT_DIR/.soakruns.$tier" "$OUT_DIR/.therm.$tier" "$OUT_DIR/.soak.$tier.json" <<'PY'
import json, sys
runs = []
for line in open(sys.argv[1]):
    line = line.strip()
    if line:
        runs.extend(json.loads(line))
rates = [r["gen_tok_s"] for r in runs if r.get("gen_tok_s")]
limits = [int(x) for x in open(sys.argv[2]).read().split() if x.isdigit()] or [100]
if rates:
    head = rates[: max(1, len(rates)//5)]
    tail = rates[-max(1, len(rates)//5):]
    first, last = sum(head)/len(head), sum(tail)/len(tail)
    json.dump({"first_tok_s": first, "last_tok_s": last,
               "drop_pct": (first-last)/first*100 if first else 0,
               "speed_limit_min": min(limits), "runs": len(rates)}, open(sys.argv[3], "w"))
PY
}

# ---------------------------------------------------------------- main

require_macos
{ echo "# Edge0 on M1 Air (8 GB), macOS — $STAMP"; } > "$OUT"
record_env
ensure_edge0
write_client
for tier in $TIERS; do
  fetch_tier "$tier"
  disk_baseline "$tier"
  bench_tier "$tier"
done

say "Repo's own benchmark, for cross-reference"
for tier in $TIERS; do
  { echo; echo "### examples/bench.py $tier (upstream metric)"; echo '```'; } >> "$OUT"
  ( cd "$EDGE0_DIR" && .venv/bin/python examples/bench.py "$tier" 2>&1 ) | tee -a "$OUT" >>"$LOG" || true
  echo '```' >> "$OUT"
done

rm -f "$OUT_DIR"/.peak.* "$OUT_DIR"/.cold.* "$OUT_DIR"/.soak.* "$OUT_DIR"/.soakruns.* "$OUT_DIR"/.therm.*
say "Done"
note "Results: $OUT"
note "Log:     $LOG"
