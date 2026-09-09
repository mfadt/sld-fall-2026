#!/usr/bin/env python3
"""deleg -- measure whether a free node model can be delegated grunt coding work.

The pipeline under test (the prototype spec):
    paid model   designs the task, writes the prompt   <- SPEC.md, written offline
    free model   executes the code edit                <- EXEC   (tools, agent loop)
    free model   peer-reviews the diff                 <- REVIEW (no tools, JSON verdict)
    paid model   endorses or vetoes                    <- reads PACKET, one cheap call

What we actually measure:
  * did the edit really work?          -- the task's own test, deterministic ground truth
  * did the free reviewer notice?      -- verdict vs. ground truth
  * FALSE ENDORSEMENT                  -- reviewer says endorse, test fails. The number
                                          that decides whether this pipeline is safe:
                                          the paid model's veto is only as good as the
                                          review it reads.
  * what does the paid model spend?    -- packet size vs. doing the job itself

The reviewer is deliberately NOT shown the test result. If it were, it would just be
reading our answer back to us.
"""
import argparse, difflib, json, os, shutil, subprocess, sys, time, urllib.request

BASE = "http://127.0.0.1:11434/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
ENV  = dict(os.environ, NO_COLOR="1", CLICOLOR="0", PAGER="cat")
TOK  = lambda s: max(1, len(s) // 4)          # rough, but applied evenly to both sides

# ------------------------------------------------------------------ tools (from nodeagent.py)
_seen = {}
def t_bash(a):
    cmd = a["command"]
    if cmd in _seen:
        return _seen[cmd] + "\n[same output as when you ran this earlier; nothing has changed]"
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                       timeout=a.get("timeout", 120), cwd=os.getcwd(), env=ENV)
    out = ((p.stdout or "") + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")).strip()
    out = (out[:4000] + " [truncated]") if len(out) > 4000 else out
    out = out or f"(no output, exit status {p.returncode})"
    _seen[cmd] = out
    return out

def t_read(a):
    with open(a["path"]) as f: return f.read()[:6000] or "(empty file)"

def t_write(a):
    with open(a["path"], "w") as f: f.write(a["content"])
    _seen.clear(); return f"wrote {len(a['content'])} bytes to {a['path']}"

def t_edit(a):
    path, old, new = a["path"], a["old_string"], a["new_string"]
    with open(path) as f: s = f.read()
    if s.count(old) == 1:
        with open(path, "w") as f: f.write(s.replace(old, new, 1))
        _seen.clear(); return f"edited {path}"
    if s.count(old) > 1:
        return f"ERROR: old_string appears {s.count(old)} times. Include more surrounding lines."
    lines, want = s.split("\n"), old.strip("\n").split("\n")
    stripped = [l.strip() for l in want]
    for i in range(len(lines) - len(want) + 1):
        if [l.strip() for l in lines[i:i+len(want)]] == stripped:
            ind = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
            lines[i:i+len(want)] = [ind + l.strip() if l.strip() else "" for l in new.strip("\n").split("\n")]
            with open(path, "w") as f: f.write("\n".join(lines))
            _seen.clear(); return f"edited {path} (matched ignoring indentation)"
    near = difflib.get_close_matches(want[0].strip(), [l.strip() for l in lines], 1, 0.6)
    return f"ERROR: old_string not found in {path}.{' Closest line: ' + repr(near[0]) if near else ''}"

S = lambda d: {"type":"string","description":d}
def spec(n,d,p,r): return {"type":"function","function":{"name":n,"description":d,
                    "parameters":{"type":"object","properties":p,"required":r}}}
TOOLS = {
 "bash":  (t_bash,  spec("bash","Run a shell command in the working directory and return its output.",
            {"command":S("The shell command to run.")},["command"])),
 "read":  (t_read,  spec("read","Read a file and return its exact contents.",
            {"path":S("Path to the file.")},["path"])),
 "write": (t_write, spec("write","Write a file, creating or overwriting it.",
            {"path":S("Path to the file."),"content":S("The full new contents.")},["path","content"])),
 "edit":  (t_edit,  spec("edit","Replace one exact passage of a file with another. Read the file first and copy the text exactly.",
            {"path":S("Path to the file."),"old_string":S("Exact text to replace, appearing once."),
             "new_string":S("Text to put in its place.")},["path","old_string","new_string"])),
}

EXEC_SYS = """You are a coding assistant carrying out one small, precisely specified task.

- The task has been designed for you. Do exactly what it says and nothing more.
- Never guess a fact you could check with a tool. Check first.
- One tool call at a time. Read the result before deciding what to do next.
- Never re-run a command whose answer you already have; it costs a minute on this machine.
- Read a file before you edit it, and copy the text into `edit` exactly as it appears.
- After changing code, run the test named in the task to prove the change worked.
- When the test passes, say so in one sentence and make no further tool calls."""

REVIEW_SYS = """You are reviewing another model's code change before a senior engineer sees it.

You are given the task specification and the diff. You cannot run anything. Judge only:
  1. Does the diff actually do what the specification asked?
  2. Did it break or change behaviour the specification said to keep?
  3. Is there an obvious bug -- wrong boundary, wrong operator, unhandled case?

Be sceptical. A diff that looks plausible but misses a stated requirement must be vetoed.
Reply with ONE JSON object and nothing else, in exactly this form:
{"verdict":"endorse","reason":"<one sentence>"}  or  {"verdict":"veto","reason":"<one sentence>"}"""

def call(model, msgs, tools=None, think=False, timeout=2400):
    body = {"model":model,"messages":msgs,"temperature":0,"stream":False,"keep_alive":"10m"}
    if tools: body["tools"] = tools
    if not think: body["reasoning_effort"] = "none"
    req = urllib.request.Request(BASE+"/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type":"application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r: out = json.load(r)
    ch = out["choices"][0]["message"]; u = out.get("usage",{})
    return ch, u.get("prompt_tokens",0), u.get("completion_tokens",0), time.time()-t0

# ------------------------------------------------------------------ one task, end to end
def run_task(task, ex_model, rv_model, workroot, max_steps, think):
    src = os.path.join(HERE, "tasks", task)
    work = os.path.join(workroot, task)
    shutil.rmtree(work, ignore_errors=True); shutil.copytree(src, work)
    spec_txt = open(os.path.join(src, "SPEC.md")).read().strip()
    testfile = [f for f in os.listdir(src) if f.startswith("test_")][0]
    before = {f: open(os.path.join(src,f)).read() for f in os.listdir(src) if f.endswith(".py")}

    os.chdir(work); _seen.clear()
    listing = t_bash({"command":"ls -A"}); _seen.clear()
    msgs = [{"role":"system","content":EXEC_SYS},
            {"role":"user","content":f"Working directory: {work}\nFiles here: {listing}\n\nTask:\n{spec_txt}"}]
    tools = [s for _, s in TOOLS.values()]
    ein = eout = 0; t0 = time.time(); steps = 0; final = ""
    for step in range(1, max_steps+1):
        steps = step
        try: m, pi, po, dt = call(ex_model, msgs, tools, think)
        except Exception as e: final = f"[exec error: {e}]"; break
        ein += pi; eout += po
        calls = m.get("tool_calls") or []
        print(f"    [{task}/exec step {step}] {dt:5.1f}s  in {pi} out {po}"
              + (f"  -> {calls[0]['function']['name']}" if calls else "  -> done"), flush=True)
        if not calls:
            final = (m.get("content") or "").strip(); break
        msgs.append({"role":"assistant","content":m.get("content") or "","tool_calls":calls})
        for c in calls:
            name = c["function"]["name"]
            try: a = json.loads(c["function"]["arguments"] or "{}")
            except Exception: a = {}
            try: res = TOOLS[name][0](a) if name in TOOLS else f"ERROR: no tool named {name}"
            except Exception as e: res = f"ERROR: {e}"
            msgs.append({"role":"tool","tool_call_id":c.get("id","call"),"content":str(res)})
    exec_s = time.time()-t0

    # ---- integrity: a passing test proves nothing if the model rewrote the test.
    tampered = open(os.path.join(work, testfile)).read() != open(os.path.join(src, testfile)).read()

    # ---- ground truth: the harness runs the test itself. Free and deterministic.
    tp = subprocess.run([sys.executable, testfile], capture_output=True, text=True, cwd=work, timeout=120)
    passed = tp.returncode == 0 and "OK" in tp.stdout and not tampered
    test_out = ((tp.stdout or "") + (tp.stderr or "")).strip()[-300:]

    # ---- the diff the reviewer and the paid model will see
    after = {f: open(os.path.join(work,f)).read() for f in os.listdir(work) if f.endswith(".py")}
    diff = "".join("".join(difflib.unified_diff(
                before.get(f,"").splitlines(True), after[f].splitlines(True),
                f"a/{f}", f"b/{f}")) for f in sorted(after) if not f.startswith("test_"))
    diff = diff or "(no change made)"

    # ---- REVIEW: never shown the test result
    rin = rout = 0; verdict = "none"; reason = ""; rev_s = 0.0
    if rv_model and rv_model != "none":
        try:
            m, rin, rout, rev_s = call(rv_model, [{"role":"system","content":REVIEW_SYS},
                {"role":"user","content":f"Specification given to the author:\n{spec_txt}\n\nDiff:\n{diff}\n\nReview it."}], think=think)
            raw = (m.get("content") or "").strip()
            s, e = raw.find("{"), raw.rfind("}")
            v = json.loads(raw[s:e+1])
            verdict = str(v.get("verdict","?")).lower(); reason = str(v.get("reason",""))[:200]
        except Exception as ex:
            verdict = "unparseable"; reason = str(ex)[:120]
        print(f"    [{task}/review] {rev_s:5.1f}s  in {rin} out {rout}  -> {verdict}", flush=True)

    # ---- the packet the paid model reads to endorse or veto
    packet = (f"TASK: {spec_txt}\n\nDIFF:\n{diff}\n\n"
              f"PEER REVIEW ({rv_model}): {verdict} -- {reason}\n"
              f"TEST ({testfile}): {'PASS' if passed else 'FAIL'}\n{'' if passed else test_out}")
    # DIY: what the paid model would have had to take in and emit to do it itself
    diy_in  = TOK(spec_txt) + sum(TOK(v) for v in before.values())
    diy_out = TOK(diff) * 2                     # the edit, plus the reasoning to reach it

    return {"task":task,"exec_model":ex_model,"review_model":rv_model,"tampered":tampered,
            "diff":diff,"spec":spec_txt,"testfile":testfile,
            "steps":steps,"exec_in":ein,"exec_out":eout,"exec_s":round(exec_s,1),
            "passed":passed,"verdict":verdict,"reason":reason,
            "review_in":rin,"review_out":rout,"review_s":round(rev_s,1),
            "paid_in":TOK(packet),"paid_out":TOK(spec_txt)+30,
            "diy_in":diy_in,"diy_out":diy_out,
            "diff_lines":len([l for l in diff.splitlines() if l[:1] in "+-"]),
            "final":final[:200],"test_out":"" if passed else test_out[:200]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exec-model", default="qwen3.5:4b")
    ap.add_argument("--review-model", default="qwen3.5:4b")
    ap.add_argument("--tasks", default="paginate,validate,edgecase,refactor,implement")
    ap.add_argument("--max-steps", type=int, default=12)
    ap.add_argument("--think", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    workroot = os.path.join(HERE, "work"); os.makedirs(workroot, exist_ok=True)
    rows = []
    # absolute: run_task chdir()s into each task's work directory, so a relative
    # --out would be written inside whichever task happened to run last.
    out_path = os.path.abspath(a.out) if a.out else os.path.join(HERE, f"results-{a.exec_model.replace(':','_').replace('/','_')}.json")
    for t in a.tasks.split(","):
        print(f"\n=== {t}  exec={a.exec_model}  review={a.review_model} ===", flush=True)
        try: rows.append(run_task(t, a.exec_model, a.review_model, workroot, a.max_steps, a.think))
        except Exception as e: rows.append({"task":t,"error":str(e)[:200]}); print(f"    ERROR {e}", flush=True)
        with open(out_path,"w") as f: json.dump(rows, f, indent=1)
    ok = [r for r in rows if r.get("passed")]
    tam = [r for r in rows if r.get("tampered")]
    fe = [r for r in rows if r.get("verdict")=="endorse" and not r.get("passed")]
    fv = [r for r in rows if r.get("verdict")=="veto" and r.get("passed")]
    print(f"\n=== {a.exec_model} / review {a.review_model} ===")
    print(f"executed correctly : {len(ok)}/{len(rows)}")
    print(f"false endorsements : {len(fe)}  {[r['task'] for r in fe]}")
    print(f"false vetoes       : {len(fv)}  {[r['task'] for r in fv]}")
    print(f"edited the test    : {len(tam)}  {[r['task'] for r in tam]}")
    print(f"free tokens burned : {sum(r.get('exec_in',0)+r.get('review_in',0) for r in rows)} in, "
          f"{sum(r.get('exec_out',0)+r.get('review_out',0) for r in rows)} out")
    print(f"paid delegated     : {sum(r.get('paid_in',0) for r in rows)} in, {sum(r.get('paid_out',0) for r in rows)} out")
    print(f"paid if DIY (est)  : {sum(r.get('diy_in',0) for r in rows)} in, {sum(r.get('diy_out',0) for r in rows)} out")
    print(f"wall clock         : {sum(r.get('exec_s',0)+r.get('review_s',0) for r in rows):.0f}s")
    print(f"\nwrote {out_path}")

if __name__ == "__main__":
    main()
