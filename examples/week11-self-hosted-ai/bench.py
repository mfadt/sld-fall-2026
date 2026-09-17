#!/usr/bin/env python3
"""Benchmark models on a local Ollama server and print one markdown row per model.

Standard library only — runs on a fresh Ubuntu 24.04 node with nothing installed.

    python3 bench.py qwen3.5:0.8b qwen3.5:4b
    python3 bench.py --host http://127.0.0.1:11434 --ctx 4096 qwen3:8b

Numbers come from Ollama's own timing fields (nanoseconds) in the /api/generate
response, so nothing here is estimated. Three fixed prompts per model:

  short  — one question, a few tokens in, a paragraph out       (generation rate)
  code   — write a small function                                (what students will ask)
  long   — read ~4,000 tokens of text and summarize it           (prompt-eval rate, TTFT)

The markdown row matches the results table in dossiers/self-hosted-ai-kit.md §6.
Raw JSON for every call is appended to results/bench.jsonl for the record.

Thinking is OFF by default. On the demo node, qwen3.5:0.8b spent 2,766 tokens deliberating
over a two-sentence question at the same tokens-per-second it answers at, so with thinking
on the 300-token cap below fills with deliberation and no answer arrives. Tokens per second
is the same either way; --think turns it back on to measure that for yourself. Models with
no thinking mode reject the field, and the script silently retries without it.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

NS = 1e9

SHORT = "In three sentences, explain what SSH is to someone who has never used a terminal."

CODE = (
    "Write a Python function `rolling_median(values, window)` that returns a list of the "
    "median of each sliding window over `values`. Include a short docstring and one example."
)

# A deliberately long, boring prompt: a fake service log. It tokenizes to about 4,000
# tokens on the Qwen tokenizer (measured 4,018 on the demo node, 2026-09-02), which is why
# the default context below is 8192: at 4096 the window filled after 78 output tokens.
# Prompt-eval speed on a CPU is the number that decides whether RAG and coding agents are
# usable.
_LOG_LINE = (
    "2026-09-{d:02d}T{h:02d}:{m:02d}:00Z sensor-node-{n:02d} temp={t:.1f}C humidity={hu:d}% "
    "battery={b:d}% status={s}\n"
)
_LOG = "".join(
    _LOG_LINE.format(
        d=1 + i // 24, h=i % 24, m=(i * 7) % 60, n=1 + i % 6,
        t=18 + (i * 3) % 11 + (i % 10) / 10, hu=40 + (i * 13) % 45, b=100 - (i * 2) % 90,
        s=("ok", "ok", "ok", "low-battery", "ok", "sensor-fault")[i % 6],
    )
    for i in range(85)
)
LONG = (
    "Below is a log from a small fleet of sensor devices. Summarize it in five bullet "
    "points: which nodes reported faults, which ran low on battery, and the overall "
    "temperature range.\n\n" + _LOG
)

PROMPTS = [("short", SHORT), ("code", CODE), ("long", LONG)]


def post(host, path, payload, timeout):
    req = urllib.request.Request(
        host + path, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def get(host, path, timeout=10):
    with urllib.request.urlopen(host + path, timeout=timeout) as r:
        return json.loads(r.read())


def gb(n):
    return f"{n / 1e9:.1f} GB"


def rate(count, dur_ns):
    return (count / (dur_ns / NS)) if dur_ns else 0.0


def generate(host, payload, timeout, think):
    """POST /api/generate; if the model has no thinking mode, retry without the field."""
    if think is not None:
        try:
            return post(host, "/api/generate", {**payload, "think": think}, timeout)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code != 400 or "think" not in body.lower():
                raise
    return post(host, "/api/generate", payload, timeout)


def bench_model(host, model, ctx, timeout, log, think):
    tags = {m["name"]: m for m in get(host, "/api/tags").get("models", [])}
    disk = gb(tags[model]["size"]) if model in tags else "?"

    # Warm-up: loads the model into memory. We keep the load time, discard the answer.
    warm = generate(host, {"model": model, "prompt": "Say hi.", "stream": False,
                           "options": {"num_ctx": ctx}}, timeout, think)
    load_s = warm.get("load_duration", 0) / NS

    loaded = [m for m in get(host, "/api/ps").get("models", []) if m.get("name") == model]
    ram = gb(loaded[0]["size"]) if loaded else "?"

    out = {"model": model, "disk": disk, "ram": ram, "load_s": load_s}
    for name, prompt in PROMPTS:
        t0 = time.time()
        r = generate(host, {"model": model, "prompt": prompt, "stream": False,
                            "options": {"num_ctx": ctx, "num_predict": 300}}, timeout, think)
        wall = time.time() - t0
        row = {
            "prompt": name,
            "prompt_tokens": r.get("prompt_eval_count", 0),
            "prompt_eval_tok_s": rate(r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 0)),
            "gen_tokens": r.get("eval_count", 0),
            "gen_tok_s": rate(r.get("eval_count", 0), r.get("eval_duration", 0)),
            "ttft_s": (r.get("load_duration", 0) + r.get("prompt_eval_duration", 0)) / NS,
            "wall_s": wall,
        }
        out[name] = row
        log.write(json.dumps({"model": model, "ctx": ctx, "think": think, "ts": time.time(), **row,
                              "response_head": r.get("response", "")[:200]}) + "\n")
        log.flush()
        full = "  (context full!)" if row["prompt_tokens"] + row["gen_tokens"] >= ctx else ""
        print(f"  {name:5s}  in {row['prompt_tokens']:5d} tok @ {row['prompt_eval_tok_s']:6.1f} tok/s   "
              f"out {row['gen_tokens']:4d} tok @ {row['gen_tok_s']:5.1f} tok/s   "
              f"ttft {row['ttft_s']:6.1f}s   wall {wall:6.1f}s{full}", file=sys.stderr)
    return out


def markdown_row(o):
    gen = sum(o[p]["gen_tok_s"] for p in ("short", "code")) / 2
    return (f"| `{o['model']}` | {o['disk']} | {o['ram']} | {o['long']['prompt_eval_tok_s']:.1f} "
            f"| {gen:.1f} | {o['long']['ttft_s']:.1f} | {o['load_s']:.1f} | |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("models", nargs="+", help="Ollama model tags, e.g. qwen3.5:4b")
    ap.add_argument("--host", default=os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434"))
    ap.add_argument("--ctx", type=int, default=8192,
                    help="context window (num_ctx); must exceed the long prompt (~4,000 tok) plus 300")
    ap.add_argument("--timeout", type=int, default=1800, help="seconds per call; a 14B long prompt is slow")
    ap.add_argument("--think", action="store_true", help="let thinking models deliberate (default: off)")
    args = ap.parse_args()
    think = True if args.think else False

    try:
        get(args.host, "/api/version")
    except (urllib.error.URLError, OSError) as e:
        sys.exit(f"Cannot reach Ollama at {args.host}: {e}\nIs the service running? `systemctl status ollama`")

    os.makedirs("results", exist_ok=True)
    header = ("| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) "
              "| TTFT, long prompt (s) | Load (s) | Verdict |\n|---|---|---|---|---|---|---|---|")
    rows = []
    with open("results/bench.jsonl", "a") as log:
        for model in args.models:
            print(f"== {model}  (ctx {args.ctx}, think {'on' if think else 'off'})", file=sys.stderr)
            try:
                rows.append(markdown_row(bench_model(args.host, model, args.ctx, args.timeout, log, think)))
            except urllib.error.HTTPError as e:
                body = " ".join(e.read().decode(errors="replace").split())[:160]
                print(f"  FAILED {e.code}: {body}\n  (not pulled? `ollama pull {model}`)", file=sys.stderr)
            except (urllib.error.URLError, OSError, KeyError) as e:
                print(f"  FAILED: {e}", file=sys.stderr)
    print(header)
    print("\n".join(rows))


if __name__ == "__main__":
    main()
