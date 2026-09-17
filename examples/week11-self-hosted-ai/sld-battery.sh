#!/usr/bin/env bash
# sld-battery.sh — unattended model battery, runs ON the node (not over ssh).
#
# Replaces run_sld_benchmark*.sh, which could not work:
#   * run_sld_benchmark.sh / _fixed.sh have an unbalanced quote on line 10 (bash -n fails).
#   * _v2.sh step 5 expands "${MODELS[@]}" and "$m" LOCALLY inside the ssh string, so the
#     remote loop sees one joined word and benches the last tag of the previous loop only.
#     That is why results/benchmark_raw.md (2026-09-11) holds qwen3:14b and nothing else.
#   * All three re-install Ollama and overwrite the service drop-in, which would reset
#     OLLAMA_CONTEXT_LENGTH from the 32768 that docs/node-harness.md deliberately set.
#     This script touches neither the package nor the service.
#
# What it does: for each model, drop the page cache, run bench.py (warm-up + short/code/long),
# sample free(1) throughout, then re-load once warm to get a second Load number. Writes a
# markdown report plus per-model logs. Failures are isolated: one bad model does not stop
# the battery.
#
# Usage (on the node):  ~/bench/sld-battery.sh
# Env: MODELS, CTX (default 8192, matches the docs §6 table), PER_MODEL_TIMEOUT, OUT_DIR

set -uo pipefail

BENCH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT_DIR="${OUT_DIR:-${BENCH_DIR}/results-${STAMP}}"
CTX="${CTX:-8192}"
PER_MODEL_TIMEOUT="${PER_MODEL_TIMEOUT:-5400}"
HOST_URL="${HOST_URL:-http://127.0.0.1:11434}"

# Rungs 1-5 of dossiers/self-hosted-ai-kit.md §4, smallest first, all already on disk.
# gemma4:26b and the 30B MoE close the loose end flagged in docs/edge0-streaming-moe-protocol.md.
DEFAULT_MODELS="qwen3.5:0.8b qwen3.5:4b qwen2.5-coder:7b qwen3:8b qwen3.5:9b gemma4:e4b qwen3:14b gemma4:26b qwen3-coder:30b-a3b-q4_K_M"
read -r -a MODEL_LIST <<< "${MODELS:-$DEFAULT_MODELS}"

mkdir -p "$OUT_DIR"
MAIN_LOG="${OUT_DIR}/battery.log"
ROWS_FILE="${OUT_DIR}/rows.md"
: > "$ROWS_FILE"

log() { echo "$(date +'%F %T') | $*" | tee -a "$MAIN_LOG" >&2; }

trap 'log "BATTERY INTERRUPTED (signal)"; exit 130' INT TERM

drop_caches() {
  sync
  if sudo -n sh -c 'echo 3 > /proc/sys/vm/drop_caches' 2>/dev/null; then
    echo cold
  else
    echo "warn: no passwordless sudo; page cache NOT dropped" >> "$MAIN_LOG"
    echo warm
  fi
}

# ---------- baseline ----------
{
  echo "### Baseline — $(date -Is)"
  echo '```'
  echo "host:    $(hostname)  $(uname -srm)"
  echo "cores:   $(nproc)"
  free -h
  df -h /
  echo "ollama:  $(ollama --version 2>&1 | tr -d '\r')"
  echo "service: $(systemctl is-active ollama)"
  echo "--- drop-in ---"
  cat /etc/systemd/system/ollama.service.d/override.conf 2>/dev/null
  echo "--- lscpu ---"
  lscpu | grep -E 'Model name|^CPU\(s\)|Flags' | cut -c1-160
  echo '```'
} > "${OUT_DIR}/baseline.md"

log "=== battery start: ${#MODEL_LIST[@]} models, ctx ${CTX}, out ${OUT_DIR} ==="
log "models: ${MODEL_LIST[*]}"

