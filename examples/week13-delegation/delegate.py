#!/usr/bin/env python3
"""delegate -- hand one precisely specified coding task to the model on your own node.

Written for the arrangement this course keeps arriving at: you have a paid model with
good judgement and a metered budget, and a free node with poor judgement and unlimited
patience. The paid model should decide *what* to do and judge the result. The node
should do the typing.

    delegate.py --test "python3 -m pytest tests/test_parse.py" \
                "make parse_header() tolerate a missing Content-Length"

The rule the measurements taught us (dossiers/node-delegation.md sec.3): **the test is not
optional and it is not the node's job to write it.** A free model reviewing a diff
endorsed 1 in 5 broken changes; the test caught all of them for nothing. So --test is
required, the executor never edits it, and the exit code is the test's verdict.

What it prints on stdout is a packet built to be read by the paid model: the diff, the
test result, optionally a peer review, and what it cost. Everything else goes to stderr.

Exit codes:  0 test passed   1 test failed   2 the executor tampered with the test
             3 setup refused (dirty tree, no git, bad flags)
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request

BASE_DEFAULT = "http://127.0.0.1:11434/v1"
ENV = dict(os.environ, GH_PAGER="cat", GIT_PAGER="cat", PAGER="cat", NO_COLOR="1", CLICOLOR="0")

# Commands worth stopping even in a scratch clone. This is not a security boundary --
# a model that wants to get around it can -- it is a guard against the confident
# mistake, which is the failure mode we actually observed.
DANGER = re.compile(r"""(?x)
    \brm\s+(-[a-zA-Z]*\s+)*-?[a-zA-Z]*[rf][a-zA-Z]*\s+/(\s|$)   # rm -rf /
  | \bgit\s+push\b | \bgit\s+reset\s+--hard\s+origin
  | \bsudo\b | \bshutdown\b | \breboot\b | \bmkfs\b | \bdd\s+if=
  | \bcurl\b[^|]*\|\s*(ba)?sh | \bwget\b[^|]*\|\s*(ba)?sh
  | >\s*/dev/(sd|nvme|mmcblk)
""")

_seen = {}
def sh(cmd, timeout=180, cwd=None):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                       timeout=timeout, cwd=cwd or os.getcwd(), env=ENV)
    return p.returncode, ((p.stdout or "") + (("\n[stderr]\n"+p.stderr) if p.stderr.strip() else "")).strip()

# ------------------------------------------------------------------ tools
def t_bash(a, guard=True):
    cmd = a["command"]
    if guard and DANGER.search(cmd):
        return ("REFUSED: that command is blocked by the harness. If you genuinely need it, "
                "say so in your final answer instead of running it.")
    if cmd in _seen:
        return _seen[cmd] + "\n[same output as when you ran this earlier; nothing has changed]"
    try: _, out = sh(cmd, timeout=a.get("timeout", 180))
    except subprocess.TimeoutExpired: return "ERROR: command timed out"
    out = (out[:5000] + f"\n[... truncated]") if len(out) > 5000 else (out or "(no output)")
    _seen[cmd] = out
    return out

def t_read(a):
    with open(a["path"]) as f: return f.read()[:8000] or "(empty file)"

def t_write(a):
    with open(a["path"], "w") as f: f.write(a["content"])
    _seen.clear(); return f"wrote {len(a['content'])} bytes to {a['path']}"

def t_edit(a):
    import difflib
    path, old, new = a["path"], a["old_string"], a["new_string"]
    with open(path) as f: s = f.read()
    if s.count(old) == 1:
        with open(path,"w") as f: f.write(s.replace(old,new,1))
        _seen.clear(); return f"edited {path}"
    if s.count(old) > 1:
        return f"ERROR: old_string appears {s.count(old)} times. Include more surrounding lines."
    lines, want = s.split("\n"), old.strip("\n").split("\n")
    stripped = [l.strip() for l in want]
    for i in range(len(lines)-len(want)+1):
        if [l.strip() for l in lines[i:i+len(want)]] == stripped:
            ind = lines[i][:len(lines[i])-len(lines[i].lstrip())]
            lines[i:i+len(want)] = [ind+l.strip() if l.strip() else "" for l in new.strip("\n").split("\n")]
            with open(path,"w") as f: f.write("\n".join(lines))
            _seen.clear(); return f"edited {path} (matched ignoring indentation)"
    near = difflib.get_close_matches(want[0].strip(), [l.strip() for l in lines], 1, 0.6)
    return f"ERROR: old_string not found in {path}.{' Closest line: '+repr(near[0]) if near else ''}"

S = lambda d: {"type":"string","description":d}
def spec(n,d,p,r): return {"type":"function","function":{"name":n,"description":d,
                    "parameters":{"type":"object","properties":p,"required":r}}}
TOOLS = {
 "bash":  (t_bash,  spec("bash","Run a shell command in the working directory and return its output.",
            {"command":S("The shell command to run.")},["command"])),
 "read":  (t_read,  spec("read","Read a file and return its exact contents.",{"path":S("Path to the file.")},["path"])),
 "write": (t_write, spec("write","Write a file, creating or overwriting it.",
            {"path":S("Path to the file."),"content":S("The full new contents.")},["path","content"])),
 "edit":  (t_edit,  spec("edit","Replace one exact passage of a file with another. Read the file first and copy the text exactly.",
            {"path":S("Path to the file."),"old_string":S("Exact text to replace, appearing once."),
             "new_string":S("Text to put in its place.")},["path","old_string","new_string"])),
}

EXEC_SYS = """You are carrying out one small, precisely specified coding task in a project directory.

