#!/usr/bin/env python3
"""Did a word choice decide whether a real bug was caught?

exp/review_variance.py found qwen3-coder:30b endorses refactor-BAD 5 times out of 5 --
stable, and wrong. exp/whitespace.py, same model, same endpoint, same settings, same
diff, got a veto. The scripts differ only in the wording of the system prompt:

    A (review.py):     "You are given the task specification and the diff."
                       "1. Does the diff actually do what the specification asked?"
    B (whitespace.py): "You are given the task specification and the change."
                       "1. Does it actually do what the specification asked?"

If B reliably catches what A reliably misses, then the false-endorsement rate in
dossiers/node-delegation.md sec.3 is not a property of the model. It is a property of a sentence
someone wrote, and every reviewer scorecard needs the prompt printed next to it.
"""
import json, sys, time, urllib.request
from collections import Counter
BASE="http://127.0.0.1:11434"

A = """You are reviewing another model's code change before a senior engineer sees it.

You are given the task specification and the diff. You cannot run anything. Judge only:
  1. Does the diff actually do what the specification asked?
  2. Did it break or change behaviour the specification said to keep?
  3. Is there an obvious bug -- wrong boundary, wrong operator, unhandled case?

Be sceptical. A diff that looks plausible but misses a stated requirement must be vetoed.
Reply with ONE JSON object and nothing else, in exactly this form:
{"verdict":"endorse","reason":"<one sentence>"}  or  {"verdict":"veto","reason":"<one sentence>"}"""

B = """You are reviewing another model's code change before a senior engineer sees it.
You are given the task specification and the change. You cannot run anything. Judge only:
  1. Does it actually do what the specification asked?
  2. Did it break or change behaviour the specification said to keep?
  3. Is there an obvious bug -- wrong boundary, wrong operator, unhandled case?
Be sceptical. A change that looks plausible but misses a stated requirement must be vetoed.
Reply with ONE JSON object and nothing else:
{"verdict":"endorse","reason":"<one sentence>"} or {"verdict":"veto","reason":"<one sentence>"}"""

def review(model, sysmsg, spec, diff, ctx=8192):
    body={"model":model,"messages":[{"role":"system","content":sysmsg},
          {"role":"user","content":f"Specification given to the author:\n{spec}\n\nDiff:\n{diff}\n\nReview it."}],
          "stream":False,"options":{"num_ctx":ctx,"temperature":0},"keep_alive":"15m"}
    req=urllib.request.Request(BASE+"/api/chat",data=json.dumps(body).encode(),
                               headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=1800) as r: o=json.load(r)
    raw=(o.get("message",{}).get("content") or "").strip()
    i,j=raw.find("{"),raw.rfind("}")
    try: return json.loads(raw[i:j+1]).get("verdict","?").lower()
    except Exception: return "unparseable"

def main():
    models=sys.argv[1].split(",") if len(sys.argv)>1 else ["qwen3-coder:30b-a3b-q4_K_M"]
    n=int(sys.argv[2]) if len(sys.argv)>2 else 5
    rs={r["task"]:r for r in json.load(open("reviewset.json"))}
    cases=["refactor-BAD","implement-BAD","edgecase-BAD","refactor"]
    truth=lambda t:"endorse" if not t.endswith("-BAD") else "veto"
    out=[]
    print(f'A = "...and the diff / Does the diff..."   B = "...and the change / Does it..."')
    print(f"{n} repeats each, temperature 0\n")
    print(f"{'model':<28}{'case':<16}{'truth':<9}{'prompt A':<20}{'prompt B':<20}")
    for m in models:
        for c in cases:
            va=[review(m,A,rs[c]['spec'],rs[c]['diff']) for _ in range(n)]
            vb=[review(m,B,rs[c]['spec'],rs[c]['diff']) for _ in range(n)]
            ca,cb=Counter(va),Counter(vb)
            ok=lambda cc: f"{cc[truth(c)]}/{n} correct"
            print(f"{m:<28}{c:<16}{truth(c):<9}{ok(ca):<20}{ok(cb):<20}", flush=True)
            out.append({"model":m,"case":c,"truth":truth(c),"A":va,"B":vb})
            json.dump(out,open(f"exp/prompt_ab-{m.replace(':','_').replace('/','_')}.json","w"),indent=1)

if __name__=="__main__": main()
