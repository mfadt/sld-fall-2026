#!/usr/bin/env python3
"""MEASURE[context-knob]: what does a bigger context window cost on a 23 GB node?

The node ships with OLLAMA_CONTEXT_LENGTH=8192. That is a setting, not a limit -- the
models accept far more. The reason not to raise it is RAM: the KV cache is allocated
per loaded model and competes with the weights themselves.

We do NOT edit the service unit here. options.num_ctx on /api/chat asks Ollama to load
the model at that window for the request, which is reversible, per-request, and does
not disturb anyone else using the node.

Reports, per window: resident size from `ollama ps`, time to first response (which
includes the reload), and whether it survived at all.
"""
import json, subprocess, sys, time, urllib.request
BASE = "http://127.0.0.1:11434"

def ps_row(model):
    out = subprocess.run(["ollama","ps"], capture_output=True, text=True).stdout.splitlines()
    for line in out[1:]:
        if line.startswith(model.split(":")[0]):
            f = line.split()
            return " ".join(f[2:4]), f[-3] if f[-3].isdigit() else "?"
    return "-", "-"

def probe(model, num_ctx, prompt="Reply with the single word: ready."):
    body = {"model":model,"messages":[{"role":"user","content":prompt}],"stream":False,
            "options":{"num_ctx":num_ctx},"keep_alive":"3m"}
    req = urllib.request.Request(BASE+"/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type":"application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=2400) as r: o = json.load(r)
        dt = time.time()-t0
        size, ctx = ps_row(model)
        return {"num_ctx":num_ctx,"ok":True,"s":round(dt,1),"resident":size,"ctx_loaded":ctx,
                "eval_s":round(o.get("eval_duration",0)/1e9,1)}
    except Exception as e:
        return {"num_ctx":num_ctx,"ok":False,"s":round(time.time()-t0,1),"err":str(e)[:90]}

def main():
    model = sys.argv[1]
    windows = [int(x) for x in sys.argv[2].split(",")]
    print(f"=== {model} ===")
    print(f"{'num_ctx':>9} {'ok':<5} {'resident':>12} {'loaded ctx':>11} {'total s':>8}")
    rows = []
    for w in windows:
        r = probe(model, w); rows.append(r)
        if r["ok"]:
            print(f"{w:>9} {'yes':<5} {r['resident']:>12} {r['ctx_loaded']:>11} {r['s']:>8}", flush=True)
        else:
            print(f"{w:>9} {'NO':<5} {'-':>12} {'-':>11} {r['s']:>8}   {r['err']}", flush=True)
            break
    json.dump(rows, open(f"exp/ctx-{model.replace(':','_').replace('/','_')}.json","w"), indent=1)

if __name__ == "__main__": main()
