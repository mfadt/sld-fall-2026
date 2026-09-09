#!/bin/bash
cd /home/ubuntu/sld-fall-2026/examples/week13-delegation
L=exp/run2.log; : > $L
say(){ echo "" | tee -a $L; echo "########## $* ##########" | tee -a $L; date -u +%H:%M:%S | tee -a $L; }
# wait on the first driver by PID -- matching on command-line text deadlocked earlier
while [ -e /proc/304002 ]; do sleep 20; done

say "D1 hard set, 30b (loaded last, so it goes first), 2 attempts"
timeout 7200 python3 deleg.py --exec-model qwen3-coder:30b-a3b-q4_K_M --review-model none \
    --taskdir hard --tasks multifile,regression,perf,longfile \
    --max-steps 16 --attempts 2 --out exp/hard-30b.json 2>&1 | tee -a $L
say "D2 reviewer determinism, 30b"
timeout 3600 python3 exp/review_variance.py qwen3-coder:30b-a3b-q4_K_M 5 2>&1 | tee -a $L

say "D3 hard set, 4b, 2 attempts"
timeout 7200 python3 deleg.py --exec-model qwen3.5:4b --review-model none \
    --taskdir hard --tasks multifile,regression,perf,longfile \
    --max-steps 16 --attempts 2 --out exp/hard-4b.json 2>&1 | tee -a $L

say "D4 reviewer determinism, 7b"
timeout 3600 python3 exp/review_variance.py qwen2.5-coder:7b 5 2>&1 | tee -a $L
say "D5 concurrency, corrected"
timeout 3600 python3 exp/concurrency2.py qwen2.5-coder:7b 8192 2>&1 | tee -a $L
say "DONE2"
