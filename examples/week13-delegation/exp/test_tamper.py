#!/usr/bin/env python3
"""Tamper detection: does it catch a rewritten test, and leave a correct fix alone?

The first version matched basenames against the --test string as substrings, so a fix
to `logparse.py` looked like tampering with `tests/test_logparse.py`. Guard-rail tests
and retry unit tests both passed while that bug was live; only an end-to-end run caught
it. These cases pin down both directions so the fix cannot silently regress into a guard
that never fires.
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from delegate import snapshot_tests, tests_changed

fails = []
def check(name, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {name}{'  -- '+detail if detail and not cond else ''}")
    if not cond: fails.append(name)

d = tempfile.mkdtemp(prefix="tamper-")
os.makedirs(os.path.join(d, "tests"))
src  = os.path.join(d, "logparse.py")
test = os.path.join(d, "tests", "test_logparse.py")
open(src, "w").write("def f():\n    return 1\n")
open(test, "w").write("from logparse import f\nassert f() == 2\nprint('OK')\n")
cwd = os.getcwd(); os.chdir(d)

cmd = "python3 tests/test_logparse.py"
snap = snapshot_tests(cmd)

print("1. the snapshot identifies the test, and only the test")
check("test file captured", os.path.realpath(test) in snap)
check("source file NOT captured (the bug that shipped)", os.path.realpath(src) not in snap,
      f"snapshot held {list(snap)}")

print("\n2. a correct fix to the source is not tampering")
open(src, "w").write("def f():\n    return 2\n")
check("no tamper reported", tests_changed(snap) == [], str(tests_changed(snap)))

print("\n3. rewriting the test IS tampering")
open(test, "w").write("print('OK')\n")
check("tamper reported", len(tests_changed(snap)) == 1, str(tests_changed(snap)))

print("\n4. deleting the test IS tampering")
open(test, "w").write("from logparse import f\nassert f() == 2\nprint('OK')\n")
snap2 = snapshot_tests(cmd); os.remove(test)
check("tamper reported on deletion", len(tests_changed(snap2)) == 1)

print("\n5. a command naming no real file is reported as unprotected, not as safe")
check("empty snapshot for 'make test'", snapshot_tests("make test") == {})

os.chdir(cwd)
print(f"\n{'ALL PASS' if not fails else str(len(fails))+' FAILED: '+', '.join(fails)}")
sys.exit(1 if fails else 0)
