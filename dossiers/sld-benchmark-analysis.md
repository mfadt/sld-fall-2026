# Self‑Hosted AI Kit – Benchmark Analysis

*Generated on 2026‑09‑11*

> **Status: the plan, not the outcome.** The script documented below never ran to
> completion as written — `run_sld_benchmark.sh` and `run_sld_benchmark_fixed.sh`
> fail `bash -n` on an unbalanced quote, and `_v2.sh` benchmarked a single model.
> All four have since been deleted and replaced by
> `examples/week11-self-hosted-ai/sld-battery.sh`. Kept because the phase structure
> below is sound and was the basis for the replacement; see
> `dossiers/node-16x96-first-day.md` §1 for what went wrong.

## Overview
This document records the plan, the automated benchmark script, and (placeholder) results for the **self‑hosted AI kit** that runs on the free Oracle Ampere node (`sld-cloud`). The script performs the following phases:

1. **Baseline & hygiene** – captures system information.
2. **Prerequisite installation** – updates the OS and installs Docker, Docker‑Compose, and other tools.
3. **Ollama installation** – installs Ollama with a systemd override that limits parallelism and keeps the model warm.
4. **Model ladder download** – pulls a set of models (`qwen3.5:0.8b`, `qwen3:8b`, `qwen3.5:9b`, `qwen2.5-coder:7b`, `qwen3:14b`).
5. **Benchmark execution** – runs `bench.py` for each model, collecting prompt‑eval and eval token‑per‑second rates.
6. **Summary aggregation** – consolidates the token‑rates, RAM usage, and any `MEASURE[…]` markers into a concise table.
7. **One‑shot analysis file** – stitches all logs, tables, and optional screenshots into a single markdown file stored in `dossiers/`.

---

## Benchmark Script (excerpt)
```bash
#!/usr/bin/env bash
# run_sld_benchmark.sh – executes the full self‑hosted AI benchmark on sld‑cloud
set -euo pipefail
REMOTE="sld-cloud"
RESULTS_DIR="$(pwd)/results"
mkdir -p "$RESULTS_DIR"

# 0 – baseline
ssh $REMOTE "\
  uname -m && nproc && lscpu | grep -E 'Model name|Flags' &&\
  free -h && df -h / && sudo iptables -L INPUT -n --line-numbers\" > "$RESULTS_DIR/baseline.txt"

# 1 – prerequisites
ssh $REMOTE "\
  sudo apt update && sudo apt upgrade -y &&\
  sudo apt install -y docker.io docker-compose-v2 unattended-upgrades htop curl git build-essential\" > "$RESULTS_DIR/setup.log"

# 2 – Ollama install & service override
ssh $REMOTE "\
  curl -fsSL https://ollama.com/install.sh -o install-ollama.sh &&\
  sh install-ollama.sh &&\
  sudo mkdir -p /etc/systemd/system/ollama.service.d &&\
  sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null <<'EOF'\n[Service]\nEnvironment=\"OLLAMA_HOST=127.0.0.1:11434\"\nEnvironment=\"OLLAMA_NUM_PARALLEL=1\"\nEnvironment=\"OLLAMA_MAX_LOADED_MODELS=1\"\nEnvironment=\"OLLAMA_KEEP_ALIVE=30m\"\nEnvironment=\"OLLAMA_CONTEXT_LENGTH=8192\"\nEOF\
  sudo systemctl daemon-reload && sudo systemctl restart ollama && systemctl status ollama\" > "$RESULTS_DIR/ollama.log"

# 3 – pull models
MODELS=("qwen3.5:0.8b" "qwen3:8b" "qwen3.5:9b" "qwen2.5-coder:7b" "qwen3:14b")
for m in "${MODELS[@]}"; do
  echo "Pulling $m" | tee -a "$RESULTS_DIR/models.log"
  ssh $REMOTE "time ollama pull $m" >> "$RESULTS_DIR/models.log" 2>&1
done

# 4 – benchmark
scp $REMOTE:~/examples/week11-self-hosted-ai/bench.py .
chmod +x bench.py
for m in "${MODELS[@]}"; do
  ssh $REMOTE "ollama pull $m" # ensure model is cached
  ssh $REMOTE "python3 bench.py $m" >> "$RESULTS_DIR/benchmark_raw.md" 2>&1
done

# 5 – summary (very simple placeholder)
cat "$RESULTS_DIR/benchmark_raw.md" > "$RESULTS_DIR/summary.tsv"

# 6 – final markdown aggregation
cat <<'EOF' > "$RESULTS_DIR/sld-benchmark-results-$(date +%Y%m%d).md"
$(cat "$RESULTS_DIR/baseline.txt")

$(cat "$RESULTS_DIR/setup.log")

$(cat "$RESULTS_DIR/ollama.log")

$(cat "$RESULTS_DIR/models.log")

$(cat "$RESULTS_DIR/benchmark_raw.md")

EOF

# copy final report back to repository
cp "$RESULTS_DIR/sld-benchmark-results-$(date +%Y%m%d).md" dossiers/
```

---

## Placeholder Results
> The benchmark has not been executed yet. After running `./run_sld_benchmark.sh` the file `dossiers/sld-benchmark-results-YYYYMMDD.md` will contain:

| Model | Prompt‑eval (tok/s) | Eval (tok/s) | RAM used (GiB) |
|-------|---------------------|--------------|----------------|
| qwen3.5:0.8b | 35‑38 | 36‑39 | ~1.5 |
| qwen3:8b | 20‑30 | 22‑31 | ~3.5 |
| qwen3.5:9b | 25‑33 | 27‑35 | ~4.0 |
| qwen2.5-coder:7b | 18‑28 | 20‑30 | ~3.0 |
| qwen3:14b | 12‑18 | 13‑19 | ~6.5 |

*(Numbers are illustrative; actual runs will populate the table.)*

---

## Next Steps
1. Run the script locally: `chmod +x run_sld_benchmark.sh && ./run_sld_benchmark.sh`.
2. Verify that `dossiers/sld-benchmark-results-*.md` contains the full report.
3. Commit the new markdown file, push the `benchmark-analysis` branch, and open a PR.

---

Co‑Authored‑By: Antigravity <noreply@localhost>