# ---------- per-model ----------
for m in "${MODEL_LIST[@]}"; do
  safe="${m//[:\/]/_}"
  mlog="${OUT_DIR}/${safe}.log"
  log "--- $m : start ---"

  state="$(drop_caches)"
  log "$m : page cache $state"

  # sample memory in the background for the duration of this model
  ( while :; do echo "$(date +%s) $(free -m | awk '/^Mem:/{print $3" "$7}')"; sleep 15; done ) \
    > "${OUT_DIR}/${safe}.mem" 2>/dev/null &
  sampler=$!

  t0=$(date +%s)
  timeout --signal=TERM --kill-after=60 "$PER_MODEL_TIMEOUT" \
    python3 "${BENCH_DIR}/bench.py" --host "$HOST_URL" --ctx "$CTX" --timeout 1800 "$m" \
    > "${OUT_DIR}/${safe}.row" 2>> "$mlog"
  rc=$?
  t1=$(date +%s)

  kill "$sampler" 2>/dev/null; wait "$sampler" 2>/dev/null

  peak_used="$(awk '{if($2>p)p=$2}END{printf "%.1f", p/1024}' "${OUT_DIR}/${safe}.mem" 2>/dev/null)"
  log "$m : rc=$rc  elapsed=$((t1-t0))s  peak mem used=${peak_used} GiB"

  # warm reload time: the number the 96 GB of page cache makes possible
  warm_s=""
  if [ "$rc" -eq 0 ]; then
    ollama stop "$m" >/dev/null 2>&1
    sleep 2
    warm_s=$(python3 - "$HOST_URL" "$m" "$CTX" <<'PY' 2>>"$mlog"
import json,sys,urllib.request
host,model,ctx=sys.argv[1],sys.argv[2],int(sys.argv[3])
req=urllib.request.Request(host+"/api/generate",
    data=json.dumps({"model":model,"prompt":"Say hi.","stream":False,
                     "options":{"num_ctx":ctx,"num_predict":8}}).encode(),
    headers={"Content-Type":"application/json"})
print(f'{json.loads(urllib.request.urlopen(req,timeout=1800).read()).get("load_duration",0)/1e9:.1f}')
PY
)
    log "$m : warm reload ${warm_s:-?}s"
  fi

  # bench.py prints the table header then the row; keep the row, annotate it
  row="$(grep -m1 '^| `' "${OUT_DIR}/${safe}.row" 2>/dev/null)"
  if [ -n "$row" ]; then
    printf '%s\n' "${row%|}peak ${peak_used} GiB; warm load ${warm_s:-n/a} s |" >> "$ROWS_FILE"
  else
    printf '| `%s` | — | — | — | — | — | — | **FAILED** (rc=%s, see %s.log) |\n' \
      "$m" "$rc" "$safe" >> "$ROWS_FILE"
    log "$m : NO ROW — see $mlog"
  fi

  ollama stop "$m" >/dev/null 2>&1
  log "--- $m : done ---"
done

# ---------- report ----------
REPORT="${OUT_DIR}/sld-battery-${STAMP}.md"
{
  echo "# Model battery — sld-cloud at 16 OCPU / 96 GB"
  echo
  echo "Run $(date -Is) by \`sld-battery.sh\`, ctx ${CTX}, thinking off, one model resident at a time."
  echo "Page cache dropped before each model, so \`Load\` is cold and comparable with the 2026-09-04"
  echo "numbers in \`dossiers/self-hosted-ai-kit.md\` §6; \`warm load\` is the same load out of page cache."
  echo
  cat "${OUT_DIR}/baseline.md"
  echo
  echo "## Results"
  echo
  echo "| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Notes |"
  echo "|---|---|---|---|---|---|---|---|"
  cat "$ROWS_FILE"
  echo
  echo "## Per-prompt detail"
  echo
  echo '```'
  for f in "${OUT_DIR}"/*.log; do
    [ "$f" = "$MAIN_LOG" ] && continue
    echo "### $(basename "$f" .log)"; cat "$f"; echo
  done
  echo '```'
} > "$REPORT"

log "=== battery complete: $REPORT ==="
echo "$REPORT"
