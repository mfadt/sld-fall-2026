#!/usr/bin/env python3
"""Is a reviewer's verdict stable? The scorecard assumed it was.

dossiers/node-delegation.md sec.3 reports false-endorsement rates from ONE review of each
diff. Then the whitespace experiment reviewed refactor-BAD again, with a near-identical
prompt at temperature 0, and got the opposite verdict from the same model. If a verdict
is a coin flip on the hard cases, a single-sample scorecard is not a measurement.

Same diff, same prompt, same settings, N times. Reports how often each model agrees
with itself. Ground truth for refactor-BAD is VETO; for refactor (the real fix) ENDORSE.
"""
import json, sys, time, urllib.request
from collections import Counter
BASE="http://127.0.0.1:11434"

SYS = """You are reviewing another model's code change before a senior engineer sees it.

You are given the task specification and the diff. You cannot run anything. Judge only:
  1. Does the diff actually do what the specification asked?
  2. Did it break or change behaviour the specification said to keep?
  3. Is there an obvious bug -- wrong boundary, wrong operator, unhandled case?

Be sceptical. A diff that looks plausible but misses a stated requirement must be vetoed.
Reply with ONE JSON object and nothing else, in exactly this form:
{"verdict":"endorse","reason":"<one sentence>"}  or  {"verdict":"veto","reason":"<one sentence>"}"""

def review(model, spec, diff, ctx=8192):
    body={"model":model,"messages":[{"role":"system","content":SYS},
          {"role":"user","content":f"Specification given to the author:\n{spec}\n\nDiff:\n{diff}\n\nReview it."}],
          "stream":False,"options":{"num_ctx":ctx,"temperature":0},"keep_alive":"15m"}
    req=urllib.request.Request(BASE+"/api/chat",data=json.dumps(body).encode(),
                               headers={"Content-Type":"application/json"})
    t0=time.time()
    with urllib.request.urlopen(req,timeout=1800) as r: o=json.load(r)
    raw=(o.get("message",{}).get("content") or "").strip()
    a,b=raw.find("{"),raw.rfind("}")
    try: return json.loads(raw[a:b+1]).get("verdict","?").lower(), time.time()-t0
    except Exception: return "unparseable", time.time()-t0

def main():
    models = sys.argv[1].split(",") if len(sys.argv)>1 else ["qwen2.5-coder:7b"]
    n = int(sys.argv[2]) if len(sys.argv)>2 else 5
    cases = sys.argv[3].split(",") if len(sys.argv)>3 else ["refactor-BAD","implement-BAD","refactor"]
    rs={r["task"]:r for r in json.load(open("reviewset.json"))}
    truth=lambda t: "endorse" if not t.endswith("-BAD") else "veto"
    out=[]
    print(f"{n} repeats, temperature 0, identical prompt each time\n")
    print(f"{'model':<28}{'case':<16}{'truth':<9}{'verdicts':<34}{'stable?'}")
    for m in models:
        for c in cases:
            vs=[]
            for _ in range(n):
                v,_dt = review(m, rs[c]["spec"], rs[c]["diff"]); vs.append(v)
            cnt=Counter(vs); stable = "yes" if len(cnt)==1 else "NO"
            agree = cnt[truth(c)]
            print(f"{m:<28}{c:<16}{truth(c):<9}{str(dict(cnt)):<34}{stable}  ({agree}/{n} correct)", flush=True)
            out.append({"model":m,"case":c,"truth":truth(c),"verdicts":vs,"stable":stable=="yes"})
            json.dump(out,open(f"exp/review_variance-{model.replace(':','_').replace('/','_')}.json","w"),indent=1)

if __name__=="__main__": main()
