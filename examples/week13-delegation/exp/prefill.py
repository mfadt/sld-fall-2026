#!/usr/bin/env python3
"""What a big context window actually costs: time, not just memory.

RAM is the obvious cost of raising OLLAMA_CONTEXT_LENGTH and it is the one people
discuss. It is not the binding one. Before a CPU-only node can answer, it must *prefill*
-- run the whole prompt through the model once -- and on four Neoverse-N1 cores that is
slow and linear in prompt length. A window you cannot afford to fill is not a window.

Ollama reports prompt_eval_count and prompt_eval_duration, so this is measured directly
rather than inferred: tokens of prompt, seconds to prefill, tokens/second.
"""
import json, sys, time, urllib.request
BASE="http://127.0.0.1:11434"

def run(model, approx_tokens, num_ctx):
    # ~11 tokens per repeated line; a unique index per line defeats any prefix cache.
    n = max(1, approx_tokens // 11)
    filler = "".join(f"line {i}: the quick brown fox jumps over the lazy dog\n" for i in range(n))
    body={"model":model,"messages":[{"role":"user","content":filler+"\nReply with the single word: done."}],
          "stream":False,"options":{"num_ctx":num_ctx,"temperature":0,"num_predict":4},"keep_alive":"10m"}
    req=urllib.request.Request(BASE+"/api/chat",data=json.dumps(body).encode(),
                               headers={"Content-Type":"application/json"})
    t0=time.time()
    with urllib.request.urlopen(req,timeout=3600) as r: o=json.load(r)
    wall=time.time()-t0
    pc=o.get("prompt_eval_count",0) or 0
    pd=(o.get("prompt_eval_duration",0) or 0)/1e9
    return {"asked":approx_tokens,"prompt_tokens":pc,"prefill_s":round(pd,1),
            "wall_s":round(wall,1),"tok_per_s":round(pc/pd,1) if pd>0 else None}

def main():
    model = sys.argv[1] if len(sys.argv)>1 else "qwen2.5-coder:7b"
    ctx   = int(sys.argv[2]) if len(sys.argv)>2 else 32768
    sizes = [int(x) for x in (sys.argv[3] if len(sys.argv)>3 else "500,2000,6000,12000,24000").split(",")]
    print(f"{model}, num_ctx={ctx}\n")
    print(f"{'prompt tok':>11} {'prefill s':>10} {'tok/s':>8} {'wall s':>8}")
    rows=[]
    for s_ in sizes:
        try:
            r=run(model,s_,ctx); rows.append(r)
            print(f"{r['prompt_tokens']:>11} {r['prefill_s']:>10} {r['tok_per_s'] or '-':>8} {r['wall_s']:>8}", flush=True)
            json.dump(rows,open(f"exp/prefill-{model.replace(':','_').replace('/','_')}.json","w"),indent=1)
        except Exception as e:
            print(f"{s_:>11}  FAILED {str(e)[:60]}", flush=True); break
    if len(rows)>=2 and rows[-1]["tok_per_s"]:
        r=rows[-1]
        print(f"\nAt {r['tok_per_s']} tok/s of prefill, filling an 8k window costs "
              f"~{8192/r['tok_per_s']/60:.1f} min; a 32k window ~{32768/r['tok_per_s']/60:.1f} min; "
              f"a 128k window ~{131072/r['tok_per_s']/3600:.1f} h.")

if __name__=="__main__": main()
