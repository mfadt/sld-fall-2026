#!/usr/bin/env python3
"""nodeagent -- a coding assistant whose brain is a model on your own cloud node.

Four tools, no MCP, no dependencies outside the standard library. GitHub is reached
the way you would reach it yourself: the `gh` command, through the shell tool. That
costs about 180 tokens of instructions instead of the ~4,800 tokens of JSON schema
that GitHub's MCP server spends on fifty tool definitions -- which matters, because
the node's whole context window is 8,192 tokens.

  ssh -f -N -L 11434:127.0.0.1:11434 mynode
  python3 nodeagent.py --model qwen3.5:4b "fix the failing test in this directory"

Every step prints what it cost: tokens in, tokens out, seconds. That is the point.
"""
import argparse, difflib, json, os, subprocess, sys, time, urllib.request

# --------------------------------------------------------------------- the tools
# Keep this list short. Each tool's name, description and parameters are re-sent to
# the model on every single turn, so a tool you rarely use still costs you on every
# turn you don't use it.

ENV = dict(os.environ, GH_PAGER="cat", GIT_PAGER="cat", PAGER="cat",
           NO_COLOR="1", CLICOLOR="0", GH_PROMPT_DISABLED="1")

_seen = {}   # command -> output, for this run only

def t_bash(a):
    cmd = a["command"]
    if cmd in _seen:
        # The model likes to re-run a command "to make sure". Nothing has changed
        # since it last ran, and on this node that costs a quarter of a minute.
        return _seen[cmd] + "\n[this is the same output as when you ran this command earlier; nothing has changed since]"
    p = subprocess.run(a["command"], shell=True, capture_output=True, text=True,
                       timeout=a.get("timeout", 120), cwd=os.getcwd(), env=ENV)
    out = (p.stdout or "") + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")
    out = out.strip()
    if len(out) > 6000:
        out = out[:6000] + f"\n[... truncated, {len(out)} chars total]"
    out = out or f"(no output, exit status {p.returncode})"
    _seen[cmd] = out
    return out

def t_read(a):
    with open(a["path"]) as f: text = f.read()
    # Deliberately NO line numbers: the model has to reproduce exact strings for
    # `edit`, and numbers in the margin are the single biggest cause of it getting
    # the indentation wrong.
    return text[:6000] or "(empty file)"

def t_write(a):
    with open(a["path"], "w") as f: f.write(a["content"])
    _seen.clear()
    return f"wrote {len(a['content'])} bytes to {a['path']}"

def t_edit(a):
    path, old, new = a["path"], a["old_string"], a["new_string"]
    with open(path) as f: s = f.read()
    if s.count(old) == 1:
        with open(path, "w") as f: f.write(s.replace(old, new, 1))
        _seen.clear()          # the tree changed; every cached command result is stale
        return f"edited {path}"
    if s.count(old) > 1:
        return f"ERROR: old_string appears {s.count(old)} times. Include more surrounding lines to make it unique."
    # A small model will get the leading whitespace wrong. Rather than make it guess
    # again -- three more minutes on this node -- match ignoring indentation and
    # re-apply the file's own indentation to the replacement.
    lines, want = s.split("\n"), old.strip("\n").split("\n")
    stripped = [l.strip() for l in want]
    for i in range(len(lines) - len(want) + 1):
        if [l.strip() for l in lines[i:i+len(want)]] == stripped:
            indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
            repl = [indent + l.strip() if l.strip() else "" for l in new.strip("\n").split("\n")]
            lines[i:i+len(want)] = repl
            with open(path, "w") as f: f.write("\n".join(lines))
            _seen.clear()
            return f"edited {path} (matched ignoring indentation)"
    near = difflib.get_close_matches(want[0].strip(), [l.strip() for l in lines], 1, 0.6)
    hint = f" Closest line in the file is: {near[0]!r}" if near else ""
    return f"ERROR: old_string not found in {path}. Read the file and copy the text exactly.{hint}"

S = lambda d: {"type": "string", "description": d}
def spec(name, desc, props, req):
    return {"type":"function","function":{"name":name,"description":desc,
            "parameters":{"type":"object","properties":props,"required":req}}}

TOOLS = {
 "bash":  (t_bash,  spec("bash","Run a shell command in the working directory and return its output. This is also how you use git and gh.",
             {"command":S("The shell command to run.")},["command"])),
 "read":  (t_read,  spec("read","Read a file and return its exact contents.",
             {"path":S("Path to the file.")},["path"])),
 "write": (t_write, spec("write","Write a file, creating or overwriting it.",
             {"path":S("Path to the file."),"content":S("The full new contents.")},["path","content"])),
 "edit":  (t_edit,  spec("edit","Replace one exact passage of a file with another. Read the file first and copy the text exactly.",
             {"path":S("Path to the file."),"old_string":S("Exact text to replace, appearing once in the file."),
              "new_string":S("Text to put in its place.")},["path","old_string","new_string"])),
}

