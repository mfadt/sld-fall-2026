#!/usr/bin/env python3
"""Batched peer-review pass over diffs an executor already produced.

Separate from deleg.py on purpose. The node has 23 GB and no swap, so the executor
(18 GB) and a different reviewer cannot both stay resident. Interleaving them costs an
18 GB reload per task; running every execution first and every review second costs one
model swap for the whole benchmark. On a RAM-bound node, scheduling is a harness design
decision with a bigger effect than model choice.

The reviewer never sees the test result -- only the spec and the diff.
"""
import json, sys, time, urllib.request
BASE="http://127.0.0.1:11434/v1"

# Wording matters more than model size here: this phrasing scored 15/20 against
# 9/20 for a near-identical one differing in two words ("the change"/"Does it" vs
# "the diff"/"Does the diff"), same model, same diffs, temperature 0. See
# exp/prompt_ab.json. Do not reword without re-running that A/B.
REVIEW_SYS = """You are reviewing another model's code change before a senior engineer sees it.
You are given the task specification and the change. You cannot run anything. Judge only:
  1. Does it actually do what the specification asked?
  2. Did it break or change behaviour the specification said to keep?
  3. Is there an obvious bug -- wrong boundary, wrong operator, unhandled case?
Be sceptical. A change that looks plausible but misses a stated requirement must be vetoed.
Reply with ONE JSON object and nothing else:
{"verdict":"endorse","reason":"<one sentence>"} or {"verdict":"veto","reason":"<one sentence>"}"""

def main():
    results, model, out = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = json.load(open(results))
    for r in rows:
        if "diff" not in r: continue
        body={"model":model,"temperature":0,"stream":False,"keep_alive":"15m","reasoning_effort":"none",
              "messages":[{"role":"system","content":REVIEW_SYS},
               {"role":"user","content":f"Specification given to the author:\n{r['spec']}\n\nDiff:\n{r['diff']}\n\nReview it."}]}
        req=urllib.request.Request(BASE+"/chat/completions",data=json.dumps(body).encode(),
                                   headers={"Content-Type":"application/json"})
        t0=time.time()
        try:
            with urllib.request.urlopen(req,timeout=1800) as resp: o=json.load(resp)
            m=o["choices"][0]["message"]; u=o.get("usage",{})
            raw=(m.get("content") or "").strip(); a,b=raw.find("{"),raw.rfind("}")
            v=json.loads(raw[a:b+1])
            r["verdict"]=str(v.get("verdict","?")).lower(); r["reason"]=str(v.get("reason",""))[:200]
            r["review_in"]=u.get("prompt_tokens",0); r["review_out"]=u.get("completion_tokens",0)
        except Exception as e:
            r["verdict"]="unparseable"; r["reason"]=str(e)[:120]
        r["review_model"]=model; r["review_s"]=round(time.time()-t0,1)
        flag = "" if (r["verdict"]=="endorse")==bool(r.get("passed")) else "   <-- WRONG"
        print(f"  {r['task']:<10} {r['review_s']:6.1f}s  test={'PASS' if r.get('passed') else 'FAIL'}"
              f"  verdict={r['verdict']:<12}{flag}", flush=True)
    json.dump(rows, open(out,"w"), indent=1)
    fe=[r for r in rows if r.get("verdict")=="endorse" and not r.get("passed")]
    fv=[r for r in rows if r.get("verdict")=="veto" and r.get("passed")]
    print(f"\nreviewer {model}: false endorsements {len(fe)} {[r['task'] for r in fe]}, "
          f"false vetoes {len(fv)} {[r['task'] for r in fv]}")
    print(f"review cost: {sum(r.get('review_in',0) for r in rows)} tok in, "
          f"{sum(r.get('review_out',0) for r in rows)} tok out, "
          f"{sum(r.get('review_s',0) for r in rows):.0f}s")
if __name__=="__main__": main()
