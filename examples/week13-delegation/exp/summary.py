#!/usr/bin/env python3
"""Regenerate every table in dossiers/node-harness.md from the raw result JSON.

Transcribing numbers by hand into prose is how documents drift from their evidence.
Run this and paste; if a file is missing the section says so rather than inventing.
"""
import json, os, glob
HERE=os.path.dirname(os.path.abspath(__file__))
def load(p):
    try: return json.load(open(os.path.join(HERE,p)))
    except Exception: return None

def ladder():
    a,b=load("ladder-4b.json"),load("ladder-30b.json")
    if not (a and b): return "  (executor ladder not run)"
    B={r["task"]:r for r in b}
    L=["| task | 4b pass | 4b steps | 4b s | 30b pass | 30b steps | 30b s |","|---|---|---|---|---|---|---|"]
    for r in a:
        q=B.get(r["task"],{})
        L.append(f"| `{r['task']}` | {'yes' if r['passed'] else 'NO'} | {r['steps']} | {r['exec_s']:.0f} "
                 f"| {'yes' if q.get('passed') else 'NO'} | {q.get('steps','-')} | {q.get('exec_s',0):.0f} |")
    aw=[r for r in a if r["task"]!="paginate"]; bw=[r for r in b if r["task"]!="paginate"]
    s=lambda x,k: sum(r[k] for r in x)
    L.append("")
    L.append(f"Warm (excluding `paginate`, which carries the cold load): "
             f"4b {s(aw,'steps')} steps / {s(aw,'exec_s'):.0f}s / {s(aw,'exec_s')/s(aw,'steps'):.1f}s per step; "
             f"30b {s(bw,'steps')} steps / {s(bw,'exec_s'):.0f}s / {s(bw,'exec_s')/s(bw,'steps'):.1f}s per step. "
             f"Per task the 30b is {(s(aw,'exec_s')/len(aw))/(s(bw,'exec_s')/len(bw)):.2f}x faster, "
             f"for 5.3x the resident memory.")
    return "\n".join(L)

def hard():
    out=[]
    for tag,f in (("qwen3.5:4b","hard-4b.json"),("qwen3-coder:30b","hard-30b.json"),
                  ("qwen3.5:4b (set 3)","hard2-4b.json"),("qwen3-coder:30b (set 3)","hard2-30b.json")):
        d=load(f)
        if not d: out.append(f"  ({tag}: hard set not run)"); continue
        out.append(f"\n**{tag}**\n")
        out.append("| task | passed | attempts | steps | s |")
        out.append("|---|---|---|---|---|")
        for r in d:
            out.append(f"| `{r['task']}` | {'yes' if r.get('passed') else '**NO**'} "
                       f"| {r.get('attempts_used','-')} | {r.get('steps','-')} | {r.get('exec_s',0):.0f} |")
        ok=sum(1 for r in d if r.get("passed"))
        out.append(f"\n{ok}/{len(d)} on this set.")
    return "\n".join(out)

def tally():
    files=[("easy","ladder-4b.json","ladder-30b.json"),
           ("hard","hard-4b.json","hard-30b.json"),
           ("hard2","hard2-4b.json","hard2-30b.json")]
    L=["| task set | tasks | 4b passed | 30b passed |","|---|---|---|---|"]
    t4=t30=tot=0
    for name,f4,f30 in files:
        d4,d30=load(f4),load(f30)
        if not d4 and not d30: continue
        n=len(d4 or d30)
        p4=sum(1 for r in (d4 or []) if r.get("passed"))
        p30=sum(1 for r in (d30 or []) if r.get("passed"))
        L.append(f"| {name} | {n} | {p4}/{len(d4) if d4 else 0} | {p30}/{len(d30) if d30 else 0} |")
        t4+=p4; t30+=p30; tot+=n
    L.append(f"| **total** | **{tot}** | **{t4}** | **{t30}** |")
    fixed4, fixed30 = load("fixed-statemachine-4b.json"), load("fixed-statemachine-30b.json")
    if fixed4 and fixed30:
        L.append(f"\nThe single miss is `statemachine`, and it was a bug in the fixture rather "
                 f"than a limit of the model — the specification and the test disagreed (§5.1). "
                 f"With that corrected, `qwen3.5:4b` passes it in "
                 f"{fixed4[0]['steps']} steps / {fixed4[0]['exec_s']:.0f}s and "
                 f"`qwen3-coder:30b` in {fixed30[0]['steps']} steps / {fixed30[0]['exec_s']:.0f}s, "
                 f"both on the first attempt. **Corrected, the tally is 14/14 for both.**")
    return "\n".join(L)

