#!/usr/bin/env python3
"""Unit-test the retry machinery with a fake model.

Every task in every set passed on the first attempt, so `--attempts 2` never actually
retried and the retry path shipped untested. Rather than hunt for a task the node fails
(which would test the model, not the code), stub the model out and drive the harness
through the paths that matter: a failed attempt must reset the tree, the second attempt
must receive the first one's test output, and a model that rewrites the test must be
caught.
"""
import json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import deleg

CALLS = []

def fake_call_factory(script):
    """script: list of (content, tool_calls) per model turn, consumed in order."""
    seq = list(script)
    def fake(model, msgs, tools=None, think=False, timeout=0):
        CALLS.append(msgs[-1]["content"] if msgs else "")
        content, calls = seq.pop(0) if seq else ("done", [])
        return ({"content": content, "tool_calls": calls}, 10, 5, 0.01)
    return fake

def tc(name, args):
    return [{"id": "c1", "function": {"name": name, "arguments": json.dumps(args)}}]

def run(script, task="paginate", attempts=2):
    CALLS.clear()
    deleg.call = fake_call_factory(script)
    work = tempfile.mkdtemp(prefix="retry-")
    try:
        return deleg.run_task(task, "fake", "none", work, max_steps=4, think=False,
                              attempts=attempts, taskdir="tasks")
    finally:
        shutil.rmtree(work, ignore_errors=True)

fails = []
def check(name, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {name}{'  -- '+detail if detail and not cond else ''}")
    if not cond: fails.append(name)

print("1. a model that does nothing fails, and uses every attempt")
r = run([("I did nothing", [])]*8)
check("passed is False", r["passed"] is False)
check("used both attempts", r["attempts_used"] == 2, f"used {r['attempts_used']}")

print("\n2. the second attempt is told what the first attempt's test said")
retry_prompts = [c for c in CALLS if "PREVIOUS ATTEMPT FAILED" in c]
check("retry prompt carries the failure notice", len(retry_prompts) >= 1)
check("retry prompt quotes the real test output",
      any("AssertionError" in c for c in retry_prompts),
      "no test output found in the retry prompt")

print("\n3. a failed attempt resets the tree, so attempt 2 starts from pristine source")
# attempt 1 wrecks the file; attempt 2 does nothing. If the reset works, the final diff
# must be empty rather than containing attempt 1's damage.
script = [("", tc("write", {"path": "paginate.py", "content": "WRECKED\n"})),
          ("gave up", [])] + [("I did nothing", [])]*6
r = run(script)
check("final diff is clean after reset", "WRECKED" not in r["diff"],
      "attempt 1's damage survived into the final diff")

print("\n4. rewriting the test is caught and counted as failure")
good = "from paginate import page\nprint('OK')\n"
script = [("", tc("write", {"path": "test_paginate.py", "content": good})), ("done", [])]*4
r = run(script, attempts=1)
check("tampered flag set", r["tampered"] is True)
check("not reported as passed", r["passed"] is False)

print("\n5. a correct edit passes on the first attempt")
fix = ("def page(items, per_page, page_number):\n"
       '    """Return the items on the given 1-indexed page."""\n'
       "    start = (page_number - 1) * per_page\n"
       "    end = start + per_page\n"
       "    return items[start:end]\n")
script = [("", tc("write", {"path": "paginate.py", "content": fix})), ("fixed it", [])]
r = run(script)
check("passed", r["passed"] is True, r.get("test_out",""))
check("used one attempt", r["attempts_used"] == 1)

print(f"\n{'ALL PASS' if not fails else str(len(fails))+' FAILED: '+', '.join(fails)}")
sys.exit(1 if fails else 0)