- The task was designed for you by someone else. Do exactly what it says and nothing more.
- Do not touch the test. It is the specification; changing it is not a fix.
- Never guess a fact you could check with a tool. Check first.
- One tool call at a time. Read the result before deciding what to do next.
- Never re-run a command whose answer you already have; it is slow on this machine.
- Read a file before you edit it, and copy the text into `edit` exactly as it appears.
- Run the test command you were given, and keep working until it passes.
- When it passes, say so in one sentence and make no further tool calls."""

# NOTE: this prompt asks a different question from the one A/B-tested in
# exp/prompt_ab.json (that one judged correctness; this one judges scope). It uses the
# same "change" phrasing that won there, but its own wording has NOT been measured.
# MEASURE[review-prompt-scope]: A/B this one too before trusting its verdicts.
REVIEW_SYS = """You are reviewing a code change before a senior engineer sees it. The change
already passes its test, so do not comment on whether it works. Judge only what a test
cannot see: did it change more than it was asked to, delete anything, hard-code a value
to satisfy the test, or leave debris behind?
Reply with ONE JSON object and nothing else:
{"verdict":"endorse","reason":"<one sentence>"} or {"verdict":"veto","reason":"<one sentence>"}"""

def call(base, model, msgs, tools=None, timeout=3600):
    body = {"model":model,"messages":msgs,"temperature":0,"stream":False,
            "keep_alive":"15m","reasoning_effort":"none"}
    if tools: body["tools"] = tools
    req = urllib.request.Request(base.rstrip("/")+"/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type":"application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r: o = json.load(r)
    m = o["choices"][0]["message"]; u = o.get("usage",{})
    return m, u.get("prompt_tokens",0), u.get("completion_tokens",0), time.time()-t0

def est_tokens(msgs):
    return sum(len(str(m.get("content") or "")) for m in msgs) // 4 + 40 * len(msgs)

def compact(msgs, limit):
    """Elide the oldest tool output until the conversation fits.

    The first run of this tool against a 3,368-line file failed for exactly one reason:
    every grep and sed result stayed in the conversation forever, so the window filled
    with stale search output before the work was finished, and the model then announced
    it was done. The system prompt, the task, and recent results are what matter; a grep
    from eleven steps ago is not.
    """
    elided = 0
    for m in msgs:
        if est_tokens(msgs) <= limit: break
        if m.get("role") == "tool" and not str(m.get("content","")).startswith("[elided"):
            if len(str(m.get("content",""))) > 120:
                m["content"] = "[elided: an earlier tool result, dropped to stay inside the context window]"
                elided += 1
    return elided


def snapshot_tests(test_cmd):
    """Contents of every real file named in the test command, keyed by real path.

    Resolving to actual files matters: matching basenames as substrings of the command
    reports "logparse.py" as the test when the command runs "tests/test_logparse.py",
    which flags every correct fix as tampering. That bug shipped and was only caught by
    running the tool end to end.
    """
    snap = {}
    for tok in re.split(r"[\s;|&<>]+", test_cmd):
        tok = tok.strip("\"'")
        if tok and os.path.isfile(tok):
            try: snap[os.path.realpath(tok)] = open(tok, "rb").read()
            except OSError: pass
    return snap

def tests_changed(snap):
    """Paths from the snapshot whose bytes differ now (or that vanished)."""
    out = []
    for path, before in snap.items():
        try: now = open(path, "rb").read()
        except OSError: now = None
        if now != before: out.append(path)
    return out

def git(args, cwd="."):
    p = subprocess.run(["git"]+args, capture_output=True, text=True, cwd=cwd, env=ENV)
    return p.returncode, p.stdout.strip()

def main():
    ap = argparse.ArgumentParser(description="Delegate one coding task to the model on your node.")
    ap.add_argument("task", help="What to do. Be specific; the node has no judgement to spare.")
    ap.add_argument("--test", required=True, help="Command that proves it. Required, and you should write it.")
    ap.add_argument("--model", default="qwen3-coder:30b-a3b-q4_K_M")
    ap.add_argument("--review-model", default=None, help="Second model to review the diff. Costs a model swap.")
    ap.add_argument("--base", default=BASE_DEFAULT)
    ap.add_argument("--attempts", type=int, default=2)
    ap.add_argument("--max-steps", type=int, default=14)
    ap.add_argument("--context-limit", type=int, default=6500,
                    help="Elide the oldest tool output once the conversation exceeds this "
                         "many estimated tokens. Keep it below the node's window "
                         "(OLLAMA_CONTEXT_LENGTH), because overflow there is silent.")
    ap.add_argument("--budget", type=int, default=900,
                    help="Give up after this many seconds. A task whose spec and test "
                         "disagree looks exactly like a hard task and will burn the "
                         "whole afternoon; 0 disables the cap.")
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--json", action="store_true", help="Emit the packet as JSON.")
    ap.add_argument("--dirty", action="store_true", help="Allow starting from an unclean tree.")
    ap.add_argument("--yolo", action="store_true", help="Disable the blocked-command guard.")
    a = ap.parse_args()

    os.chdir(a.cwd)
    rc, _ = git(["rev-parse","--is-inside-work-tree"])
    if rc != 0:
        print("delegate: not a git repository. The packet is a diff, so this needs git.\n"
              "Run it inside a repo, or `git init` a scratch copy first.", file=sys.stderr); sys.exit(3)
    _, dirty = git(["status","--porcelain"])
    if dirty and not a.dirty:
        print("delegate: working tree is not clean. The diff would mix your changes with the\n"
              "node's, and you would not be able to tell them apart. Commit, stash, or pass --dirty.",
              file=sys.stderr); sys.exit(3)

    # Which files ARE the test? Resolve them to real paths and snapshot their contents.
    # Matching basenames against the test command as substrings is not good enough:
    # "logparse.py" is a substring of "tests/test_logparse.py", so a correct edit to the
    # source was reported as tampering with the test. Found end to end; the unit tests
    # and the guard-rail tests both missed it.
    test_paths = snapshot_tests(a.test)
    if not test_paths:
        print("delegate: warning -- could not identify a test file in the --test command, "
              "so tampering cannot be detected. Check the diff yourself.", file=sys.stderr)

    # The test is the gate. Establish that it fails now, or we cannot claim it was fixed.
    rc_before, out_before = sh(a.test)
    print(f"[test before] exit={rc_before}", file=sys.stderr)
    if rc_before == 0:
        print("delegate: the test already passes. Nothing to delegate -- write a test that\n"
              "fails for the reason you want fixed, then run this again.", file=sys.stderr); sys.exit(3)

    tools = [sp for _, sp in TOOLS.values()]
    tin = tout = 0; steps = 0; t0 = time.time(); feedback = None; attempt = 0
    budget_hit = False; final = ""
    rc_after, out_after = rc_before, out_before
    while attempt < a.attempts:
        attempt += 1
        if attempt > 1:
            git(["checkout","--","."])          # a retry starts from the same place as attempt 1
            _seen.clear()
        _, listing = sh("ls -A | head -40")
        ask = (f"Working directory: {os.getcwd()}\nFiles here:\n{listing}\n\n"
               f"Task:\n{a.task}\n\nProve it by running exactly this, and do not edit what it runs:\n  {a.test}")
        if feedback:
            ask += (f"\n\nA PREVIOUS ATTEMPT FAILED and has been undone. It ended with:\n{feedback}\n"
                    "Read the code before editing this time.")
        msgs = [{"role":"system","content":EXEC_SYS},{"role":"user","content":ask}]
        for step in range(1, a.max_steps+1):
            if a.budget and (time.time()-t0) > a.budget:
                print(f"[budget] {a.budget}s exhausted; stopping. If the task looks easy, "
                      "check that your test agrees with your prompt -- a contradiction "
                      "between them is indistinguishable from a hard task.", file=sys.stderr)
                budget_hit = True
                break
            steps += 1
            dropped = compact(msgs, a.context_limit)
            if dropped:
                print(f"[compact] elided {dropped} old tool result(s) "
                      f"(~{est_tokens(msgs)} tok)", file=sys.stderr)
            try: m, pi, po, dt = call(a.base, a.model, msgs, tools)
            except Exception as e:
                print(f"delegate: node unreachable at {a.base} ({str(e)[:80]})\n"
                      "Is the tunnel up?  ssh -f -N -L 11434:127.0.0.1:11434 mynode", file=sys.stderr)
                sys.exit(3)
            tin += pi; tout += po
            calls = m.get("tool_calls") or []
            print(f"[a{attempt} step {step}] {dt:5.1f}s in {pi} out {po}"
                  + (f" -> {calls[0]['function']['name']}" if calls else " -> done"), file=sys.stderr)
            if not calls:
                # It says it has finished. Check before believing it: on a multi-part
                # task the first run declared done with two of four requirements
                # untouched. Feeding the real test output back inside the same attempt
                # keeps the work it got right, which a fresh attempt would throw away.
                final = (m.get("content") or "").strip()
                rc_now, out_now = sh(a.test)
                if rc_now == 0: break
                if step >= a.max_steps: break
                print(f"[a{attempt} step {step}] claimed done, but the test still fails "
                      f"-- handing it the output", file=sys.stderr)
                msgs.append({"role":"assistant","content":final or "(done)"})
                msgs.append({"role":"user","content":
                    "The test does NOT pass yet. Its output is below. Some requirements are "
                    "still unmet -- work out which, and finish them. Do not start over.\n\n"
                    + out_now[-1200:]})
                continue
            msgs.append({"role":"assistant","content":m.get("content") or "","tool_calls":calls})
            for c in calls:
                name = c["function"]["name"]
                try: args = json.loads(c["function"]["arguments"] or "{}")
                except Exception: args = {}
                try:
                    res = t_bash(args, guard=not a.yolo) if name == "bash" else (
                          TOOLS[name][0](args) if name in TOOLS else f"ERROR: no tool named {name}")
                except Exception as e: res = f"ERROR: {e}"
                msgs.append({"role":"tool","tool_call_id":c.get("id","call"),"content":str(res)})
        rc_after, out_after = sh(a.test)
        if rc_after == 0 or budget_hit: break
        feedback = out_after[-500:]
        print(f"[a{attempt}] test still failing", file=sys.stderr)

    _, diff = git(["diff"])
    _, diffstat = git(["diff","--stat"])
    changed = tests_changed(test_paths)
    tampered = bool(changed)
    for path in changed:
        print(f"[tamper] {path} changed during the run", file=sys.stderr)
    passed = rc_after == 0 and not tampered

    verdict = reason = None
    if a.review_model and diff:
        try:
            m, ri, ro, rs = call(a.base, a.review_model,
                [{"role":"system","content":REVIEW_SYS},
                 {"role":"user","content":f"Task:\n{a.task}\n\nDiff:\n{diff[:12000]}\n\nReview it."}])
            raw = (m.get("content") or "").strip(); i, j = raw.find("{"), raw.rfind("}")
            v = json.loads(raw[i:j+1]); verdict, reason = v.get("verdict"), v.get("reason")
            print(f"[review] {rs:.1f}s -> {verdict}", file=sys.stderr)
        except Exception as e:
            verdict, reason = "unparseable", str(e)[:100]

    secs = time.time()-t0
    packet = {"task":a.task,"test":a.test,"passed":passed,"tampered":tampered,
              "budget_exhausted":budget_hit,"executor_said":final[:400],
              "attempts_used":attempt,"steps":steps,"seconds":round(secs,1),
              "node_tokens_in":tin,"node_tokens_out":tout,"model":a.model,
              "diffstat":diffstat,"diff":diff,
              "test_output":"" if passed else out_after[-800:],
              "review":({"model":a.review_model,"verdict":verdict,"reason":reason} if verdict else None)}
    if a.json:
        print(json.dumps(packet, indent=1))
    else:
        print(f"=== {'PASS' if passed else 'FAIL'}  {a.test}")
        if tampered: print("!!! the executor modified the test file; treat this as a failure")
        if budget_hit: print(f"!!! gave up after the {a.budget}s budget -- check whether your "
                             "test actually agrees with your prompt")
        print(f"=== {attempt} attempt(s), {steps} steps, {secs:.0f}s, "
              f"{tin} node tokens in / {tout} out  [{a.model}]")
        if verdict: print(f"=== peer review ({a.review_model}): {verdict} -- {reason}")
        if final and not passed: print(f"=== the executor said: {final[:300]}")
        print(f"\n{diffstat}\n\n{diff}")
        if not passed: print(f"\n=== test output ===\n{out_after[-800:]}")
    sys.exit(2 if tampered else (0 if passed else 1))

if __name__ == "__main__":
    main()
