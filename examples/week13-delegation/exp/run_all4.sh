#!/bin/bash
cd /home/ubuntu/sld-fall-2026/examples/week13-delegation
L=exp/run4.log; : > $L
say(){ echo "" | tee -a $L; echo "########## $* ##########" | tee -a $L; date -u +%H:%M:%S | tee -a $L; }
while [ -e /proc/318466 ]; do sleep 20; done

say "F1 delegate.py end to end on a scratch repo it has never seen"
cd /tmp/delegate-trial
timeout 3600 python3 /home/ubuntu/sld-fall-2026/examples/week13-delegation/delegate.py \
  --test "python3 tests/test_logparse.py" \
  --model qwen3.5:4b --attempts 2 \
  "count_levels() crashes on lines that are not log lines, because parse_line returns None for them and the result is indexed without checking. Skip unparseable lines instead. Do not change the regex." \
  2>&1 | tee -a /home/ubuntu/sld-fall-2026/examples/week13-delegation/exp/run4.log
echo "DELEGATE_EXIT=$?" | tee -a /home/ubuntu/sld-fall-2026/examples/week13-delegation/exp/run4.log
cd /home/ubuntu/sld-fall-2026/examples/week13-delegation
say "DONE4"
