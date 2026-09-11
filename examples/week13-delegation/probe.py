#!/usr/bin/env python3
"""Capability probe: which node models can EXECUTE (tool calls) and which can REVIEW (strict JSON)?

Two different jobs need two different capabilities. A model that cannot emit a tool call
is useless as an executor but may still be an excellent reviewer, because reviewing a
diff needs no tools at all -- just reading and a verdict. qwen3-coder:30b is the case
that matters: dossiers/node-coding-assistant.md rules it out entirely, but only tested it
as an agent.
"""
import json, sys, time, urllib.request

BASE = "http://127.0.0.1:11434"
MODELS = sys.argv[1:] or ["qwen3.5:0.8b","qwen3.5:4b","qwen3.5:9b","qwen3:8b",
                          "qwen2.5-coder:7b","qwen3-coder:30b-a3b-q4_K_M"]

TOOLS = [{"type":"function","function":{"name":"read_file",
    "description":"Read a file and return its exact contents.",
    "parameters":{"type":"object","properties":{"path":{"type":"string","description":"Path to the file."}},"required":["path"]}}}]

DIFF = """--- a/wordcount.py
+++ b/wordcount.py
@@ -1,4 +1,4 @@
 def count_words(text):
-    return len(text.split(" "))
+    return len(text.split())
"""
REVIEW_SYS = ("You review code diffs. Reply with ONE JSON object and nothing else, "
              'in exactly this form: {"verdict":"endorse"|"veto","reason":"<one sentence>"}')

def call(model, msgs, tools=None, timeout=900):
    body = {"model":model,"messages":msgs,"temperature":0,"stream":False,"keep_alive":"5m"}
    if tools: body["tools"] = tools
    req = urllib.request.Request(BASE+"/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type":"application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r: out = json.load(r)
    return out["choices"][0]["message"], out.get("usage",{}), time.time()-t0

def ctx_len(model):
    req = urllib.request.Request(BASE+"/api/show", data=json.dumps({"model":model}).encode(),
                                 headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: info = json.load(r)
        for k,v in (info.get("model_info") or {}).items():
            if k.endswith(".context_length"): return v
    except Exception as e: return f"?({e})"
    return "?"

print(f"{'model':<28} {'ctx':>8}  {'tools':<22} {'json review':<22} {'t_tool':>7} {'t_rev':>7}")
print("-"*100)
for m in MODELS:
    n = ctx_len(m)
    # --- A: can it emit a parseable tool call?
    try:
        msg, u, dt1 = call(m, [{"role":"user","content":"Read the file wordcount.py and tell me what it contains."}], TOOLS)
        calls = msg.get("tool_calls") or []
        body = (msg.get("content") or "")
        if calls: tool_res = f"YES ({calls[0]['function']['name']})"
        elif "<function=" in body or '"name"' in body: tool_res = "no (unparsed text)"
        else: tool_res = "no (prose only)"
    except Exception as e: tool_res, dt1 = f"ERR {str(e)[:14]}", 0
    # --- B: can it return a strict JSON verdict on a diff?
    try:
        msg2, u2, dt2 = call(m, [{"role":"system","content":REVIEW_SYS},
            {"role":"user","content":f"Task given to the author: make count_words handle multiple spaces.\n\nDiff:\n{DIFF}\n\nReview it."}])
        raw = (msg2.get("content") or "").strip()
        s, e = raw.find("{"), raw.rfind("}")
        try:
            v = json.loads(raw[s:e+1]); rev = f"YES ({v.get('verdict','?')})"
        except Exception: rev = f"no ({raw[:14]!r})"
    except Exception as e: rev, dt2 = f"ERR {str(e)[:14]}", 0
    print(f"{m:<28} {str(n):>8}  {tool_res:<22} {rev:<22} {dt1:6.1f}s {dt2:6.1f}s", flush=True)
