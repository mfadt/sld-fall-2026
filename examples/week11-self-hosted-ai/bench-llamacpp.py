#!/usr/bin/env python3
"""bench.py, but against a llama-server instead of Ollama.

Same three prompts, same 300-token cap, same thinking-off default, same markdown row as
dossiers/self-hosted-ai-kit.md §6, so a row from this script sits next to a row from bench.py.
Numbers come from llama-server's own `timings` block in the /v1/chat/completions response
(prompt_ms / predicted_ms), so nothing here is estimated.

    python3 bench-llamacpp.py --label 'Air M1 Vulkan' --load-s 4.2 --ram '3.9 GB'

Load time and resident memory are not reported by the server, so pass them in from the
launch log (--load-s, --ram); they print as given.
"""
import argparse
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import PROMPTS  # the three prompts, unchanged


def post(host, path, payload, timeout):
    req = urllib.request.Request(host + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def run(host, prompt, timeout, think):
    payload = {
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 300, "stream": False,
        # Ollama's params blob for qwen3.5:4b: temperature 1, top_k 20, top_p 0.95, presence 1.5
        "temperature": 1.0, "top_k": 20, "top_p": 0.95, "presence_penalty": 1.5,
        "chat_template_kwargs": {"enable_thinking": bool(think)},
    }
    return post(host, "/v1/chat/completions", payload, timeout)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="http://127.0.0.1:8080")
    ap.add_argument("--label", default="llama-server")
    ap.add_argument("--disk", default="?")
    ap.add_argument("--ram", default="?")
    ap.add_argument("--load-s", type=float, default=0.0)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--think", action="store_true")
    args = ap.parse_args()

    run(args.host, "Say hi.", args.timeout, args.think)  # warm-up, discarded
    os.makedirs("results", exist_ok=True)
    out = {}
    with open("results/bench.jsonl", "a") as log:
        for name, prompt in PROMPTS:
            t0 = time.time()
            r = run(args.host, prompt, args.timeout, args.think)
            wall = time.time() - t0
            t = r["timings"]
            row = {
                "prompt": name,
                "prompt_tokens": t["prompt_n"],
                "prompt_eval_tok_s": t["prompt_n"] / (t["prompt_ms"] / 1000),
                "gen_tokens": t["predicted_n"],
                "gen_tok_s": t["predicted_n"] / (t["predicted_ms"] / 1000),
                "ttft_s": t["prompt_ms"] / 1000,
                "wall_s": wall,
            }
            out[name] = row
            log.write(json.dumps({"model": args.label, "think": args.think, "ts": time.time(), **row,
                                  "response_head": r["choices"][0]["message"]["content"][:200]}) + "\n")
            print(f"  {name:5s}  in {row['prompt_tokens']:5d} tok @ {row['prompt_eval_tok_s']:6.1f} tok/s   "
                  f"out {row['gen_tokens']:4d} tok @ {row['gen_tok_s']:5.1f} tok/s   "
                  f"ttft {row['ttft_s']:6.1f}s   wall {wall:6.1f}s", file=sys.stderr)
    gen = (out["short"]["gen_tok_s"] + out["code"]["gen_tok_s"]) / 2
    print("| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) "
          "| TTFT, long prompt (s) | Load (s) | Verdict |\n|---|---|---|---|---|---|---|---|")
    print(f"| `{args.label}` | {args.disk} | {args.ram} | {out['long']['prompt_eval_tok_s']:.1f} "
          f"| {gen:.1f} | {out['long']['ttft_s']:.1f} | {args.load_s:.1f} | |")


if __name__ == "__main__":
    main()
