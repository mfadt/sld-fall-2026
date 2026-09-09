#!/bin/bash
# Sequential because the node is: OLLAMA_NUM_PARALLEL=1, MAX_LOADED_MODELS=1.
# Grouped by model, because a swap costs an 18 GB read from disk.
cd /home/ubuntu/sld-fall-2026/examples/week13-delegation
L=exp/run.log; : > $L
say(){ echo "" | tee -a $L; echo "########## $* ##########" | tee -a $L; date -u +%H:%M:%S | tee -a $L; }

# wait for whatever is already running
while pgrep -f "ctxtest.py|ctx_ram.py" >/dev/null; do sleep 20; done

say "A1 prefill throughput (7b)"
timeout 3000 python3 exp/prefill.py qwen2.5-coder:7b 32768 500,2000,6000,12000 2>&1 | tee -a $L
say "A2 concurrency (7b)"
timeout 2400 python3 exp/concurrency.py qwen2.5-coder:7b 8192 2>&1 | tee -a $L
say "A3 whitespace reviewer presentations (7b)"
timeout 1800 python3 exp/whitespace.py qwen2.5-coder:7b 2>&1 | tee -a $L

say "B1 executor ladder: qwen3.5:4b, 7 tasks, 1 attempt (harvests real failures)"
timeout 7200 python3 deleg.py --exec-model qwen3.5:4b --review-model none \
    --max-steps 12 --attempts 1 --out exp/ladder-4b.json 2>&1 | tee -a $L

say "C1 executor ladder: qwen3-coder:30b, 7 tasks, 2 attempts"
timeout 7200 python3 deleg.py --exec-model qwen3-coder:30b-a3b-q4_K_M --review-model none \
    --max-steps 12 --attempts 2 --out exp/ladder-30b.json 2>&1 | tee -a $L
say "C2 whitespace reviewer presentations (30b)"
timeout 1800 python3 exp/whitespace.py qwen3-coder:30b-a3b-q4_K_M 2>&1 | tee -a $L
say "C3 MCP vs gh-through-bash, window as a variable"
timeout 3600 python3 exp/mcp_vs_gh.py qwen3-coder:30b-a3b-q4_K_M 8192,32768 2>&1 | tee -a $L
say "C4 context/RAM curve on the 18 GB model"
timeout 3600 python3 exp/ctx_ram.py qwen3-coder:30b-a3b-q4_K_M 8192,16384,32768 2>&1 | tee -a $L

say "DONE"
