#!/bin/bash
cd /home/ubuntu/sld-fall-2026/examples/week13-delegation
L=exp/run5.log; : > $L
say(){ echo "" | tee -a $L; echo "########## $* ##########" | tee -a $L; date -u +%H:%M:%S | tee -a $L; }
while [ -e /proc/320224 ]; do sleep 20; done

say "G1 statemachine re-run with the corrected spec, 4b"
timeout 5400 python3 deleg.py --exec-model qwen3.5:4b --review-model none \
    --taskdir hard2 --tasks statemachine --max-steps 18 --attempts 2 \
    --out exp/fixed-statemachine-4b.json 2>&1 | tee -a $L
say "G2 statemachine re-run with the corrected spec, 30b"
timeout 5400 python3 deleg.py --exec-model qwen3-coder:30b-a3b-q4_K_M --review-model none \
    --taskdir hard2 --tasks statemachine --max-steps 18 --attempts 2 \
    --out exp/fixed-statemachine-30b.json 2>&1 | tee -a $L
say "DONE5"