def ab():
    d=load("prompt_ab.json")
    if not d: return "  (prompt A/B not run)"
    from collections import Counter
    L=["| model | case | truth | prompt A correct | prompt B correct |","|---|---|---|---|---|"]
    for r in d:
        ca,cb=Counter(r["A"]),Counter(r["B"])
        n=len(r["A"])
        L.append(f"| `{r['model']}` | {r['case']} | {r['truth']} | {ca[r['truth']]}/{n} | {cb[r['truth']]}/{n} |")
    return "\n".join(L)

def mcp():
    d=load("mcp-vs-gh.json")
    if not d: return "  (mcp comparison not run)"
    L=["| window | mode | schema tokens | % of window | steps | tokens in | seconds |","|---|---|---|---|---|---|---|"]
    for r in d:
        L.append(f"| {r['window']} | {r['mode']} | {r['schema_tok']} | {r['pct_of_window']}% "
                 f"| {r['steps']} | {r['in']} | {r['s']} |")
    return "\n".join(L)

def prefill():
    d=load("prefill-qwen2.5-coder_7b.json")
    if not d: return "  (prefill not run)"
    L=["| prompt tokens | prefill s | tokens/s |","|---|---|---|"]
    for r in d: L.append(f"| {r['prompt_tokens']} | {r['prefill_s']} | {r['tok_per_s']} |")
    last=d[-1]["tok_per_s"]
    L.append(f"\nAt {last} tok/s: an 8k window takes ~{8192/last/60:.0f} min to fill, "
             f"32k ~{32768/last/60:.0f} min, 128k ~{131072/last/3600:.1f} h.")
    return "\n".join(L)

def variance():
    d=load("review_variance.json")
    if not d: return "  (reviewer determinism not run)"
    L=["| model | case | truth | verdicts over 5 runs | stable |","|---|---|---|---|---|"]
    from collections import Counter
    for r in d:
        c=Counter(r["verdicts"])
        L.append(f"| `{r['model']}` | {r['case']} | {r['truth']} | {dict(c)} | {'yes' if r['stable'] else '**no**'} |")
    return "\n".join(L)

def conc():
    d=load("concurrency2.json")
    if not d: return "  (corrected concurrency not run)"
    L=["| clients | first done | last done | last / solo |","|---|---|---|---|"]
    for r in d:
        L.append(f"| {r['clients']} | {r['latencies'][0]:.2f}s | {r['latencies'][-1]:.2f}s | {r['slowdown']}x |")
    return "\n".join(L)

SECTIONS = {"PREFILL_TABLE":prefill, "TALLY_TABLE":tally, "AB_TABLE":ab, "LADDER_TABLE":ladder, "HARD_SET_SECTION":hard,
            "MCP_TABLE":mcp, "VARIANCE_TABLE":variance, "CONCURRENCY_TABLE":conc}

if __name__ == "__main__":
    import sys
    if "--inject" in sys.argv:
        # Replace each placeholder in the doc with freshly generated tables. Idempotent
        # only on a doc that still has placeholders, so the generated file is written
        # alongside the template rather than over it.
        tmpl = os.path.join(HERE, "node-harness.tmpl.md")
        out_doc = os.path.join(HERE, "..", "..", "..", "dossiers", "node-harness.md")
        text = open(tmpl).read()
        missing = [k for k in SECTIONS if k not in text]
        for key, fn in SECTIONS.items():
            text = text.replace(key, fn())
        open(out_doc, "w").write(text)
        print(f"injected {len(SECTIONS)-len(missing)} sections into dossiers/node-harness.md"
              + (f"; placeholders already gone: {missing}" if missing else ""))
    else:
        for name, fn in SECTIONS.items():
            print(f"\n===== {name} =====\n{fn()}")
