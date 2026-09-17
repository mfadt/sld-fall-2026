#!/usr/bin/env bash
# student-bench.sh — benchmark rungs 1–3 on YOUR node and write a file you can pull-request.
#
# The measurement itself is `bench.py`, unmodified. This script only decides WHICH models,
# WHICH settings, and WHAT gets written down — so that every student's numbers, and the
# instructor's, are directly comparable. If you change bench.py, your numbers stop being
# poolable with everyone else's and the exercise loses its point.
#
#   ./student-bench.sh <your-github-username>
#
# Takes roughly 25–40 minutes on a 4 OCPU node, most of it waiting. Safe to re-run.
# Override for a smaller box:  MODELS="qwen3.5:0.8b qwen3.5:4b" ./student-bench.sh <user>

set -uo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$KIT_DIR" rev-parse --show-toplevel 2>/dev/null)"
[ -n "$REPO_ROOT" ] || REPO_ROOT="$(cd "$KIT_DIR/../.." && pwd)"

# Rungs 1–3 of dossiers/self-hosted-ai-kit.md §4, one family so the ladder is clean.
# ~11 GB on disk. Rungs 4–5 are deliberately absent: they need a bigger box than yours.
MODELS_DEFAULT="qwen3.5:0.8b qwen3.5:4b qwen3.5:9b"
read -r -a MODEL_LIST <<< "${MODELS:-$MODELS_DEFAULT}"

CTX="${CTX:-8192}"          # must match everyone else's, do not change
HOST_URL="${HOST_URL:-http://127.0.0.1:11434}"
NEEDED_GB=12

say()  { printf '\n\033[1m%s\033[0m\n' "$*"; }
note() { printf '  %s\n' "$*"; }
die()  { printf '\n\033[31mStopped:\033[0m %s\n\n' "$*" >&2; exit 1; }

USER_NAME="${1:-}"
if [ -z "$USER_NAME" ]; then
  printf 'Your GitHub username (the one on your projects/ card): '
  read -r USER_NAME
fi
[ -n "$USER_NAME" ] || die "I need your GitHub username to name the results file."
case "$USER_NAME" in
  *[!A-Za-z0-9-]*) die "'$USER_NAME' does not look like a GitHub username (letters, digits, hyphens)." ;;
esac

OUT_FILE="${REPO_ROOT}/results/community/${USER_NAME}.md"

# Checked here, not at write time: finding this out after a 30-minute benchmark
# and losing the numbers would be the worst possible moment.
if [ ! -f "${REPO_ROOT}/CONTRIBUTING.md" ] || [ ! -d "${REPO_ROOT}/examples/week11-self-hosted-ai" ]; then
  printf '\n\033[31mStopped:\033[0m %s\n\n' "I cannot find your sld-fall-2026 clone from here.
    I looked in: ${REPO_ROOT}
    Run this script from inside your clone, like so:
      cd ~/sld-fall-2026/examples/week11-self-hosted-ai
      ./student-bench.sh ${USER_NAME}" >&2
  exit 1
fi

# ---------------------------------------------------------------- preflight
say "Step 1 of 4 — checking your node is ready"
note "Nothing is measured yet; this only looks."

command -v python3 >/dev/null || die "python3 is not installed. Try: sudo apt install -y python3"
command -v ollama  >/dev/null || die "ollama is not installed. See docs/self-hosted-ai-kit.md Part 1."

if ! python3 -c "import urllib.request,sys; urllib.request.urlopen('${HOST_URL}/api/version',timeout=5)" 2>/dev/null; then
  die "Ollama is not answering on ${HOST_URL}.
    Check it with:  systemctl status ollama
    Start it with:  sudo systemctl start ollama"
fi

CORES="$(nproc)"
MEM_GB="$(awk '/MemTotal/{printf "%.0f", $2/1048576}' /proc/meminfo)"
DISK_FREE_GB="$(df -BG --output=avail / | tail -1 | tr -dc '0-9')"
note "cores: ${CORES}    memory: ${MEM_GB} GB    free disk: ${DISK_FREE_GB} GB"

if [ "${DISK_FREE_GB:-0}" -lt "$NEEDED_GB" ]; then
  die "The three models need about ${NEEDED_GB} GB and you have ${DISK_FREE_GB} GB free.
    Free some space, or run just the two smaller ones:
      MODELS=\"qwen3.5:0.8b qwen3.5:4b\" ./student-bench.sh ${USER_NAME}"
fi
[ "${MEM_GB:-0}" -ge 11 ] || note "NOTE: under 12 GB of RAM — the 9b may not load. That is itself a result; report it."

# ---------------------------------------------------------------- models
say "Step 2 of 4 — making sure the models are downloaded"
note "Already-downloaded models are skipped. A first download is slow; leave it running."
for m in "${MODEL_LIST[@]}"; do
  if ollama list 2>/dev/null | awk '{print $1}' | grep -qx "$m"; then
    note "have $m"
  else
    note "pulling $m ..."
    ollama pull "$m" >/dev/null 2>&1 || note "WARNING: could not pull $m — it will be marked FAILED below."
  fi
