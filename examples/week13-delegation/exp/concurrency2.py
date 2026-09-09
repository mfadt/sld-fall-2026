#!/usr/bin/env python3
"""MEASURE[concurrency], done properly.

The first version of this measured a lie: its one-client baseline included the cold
model load, so four simultaneous clients came out "faster" than one. Warm the model
first, then measure. Kept in the repo as a worked example of a benchmark that produced
a confident, wrong number -- which is the thing this course is actually about.

The node runs OLLAMA_NUM_PARALLEL=1, so concurrent requests queue rather than share.
The number that matters to a class of twenty is what the LAST student waits.
"""
import json, statistics, sys, threading, time, urllib.request
BASE="http://127.0.0.1:11434"

def one(model, ctx, out, i, prompt):
    body={"model":model,"messages":[{"role":"user","content":prompt}],"stream":False,
          "options":{"num_ctx":ctx,"temperature":0,"num_predict":40},"keep_alive":"15m"}
    req=urllib.request.Request(BASE+"/api/chat",data=json.dumps(body).encode(),
                               headers={"Content-Type":"application/json"})
    t0=time.time()
    try:
        with urllib.request.urlopen(req,timeout=3000) as r: r.read()
        out[i]={"s":round(time.time()-t0,2),"ok":True}
    except Exception as e: out[i]={"s":round(time.time()-t0,2),"ok":False,"err":str(e)[:60]}

def burst(model, ctx, n, prompt):
    out=[None]*n
    ts=[threading.Thread(target=one,args=(model,ctx,out,i,prompt)) for i in range(n)]
    t0=time.time()
    for t in ts: t.start()
    for t in ts: t.join()
    return sorted(r["s"] for r in out if r and r["ok"]), time.time()-t0

def main():
    model=sys.argv[1] if len(sys.argv)>1 else "qwen2.5-coder:7b"
    ctx=int(sys.argv[2]) if len(sys.argv)>2 else 8192
    P="Write a Python one-liner that reverses a string. Reply with only the code."
    print(f"{model}, num_ctx={ctx}, OLLAMA_NUM_PARALLEL=1")
    print("warming the model (this load is exactly what the old version mistook for contention) ...", flush=True)
    burst(model, ctx, 1, P)
    solo,_ = burst(model, ctx, 1, P)          # warm baseline
    base = solo[0]
    print(f"warm single-client baseline: {base:.2f}s\n")
    print(f"{'clients':>8} {'first':>8} {'last':>8} {'median':>8} {'last/solo':>10} {'wall':>8}")
    rows=[{"clients":1,"latencies":solo,"median":base,"slowdown":1.0,"wall":base}]
    print(f"{1:>8} {base:>7.2f}s {base:>7.2f}s {base:>7.2f}s {1.0:>9.2f}x {base:>7.2f}s", flush=True)
    for n in (2,4,8):
        lat,wall = burst(model,ctx,n,P)
        if not lat: print(f"{n:>8}  all failed"); break
        rows.append({"clients":n,"latencies":lat,"median":round(statistics.median(lat),2),
                     "slowdown":round(lat[-1]/base,2),"wall":round(wall,2)})
        print(f"{n:>8} {lat[0]:>7.2f}s {lat[-1]:>7.2f}s {statistics.median(lat):>7.2f}s "
              f"{lat[-1]/base:>9.2f}x {wall:>7.2f}s", flush=True)
        json.dump(rows,open("exp/concurrency2.json","w"),indent=1)
    if len(rows)>1:
        r=rows[-1]
        print(f"\nThe last of {r['clients']} simultaneous clients waited {r['slowdown']}x a lone client.")
        print(f"Extrapolating a class of 20 at this per-request cost: roughly "
              f"{20*base:.0f}s for the last one in the queue.")

if __name__=="__main__": main()
