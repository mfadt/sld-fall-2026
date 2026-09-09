#!/usr/bin/env python3
"""Score the delegation pipeline and price it."""
import json
g = {r["task"]: r for r in json.load(open("reviewed-30b.json"))}
s = {r["task"]: r for r in json.load(open("reviewed-7b.json"))}
tasks = list(g)

print("=== stage 2+3: execution (qwen3-coder:30b) and review ===")
print(f"{'task':<16} {'test':<6} {'30b':<13} {'7b':<13} {'either-vetoes':<14}")
print("-"*70)
ens_fe = ens_fv = 0
for t in tasks:
    truth = bool(g[t].get("passed"))
    v30, v7 = g[t].get("verdict"), s[t].get("verdict")
    ens = "veto" if "veto" in (v30, v7) else "endorse"
    bad = lambda v: "" if (v == "endorse") == truth else " X"
    if (ens == "endorse") != truth: ens_fe += 1 if not truth else 0; ens_fv += 1 if truth else 0
    print(f"{t:<16} {'PASS' if truth else 'FAIL':<6} {v30+bad(v30):<13} {v7+bad(v7):<13} {ens+bad(ens):<14}")

def score(d, name):
    fe = sum(1 for t in tasks if d[t].get("verdict")=="endorse" and not d[t].get("passed"))
    fv = sum(1 for t in tasks if d[t].get("verdict")=="veto" and d[t].get("passed"))
    up = sum(1 for t in tasks if d[t].get("verdict")=="unparseable")
    print(f"  {name:<28} false-endorse {fe}/5   false-veto {fv}/5   unparseable {up}")
print("\n=== reviewer scorecard (5 good diffs, 5 poisoned) ===")
score(g, "qwen3-coder:30b"); score(s, "qwen2.5-coder:7b")
print(f"  {'either-vetoes ensemble':<28} false-endorse {ens_fe}/5   false-veto {ens_fv}/5")
print(f"  {'harness runs the test':<28} false-endorse 0/5   false-veto 0/5   (deterministic, ~0s, 0 tokens)")

real = [g[t] for t in tasks if not t.endswith("-BAD")]
ex_in  = sum(r["exec_in"] for r in real);  ex_out = sum(r["exec_out"] for r in real)
rv_in  = sum(g[t].get("review_in",0)+s[t].get("review_in",0) for t in tasks)
rv_out = sum(g[t].get("review_out",0)+s[t].get("review_out",0) for t in tasks)
paid_in = sum(r["paid_in"] for r in real); paid_out = sum(r["paid_out"] for r in real)
secs = sum(r["exec_s"] for r in real)

print(f"\n=== economics, 5 tasks ===")
print(f"free node burned      : {ex_in:,} in + {ex_out:,} out  (execute)")
print(f"                        {rv_in:,} in + {rv_out:,} out  (both review passes)")
print(f"paid model spends     : {paid_in:,} in + {paid_out:,} out   (writes spec, reads packet, votes)")
print(f"paid if it ran the")
print(f"  same loop itself    : {ex_in:,} in + {ex_out:,} out")
print(f"input-token ratio     : {ex_in/paid_in:.0f}x fewer paid input tokens")
print(f"                        {ex_in/3/paid_in:.0f}x if the paid model needed only a third the steps")
print(f"wall clock, execution : {secs:.0f}s for 5 tasks ({secs/5:.0f}s each, contended node)")
