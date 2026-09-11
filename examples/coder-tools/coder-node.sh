#!/usr/bin/env bash
# coder-node.sh -- put the free Ampere node into the profile a CLI coder tool needs,
# check that it took, and pre-warm a tool so the first real turn is not the slow one.
#
# Companion to dossiers/node-coder-tools.md and dossiers/node-harness.md 2.1.
# Measured on the 24 GB free shape (Ubuntu 24.04 aarch64, CPU only), 2026-09-11.
#
#   ./coder-node.sh apply    # write the drop-in, add swap, restart ollama
#   ./coder-node.sh verify   # check every setting actually reached the server
#   ./coder-node.sh warm     # load the model and pay the cold start deliberately
#
# apply needs sudo. verify and warm do not.

set -euo pipefail

MODEL="${MODEL:-gemma4:e4b}"
CTX="${CTX:-65536}"
SWAP_GB="${SWAP_GB:-16}"
DROPIN=/etc/systemd/system/ollama.service.d/override.conf
SYSCTL=/etc/sysctl.d/99-ollama-memory.conf

die() { echo "ERROR: $*" >&2; exit 1; }
ok()  { printf '  \033[32mok\033[0m   %s\n' "$*"; }
bad() { printf '  \033[31mFAIL\033[0m %s\n' "$*"; }

apply() {
  [ "$(id -u)" -eq 0 ] || die "run apply with sudo"

  # 1. Swap first. This does not make the model fit; it turns an OOM kill into a
  #    slowdown. Raising keep-alive before this exists makes things strictly worse.
  if ! swapon --show | grep -q /swapfile; then
    echo "creating ${SWAP_GB}G swapfile..."
    fallocate -l "${SWAP_GB}G" /swapfile || {
      rm -f /swapfile
      dd if=/dev/zero of=/swapfile bs=1M count=$((SWAP_GB * 1024)) status=none
    }
    chmod 600 /swapfile
    mkswap /swapfile >/dev/null
    swapon /swapfile
    grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  fi
  printf 'vm.swappiness=10\n' > "$SYSCTL"
  sysctl --load="$SYSCTL" >/dev/null

  # 2. Then the service profile. NOTE: this REPLACES the chat profile from the Week 11
  #    runbook step 6 -- OLLAMA_CONTEXT_LENGTH is service-wide, so the two cannot
  #    coexist. A 26B model at this context will take the node down.
  mkdir -p "$(dirname "$DROPIN")"
  [ -f "$DROPIN" ] && cp -a "$DROPIN" "$DROPIN.bak-$(date +%F)"
  cat > "$DROPIN" <<EOF
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_KEEP_ALIVE=-1"
Environment="OLLAMA_CONTEXT_LENGTH=${CTX}"
Environment="OLLAMA_FLASH_ATTENTION=1"
Environment="OLLAMA_KV_CACHE_TYPE=q8_0"
EOF
  systemctl daemon-reload
  systemctl restart ollama
  echo "applied. run './coder-node.sh verify' once the service settles."
}

verify() {
  local pid rc=0 env
  pid=$(systemctl show ollama -p MainPID --value)
  [ "$pid" != "0" ] || die "ollama is not running"
  env=$(sudo cat "/proc/$pid/environ" | tr '\0' '\n')

  echo "service environment:"
  for kv in "OLLAMA_CONTEXT_LENGTH=$CTX" "OLLAMA_KEEP_ALIVE=-1" \
            "OLLAMA_KV_CACHE_TYPE=q8_0" "OLLAMA_FLASH_ATTENTION=1" \
            "OLLAMA_MAX_LOADED_MODELS=1" "OLLAMA_NUM_PARALLEL=1"; do
    if grep -qx "$kv" <<<"$env"; then ok "$kv"; else bad "$kv (missing)"; rc=1; fi
  done

  echo "memory:"
  if swapon --show | grep -q /swapfile; then ok "swap present"; else bad "no swap"; rc=1; fi
  # Quantized KV silently needs flash attention; if FA is off the cache type is ignored.
  grep -qx "OLLAMA_FLASH_ATTENTION=1" <<<"$env" \
    || bad "q8_0 KV cache does nothing without flash attention"

  echo "note: OLLAMA_KEEP_ALIVE=-1 does NOT survive a service restart."
  echo "      unattended-upgrades restarts ollama; re-warm after it runs."
  return $rc
}

warm() {
  # Pay the cold start on purpose, so the first real turn is not the slow one.
  # Loading the model is cheap; it is the tool's system prompt that costs minutes,
  # so warm through the tool itself when you can.
  echo "loading ${MODEL} at ${CTX}..."
  local t0 t1
  t0=$(date +%s)
  curl -fsS -m 1800 http://127.0.0.1:11434/api/generate \
    -d "{\"model\":\"${MODEL}\"}" >/dev/null || die "load failed"
  t1=$(date +%s)
  echo "model resident after $((t1 - t0))s"
  ollama ps
  cat <<'EOS'

The model is loaded, but each tool's own prompt is still cold. To warm a tool, run one
throwaway turn and let it finish -- repeated HTTP 500s on that first run are the tool
timing out and resuming, not an error. Expect roughly:

  ollama launch opencode -- run "hi"        ~6 min   (6.7k tokens of overhead)
  ollama launch hermes   -z "hi"            ~15 min  (12.6k)
  ollama launch claude   -- -p "hi"         ~30 min  (19.8k)

After that, turns land in 2-4 seconds. See dossiers/node-coder-tools.md.
EOS
}

case "${1:-}" in
  apply)  apply  ;;
  verify) verify ;;
  warm)   warm   ;;
  *) echo "usage: $0 {apply|verify|warm}" >&2; exit 2 ;;
esac
