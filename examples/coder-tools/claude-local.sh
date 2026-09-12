#!/usr/bin/env bash
# claude-local.sh -- run Claude Code against the node's own Ollama instead of Anthropic.
#
# Companion to coder-node.sh and docs/coding-on-your-node.md step 2.4. Claude Code is
# configured by environment variables per run; `ollama launch claude` sets them for one
# run and does not tell Claude Code the real context window. This does both, every time.
#
#   source ./claude-local.sh                 # defines `claude-local` in this shell
#   ./claude-local.sh [model] [claude args]  # one-off; default model gemma4:e4b
#   ./claude-local.sh setup                  # add the picker rows to ~/.claude/settings.json
#
# Put `source ~/sld-fall-2026/examples/coder-tools/claude-local.sh` in ~/.bashrc to have
# it always. Plain `claude` is untouched and still uses your paid login.
#
# The window Claude Code is told MUST equal what Ollama is serving, or its ~19.8k-token
# opening prompt overflows silently (guide, fact 2). It is read from the ollama service;
# set CLAUDE_LOCAL_CTX to override.

CLAUDE_LOCAL_DEFAULT_MODEL="${CLAUDE_LOCAL_DEFAULT_MODEL:-gemma4:e4b}"

_claude_local_ctx() {
  if [ -n "${CLAUDE_LOCAL_CTX:-}" ]; then echo "$CLAUDE_LOCAL_CTX"; return; fi
  local env ctx
  env=$(systemctl show ollama -p Environment --value 2>/dev/null || true)
  ctx=$(printf '%s\n' "$env" | tr ' ' '\n' | sed -n 's/^OLLAMA_CONTEXT_LENGTH=//p' | tail -1)
  echo "${ctx:-65536}"
}

claude-local() {
  local model="${1:-$CLAUDE_LOCAL_DEFAULT_MODEL}"
  [ $# -gt 0 ] && shift
  local ctx
  ctx=$(_claude_local_ctx)
  if [ "$ctx" -lt 24576 ] 2>/dev/null; then
    echo "claude-local: ollama is serving a ${ctx}-token window; Claude Code's opening prompt" >&2
    echo "  is ~19,800 tokens and will overflow it. Apply the coder profile first (guide, Part 1)." >&2
  fi
  ANTHROPIC_BASE_URL=http://127.0.0.1:11434 \
  ANTHROPIC_AUTH_TOKEN=ollama \
  CLAUDE_CODE_MAX_CONTEXT_TOKENS="$ctx" \
  claude --model "$model" "$@"
}

_claude_local_setup() {
  # Merge picker rows into ~/.claude/settings.json so Claude Code stops warning that it
  # does not know the model. behavesAs borrows a known model's client-side defaults; it
  # changes neither the label nor the model ID sent to Ollama. Idempotent; keeps a backup.
  command -v python3 >/dev/null || { echo "setup needs python3" >&2; return 1; }
  python3 - <<'PY'
import json, os, shutil
p = os.path.expanduser("~/.claude/settings.json")
os.makedirs(os.path.dirname(p), exist_ok=True)
s = json.load(open(p)) if os.path.exists(p) else {}
if os.path.exists(p):
    shutil.copy(p, p + ".bak-claude-local")
rows = [
    {"model": "gemma4:e4b", "label": "Gemma 4 E4B (node)", "behavesAs": "claude-sonnet-5"},
    {"model": "qwen3-coder:30b-a3b-q4_K_M", "label": "Qwen3 Coder 30B (node)", "behavesAs": "claude-sonnet-5"},
]
picker = s.setdefault("modelPicker", {})
opts = picker.setdefault("options", [])
have = {o.get("model") for o in opts}
added = [r for r in rows if r["model"] not in have]
opts.extend(added)
with open(p, "w") as f:
    json.dump(s, f, indent=2); f.write("\n")
print(f"{p}: added {len(added)} picker row(s), {len(opts)} total")
PY
}

# Executed rather than sourced: behave as a command.
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  set -euo pipefail
  case "${1:-}" in
    setup)      _claude_local_setup ;;
    -h|--help)  sed -n '2,18p' "$0" ;;
    *)          claude-local "$@" ;;
  esac
fi
