#!/usr/bin/env python3
"""MEASURE[concurrency]: what happens when a class of twenty points at one node?

The node runs OLLAMA_NUM_PARALLEL=1 and OLLAMA_MAX_LOADED_MODELS=1. So concurrent
requests do not share the machine, they queue for it. This measures the shape of that
queue: one client, then two, then four, all asking the same small question, and what
each one's latency becomes.

The number that matters for teaching is not the average. It is what the LAST student in
the queue waits.
"""
import json, statistics, sys, threading, time, urllib.request
BASE = "http://127.0.0.1:11434"

def one(model, num_ctx, out, idx):
    body = {"model":model,"messages":[{"role":"user","content":
            "Write a Python one-liner that reverses a string. Reply with only the code."}],
            "stream":False,"options":{"num_ctx":num_ctx,"temperature":0},"keep_alive":"10m"}
    req = urllib.request.Request(BASE+"/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type":"application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=3000) as r: o = json.load(r)
        out[idx] = {"s":round(time.time()-t0,1),"ok":True,
                    "eval_s":round((o.get("eval_duration",0))/1e9,1)}
    except Exception as e:
        out[idx] = {"s":round(time.time()-t0,1),"ok":False,"err":str(e)[:60]}

def main():
    model = sys.argv[1] if len(sys.argv)>1 else "qwen2.5-coder:7b"
    ctx   = int(sys.argv[2]) if len(sys.argv)>2 else 8192
    rows = []
    print(f"{model}, num_ctx={ctx}, OLLAMA_NUM_PARALLEL=1\n")
    print(f"{'clients':>8} {'first done':>11} {'last done':>10} {'median':>8} {'slowdown vs 1':>14}")
    base = None
    for n in (1, 2, 4):
        out = [None]*n
        ts = [threading.Thread(target=one, args=(model, ctx, out, i)) for i in range(n)]
        t0 = time.time()
        for t in ts: t.start()
        for t in ts: t.join()
        wall = time.time()-t0
        lat = sorted(r["s"] for r in out if r and r.get("ok"))
        if not lat:
            print(f"{n:>8}  all failed: {out[0].get('err')}"); continue
        if base is None: base = lat[0]
        rows.append({"clients":n,"latencies":lat,"wall":round(wall,1),
                     "median":round(statistics.median(lat),1),"slowdown":round(lat[-1]/base,2)})
        print(f"{n:>8} {lat[0]:>10.1f}s {lat[-1]:>9.1f}s {statistics.median(lat):>7.1f}s "
              f"{lat[-1]/base:>13.2f}x", flush=True)
        json.dump(rows, open("exp/concurrency.json","w"), indent=1)
    if rows:
        print(f"\nA queue, not a service: the last of {rows[-1]['clients']} clients waited "
              f"{rows[-1]['slowdown']}x what a lone client waits.")

if __name__ == "__main__": main()
