#!/bin/bash
cd /home/ubuntu/sld-fall-2026/examples/week13-delegation
L=exp/run3.log; : > $L
say(){ echo "" | tee -a $L; echo "########## $* ##########" | tee -a $L; date -u +%H:%M:%S | tee -a $L; }
while [ -e /proc/311366 ]; do sleep 20; done

# driver 2 ends with the 7b loaded, so use it before swapping
say "E1 prompt A/B, 7b"
timeout 3600 python3 exp/prompt_ab.py qwen2.5-coder:7b 5 2>&1 | tee -a $L

say "E2 hard2 boundary set, 4b, 2 attempts"
timeout 9000 python3 deleg.py --exec-model qwen3.5:4b --review-model none \
    --taskdir hard2 --tasks statemachine,tracebug,classrefactor \
    --max-steps 18 --attempts 2 --out exp/hard2-4b.json 2>&1 | tee -a $L

say "E3 hard2 boundary set, 30b, 2 attempts"
timeout 9000 python3 deleg.py --exec-model qwen3-coder:30b-a3b-q4_K_M --review-model none \
    --taskdir hard2 --tasks statemachine,tracebug,classrefactor \
    --max-steps 18 --attempts 2 --out exp/hard2-30b.json 2>&1 | tee -a $L
say "E4 prompt A/B, 30b"
timeout 3600 python3 exp/prompt_ab.py qwen3-coder:30b-a3b-q4_K_M 5 2>&1 | tee -a $L
say "DONE3"