SYSTEM = """You are a coding assistant working in a project directory on the user's laptop.

- Never guess a fact you could check with a tool. Check first, then answer.
- One tool call at a time. Read the result before deciding what to do next.
- Never run a command whose answer you already have. Re-reading or re-running to
  "make sure" costs a minute on this machine and tells you nothing new.
- Read a file before you edit it, and copy the text into `edit` exactly as it appears.
- After changing code, run the test or the command that proves the change worked.
- When the task is done, answer in plain prose and make no further tool calls.

GitHub: use the `gh` command through `bash`. It is already signed in. Use these forms
and do not use `gh api` -- its flags are different and its URLs need quoting:
  gh pr list  --repo OWNER/NAME --state merged --limit 3 --json number,title,mergedAt
  gh pr view  NUMBER --repo OWNER/NAME --json number,title,state,mergedAt,author,headRefName
  gh pr diff  NUMBER --repo OWNER/NAME
  gh issue list --repo OWNER/NAME --state open --limit 20 --json number,title
`--json` takes a comma-separated list of fields and prints JSON; add `--jq '.[].title'`
to pull out one field. `--state` and `--limit` belong to `list`, not to other commands.
Quote any argument containing & ? * or a space, or the shell will mangle it.

Never push to the main branch and never force-push. Branch, then open a pull request."""

def github_repo():
    """owner/name for the current directory, or None.

    `gh` works this out from the git remote, but it cannot when the remote uses an
    SSH host alias like `git@github-teaching:owner/name.git` -- and a class that
    keeps a separate GitHub identity per machine will use aliases. So resolve it
    here and hand it to the model, rather than let it burn four turns guessing.
    """
    p = subprocess.run(["git","remote","get-url","origin"], capture_output=True, text=True, env=ENV)
    if p.returncode: return None
    url = p.stdout.strip()
    if url.endswith(".git"): url = url[:-4]
    tail = url.split(":")[-1] if ":" in url and "//" not in url else "/".join(url.split("/")[-2:])
    parts = [x for x in tail.split("/") if x]
    return "/".join(parts[-2:]) if len(parts) >= 2 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task")
    ap.add_argument("--model", default="qwen3.5:4b")
    ap.add_argument("--base", default="http://127.0.0.1:11434/v1")
    ap.add_argument("--max-steps", type=int, default=15)
    ap.add_argument("--cwd", default=None)
    args = ap.parse_args()
    if args.cwd: os.chdir(args.cwd)

    tools = [s for _, s in TOOLS.values()]
    print(f"[setup] model={args.model}  tools={len(tools)}  cwd={os.getcwd()}", file=sys.stderr)
    # One free look around, folded into the first message. Costs ~80 tokens; saves the
    # model spending a whole 40-second turn running `ls` before it can start.
    here = t_bash({"command":"ls -A | head -40; echo ---; git status -sb 2>/dev/null | head -8"})
    repo = github_repo()
    _seen.clear()
    msgs = [{"role":"system","content":SYSTEM},
            {"role":"user","content":f"Working directory: {os.getcwd()}\n{here}\n"
                                     + (f"GitHub repository: {repo} (pass this to gh as --repo {repo})\n" if repo else "")
                                     + f"\nTask: {args.task}"}]
    t_start = time.time(); tok_in = tok_out = 0

    for step in range(1, args.max_steps+1):
        body = json.dumps({"model":args.model,"messages":msgs,"tools":tools,
                           "temperature":0,"stream":False}).encode()
        req = urllib.request.Request(args.base.rstrip("/")+"/chat/completions", data=body,
                                     headers={"Content-Type":"application/json"})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=3600) as r: out = json.load(r)
        dt = time.time()-t0
        m = out["choices"][0]["message"]; u = out.get("usage",{})
        tok_in += u.get("prompt_tokens",0); tok_out += u.get("completion_tokens",0)
        calls = m.get("tool_calls") or []
        print(f"\n[step {step}] {dt:5.1f}s  in {u.get('prompt_tokens',0)} tok  out {u.get('completion_tokens',0)} tok", file=sys.stderr)

        if not calls:
            text = (m.get("content") or "").strip() or (m.get("reasoning") or "").strip()
            if "<function=" in text:
                print("[!] this model emitted its tool call as text; Ollama could not parse it", file=sys.stderr)
            print("\n=== ANSWER ===\n" + text)
            break
        msgs.append({"role":"assistant","content":m.get("content") or "","tool_calls":calls})
        for c in calls:
            name = c["function"]["name"]
            try: a = json.loads(c["function"]["arguments"] or "{}")
            except Exception: a = {}
            print(f"  -> {name}({json.dumps(a)[:160]})", file=sys.stderr)
            try: result = TOOLS[name][0](a) if name in TOOLS else f"ERROR: there is no tool named {name}"
            except Exception as e: result = f"ERROR: {e}"
            print(f"     {str(result)[:200].replace(chr(10),' | ')}", file=sys.stderr)
            msgs.append({"role":"tool","tool_call_id":c.get("id","call"),"content":str(result)})
    else:
        print("\n=== gave up after max steps ===")

    print(f"\n[total] {time.time()-t_start:.1f}s  {tok_in} tok in  {tok_out} tok out  {step} steps", file=sys.stderr)

if __name__ == "__main__":
    main()