done

# ---------------------------------------------------------------- benchmark
say "Step 3 of 4 — running the benchmark"
note "Three prompts per model: short, code, and a ~4,000-token summary."
note "The long prompt is slow on purpose — that is the number the course cares about."

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
ROWS="${TMP_DIR}/rows.md"
: > "$ROWS"

for m in "${MODEL_LIST[@]}"; do
  safe="${m//[:\/]/_}"
  printf '\n  --- %s ---\n' "$m"

  sync
  cache_state=warm
  if sudo -n sh -c 'echo 3 > /proc/sys/vm/drop_caches' 2>/dev/null; then cache_state=cold; fi

  ( while :; do free -m | awk '/^Mem:/{print $3}'; sleep 10; done ) > "${TMP_DIR}/${safe}.mem" 2>/dev/null &
  sampler=$!

  ( cd "$KIT_DIR" && python3 ./bench.py --host "$HOST_URL" --ctx "$CTX" "$m" ) \
    > "${TMP_DIR}/${safe}.row" 2> "${TMP_DIR}/${safe}.log"
  rc=$?

  kill "$sampler" 2>/dev/null; wait "$sampler" 2>/dev/null
  peak="$(awk '{if($1>p)p=$1}END{printf "%.1f", p/1024}' "${TMP_DIR}/${safe}.mem" 2>/dev/null)"

  cat "${TMP_DIR}/${safe}.log"
  row="$(grep -m1 '^| `' "${TMP_DIR}/${safe}.row" 2>/dev/null)"
  if [ -n "$row" ]; then
    printf '%s\n' "${row%|}peak ${peak} GiB, cache ${cache_state} |" >> "$ROWS"
  else
    printf '| `%s` | — | — | — | — | — | — | **FAILED** (exit %s) |\n' "$m" "$rc" >> "$ROWS"
    note "$m did not finish — reporting it as FAILED is correct and useful."
  fi
  ollama stop "$m" >/dev/null 2>&1
done

# ---------------------------------------------------------------- write-up
say "Step 4 of 4 — writing your results file"

# Cloud shape, if this is an Oracle node. Only the three shape fields are read —
# never the hostname or the addresses, which are yours and do not belong in a public repo.
SHAPE_LINE="not a cloud instance (or metadata unavailable)"
if meta="$(curl -s --max-time 3 -H 'Authorization: Bearer Oracle' \
           http://169.254.169.254/opc/v2/instance/ 2>/dev/null)" && [ -n "$meta" ]; then
  parsed="$(printf '%s' "$meta" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
    c = d.get("shapeConfig", {})
    print("{} - {} OCPU, {} GB".format(
        d.get("shape", "?"), c.get("ocpus", "?"), c.get("memoryInGBs", "?")))
except Exception:
    pass
' 2>/dev/null)"
  [ -n "$parsed" ] && SHAPE_LINE="$parsed"
fi

mkdir -p "$(dirname "$OUT_FILE")" || die "Could not create $(dirname "$OUT_FILE")"
cat > "$OUT_FILE" <<TEMPLATE
# Benchmark — @${USER_NAME}

Rungs 1–3 measured with the unmodified \`examples/week11-self-hosted-ai/bench.py\`
via \`student-bench.sh\`. Thinking off, \`--ctx ${CTX}\`, one model resident at a time.

## The machine

| | |
|---|---|
| Cores | ${CORES} |
| Memory | ${MEM_GB} GB |
| Free disk at run time | ${DISK_FREE_GB} GB |
| Architecture | $(uname -m) |
| OS | $(. /etc/os-release 2>/dev/null && echo "${PRETTY_NAME:-unknown}") |
| Kernel | $(uname -r) |
| Ollama | $(ollama --version 2>&1 | tr -d '\r' | head -1) |
| Cloud shape | ${SHAPE_LINE} |
| Measured (UTC) | $(date -u +'%Y-%m-%d %H:%M') |

## Results

| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Notes |
|---|---|---|---|---|---|---|---|
$(cat "$ROWS")

## What I noticed

<!-- Two or three sentences in your own words. Some questions worth answering:
     Which rung would you actually use day to day, and why?
     How long did the long prompt feel — did you wait, or go and do something else?
     Did anything fail, run out of memory, or behave differently from the guide?
     A result that contradicts dossiers/self-hosted-ai-kit.md §6 is the most valuable
     kind. Say so plainly; do not round it towards the published table. -->

TODO — replace this line before opening your pull request.
TEMPLATE

[ -s "$OUT_FILE" ] || die "The benchmark ran but the results file could not be written to:
    ${OUT_FILE}
    Your raw numbers are still above — copy them into results/community/_template.md by hand."

say "Done."
note "Your results:  results/community/${USER_NAME}.md"
printf '\n'
note "Next: open that file and replace the TODO at the bottom with what you noticed."
note "Then follow the seven steps in CONTRIBUTING.md to open a pull request."
note "Your branch name: add-${USER_NAME}-benchmark"
printf '\n'
