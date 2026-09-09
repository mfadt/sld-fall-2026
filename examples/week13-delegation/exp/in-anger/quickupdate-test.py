#!/usr/bin/env python3
"""Acceptance test for a --quick-update mode in etk/install.sh.

STATIC ONLY, on purpose. ETK's CLAUDE.md puts install.sh behind the bytes-to-atoms
threshold: "never run install/forge/publish 'to check'", and "--dry-run/--status are NOT
exemptions". So this test never executes install.sh. It checks syntax, evaluates the
argument-parsing fragment in isolation (audited first to contain no ssh/scp/rsync/rm),
and verifies control flow structurally.

Contract:
  1. install.sh still parses (bash -n).
  2. --quick-update sets QUICK_UPDATE=1; absent, QUICK_UPDATE=0. Existing flags survive.
  3. The pre-push heavy steps (probe/quiesce, provision, vault pull) are guarded so they
     do not run in quick mode.
  4. The STEP 3 pushes (bin/, scripts/, tools/) are NOT guarded off -- they still run.
  5. After the pushes and before STEP 4, quick mode exits.
"""
import re, subprocess, sys, os

SH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "etk", "install.sh")
if not os.path.exists(SH): SH = "install.sh"
src = open(SH, encoding="utf-8", errors="replace").read()
lines = src.split("\n")
fails = []
def check(name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"\n         {detail}" if detail and not ok else ""))
    if not ok: fails.append(name)

def find(pat, must=True):
    """1-based line number of the first line matching pat."""
    rx = re.compile(pat)
    for i, l in enumerate(lines, 1):
        if rx.search(l): return i
    if must: fails.append(f"anchor not found: {pat}")
    return None

# ---------------------------------------------------------------- 1. syntax
p = subprocess.run(["bash", "-n", SH], capture_output=True, text=True)
check("install.sh parses (bash -n)", p.returncode == 0, p.stderr.strip()[:400])

# ---------------------------------------------------------------- 2. flag parsing
m = re.search(r'^for arg in "\$@"; do\n(.*?)^done\n', src, re.M | re.S)
check("the `for arg in \"$@\"` parsing block is still present", bool(m))
if m:
    frag = m.group(0)
    banned = re.search(r'\b(ssh|scp|rsync|rm|dd|mkfs|reboot|shutdown|curl|wget)\b', frag)
    check("parsing block contains no transport/destructive commands (audit before eval)",
          not banned, f"found: {banned.group(0) if banned else ''}")
    if not banned:
        def parse_with(*argv):
            script = f"RESTORE_STATE=0\nDO_PAIR_ONLY=0\nQUICK_UPDATE=0\nETK_VERBOSE=0\nVAULT_SYNC=full\n{frag}\n" \
                     'echo "QUICK_UPDATE=$QUICK_UPDATE PAIR=$DO_PAIR_ONLY RESTORE=$RESTORE_STATE VERBOSE=$ETK_VERBOSE"'
            r = subprocess.run(["bash", "-c", script, "x", *argv], capture_output=True, text=True)
            return r.stdout.strip()
        out_q    = parse_with("--quick-update")
        out_none = parse_with()
        out_mix  = parse_with("--quick-update", "--verbose")
        out_pair = parse_with("--pair")
        check("--quick-update sets QUICK_UPDATE=1", "QUICK_UPDATE=1" in out_q, out_q)
        check("no flag leaves QUICK_UPDATE=0", "QUICK_UPDATE=0" in out_none, out_none)
        check("--quick-update composes with --verbose",
              "QUICK_UPDATE=1" in out_mix and "VERBOSE=1" in out_mix, out_mix)
        check("existing --pair still works and does not set quick mode",
              "PAIR=1" in out_pair and "QUICK_UPDATE=0" in out_pair, out_pair)

# ---------------------------------------------------------------- structural helper
def guarded_by_quick(target_line):
    """Is `target_line` inside an if/elif block whose condition mentions QUICK_UPDATE?

    Tracks if/fi depth and remembers, for each open `if`, whether its condition text
    referenced QUICK_UPDATE. Deliberately conservative: only `if` nesting is tracked,
    which is how this file gates its steps.
    """
    stack = []
    for i, l in enumerate(lines[:target_line], 1):
        s = l.strip()
        if re.match(r'^(el)?if\b', s):
            cond = s
            j = i
            while not re.search(r';\s*then\b|^\s*then\b', lines[j-1]) and j < min(i+4, len(lines)):
                j += 1; cond += " " + lines[j-1].strip()
            has = "QUICK_UPDATE" in cond
            if s.startswith("elif") and stack: stack[-1] = has or stack[-1]
            elif s.startswith("if"): stack.append(has)
        elif re.match(r'^fi\b', s) and stack:
            stack.pop()
    return any(stack)

push  = find(r'Pushing /bin daemons')
pull  = find(r'Pulling vault shaders')
step4 = find(r'STEP 4: VAULT PUSH')

# ---------------------------------------------------------------- 3. pre-push work is skipped
if pull:
    check("STEP 2 vault pull is inside a QUICK_UPDATE guard", guarded_by_quick(pull),
          f"line {pull} is not within any if-condition mentioning QUICK_UPDATE")

# ---------------------------------------------------------------- 4. the pushes still run
if push:
    check("STEP 3 push of /bin is NOT gated off by quick mode", not guarded_by_quick(push),
          f"line {push} sits inside a QUICK_UPDATE conditional; quick mode must still push")

# ---------------------------------------------------------------- 5. exits after pushing
if push and step4:
    exit_line = None
    for i in range(push, step4):
        if re.search(r'\bexit\b', lines[i-1]) and guarded_by_quick(i):
            exit_line = i; break
    check("quick mode exits after the pushes and before STEP 4",
          exit_line is not None,
          f"no QUICK_UPDATE-guarded `exit` between line {push} (push) and {step4} (STEP 4)")

print("\n" + ("OK" if not fails else f"{len(fails)} FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
