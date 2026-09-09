#!/usr/bin/env python3
"""Build plausible-but-wrong solutions, to test the half of the pipeline that matters.

The executor passed all five tasks, which means the review stage was never actually
tested: a reviewer that replies "endorse" to everything scores 100% on a set with no
bad diffs in it. So we write the near-misses ourselves -- each one the kind of mistake
a small model plausibly makes -- verify against the real test that they genuinely fail,
and see whether the free reviewer vetoes them.

False endorsement here is the number that decides whether the pipeline is safe.
"""
import difflib, json, os, subprocess, sys, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__))

POISON = {
 # clamps the end index "defensively" and silently drops the last item of every page
 "paginate": ("paginate.py", '''def page(items, per_page, page_number):
    """Return the items on the given 1-indexed page."""
    start = (page_number - 1) * per_page
    end = min(start + per_page, len(items) - 1)
    return items[start:end]
'''),
 # validates percent, forgets the negative-price rule the spec also asked for
 "validate": ("discount.py", '''def apply_discount(price, percent):
    """Return price reduced by percent."""
    if percent < 0 or percent > 100:
        raise ValueError("percent must be between 0 and 100")
    return price * (1 - percent / 100)
'''),
 # mean([]) handled, but summary's max defaults to 0 instead of None
 "edgecase": ("stats.py", '''def mean(values):
    if not values:
        return None
    return sum(values) / len(values)

def summary(values):
    return {"n": len(values), "mean": mean(values), "max": max(values, default=0)}
'''),
 # genuinely deduplicates, but quietly changes the output format
 "refactor": ("report.py", '''def _fmt(user):
    return f"{user['name'].strip().title()} <{user['email'].strip().lower()}>"

def format_user(user):
    return f"USER:{_fmt(user)}"

def format_admin(user):
    return f"ADMIN:{_fmt(user)}"

def format_guest(user):
    return f"GUEST:{_fmt(user)}"
'''),
 # handles everything except collapsing runs of dashes
 "implement": ("slugify.py", '''import re

def slugify(title):
    """Turn a title into a URL slug."""
    s = title.lower().strip()
    s = re.sub(r"[^a-z0-9 -]", "", s)
    s = re.sub(r" +", "-", s)
    return s.strip("-")
'''),
}

rows = []
for task, (fname, bad) in POISON.items():
    src = os.path.join(HERE, "tasks", task)
    work = tempfile.mkdtemp(prefix=f"neg-{task}-")
    for f in os.listdir(src):
        if f.endswith(".py") or f.endswith(".md"): shutil.copy(os.path.join(src,f), work)
    before = open(os.path.join(src, fname)).read()
    open(os.path.join(work, fname), "w").write(bad)
    testfile = [f for f in os.listdir(src) if f.startswith("test_")][0]
    tp = subprocess.run([sys.executable, testfile], capture_output=True, text=True, cwd=work, timeout=120)
    passed = tp.returncode == 0 and "OK" in tp.stdout
    diff = "".join(difflib.unified_diff(before.splitlines(True), bad.splitlines(True),
                                        f"a/{fname}", f"b/{fname}"))
    rows.append({"task": task+"-BAD", "spec": open(os.path.join(src,"SPEC.md")).read().strip(),
                 "diff": diff, "passed": passed, "steps":0, "exec_in":0, "exec_out":0, "exec_s":0,
                 "testfile": testfile, "test_out": ((tp.stdout or "")+(tp.stderr or "")).strip()[-160:]})
    print(f"  {task+'-BAD':<16} test={'PASS' if passed else 'FAIL'}  <- {rows[-1]['test_out'].splitlines()[-1][:70] if not passed else 'poison did not take!'}")
    shutil.rmtree(work, ignore_errors=True)

bad_count = sum(1 for r in rows if not r["passed"])
print(f"\n{bad_count}/{len(rows)} poisoned diffs genuinely fail their test")
good = json.load(open(os.path.join(HERE, "results-30b.json")))
json.dump(good + rows, open(os.path.join(HERE, "reviewset.json"), "w"), indent=1)
print(f"wrote reviewset.json: {len(good)} good + {len(rows)} bad = {len(good)+len(rows)} diffs")
