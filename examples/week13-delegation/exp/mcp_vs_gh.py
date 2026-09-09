#!/usr/bin/env python3
"""Re-run Week 12 sec.3 with the window as a variable, not an assumption.

Week 12 concluded "no MCP on this node" from an 8,192-token window. That window is a
setting (OLLAMA_CONTEXT_LENGTH), and the models accept far more. So the honest form of
the question is not "is MCP too expensive" but "at what window does MCP stop being too
expensive, and what does that window cost?"

Head to head, same question, same model:
  A. the real GitHub MCP server (docker, stdio) with its own tool schemas
  B. four tools, `gh` reached through bash -- the Week 12 answer

Measured at several num_ctx values. Uses the native /api/chat endpoint because that is
where Ollama accepts options.num_ctx.
"""
import json, os, subprocess, sys, threading, time, urllib.request

BASE = "http://127.0.0.1:11434"
REPO = "mfadt/sld-fall-2026"
QUESTION = f"In the GitHub repository {REPO}, how many pull requests are currently open? Answer with the number and their titles."

# --------------------------------------------------------------- minimal MCP client
class MCP:
    def __init__(self, argv, env):
        self.p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, bufsize=1, env=env)
        self.n = 0
        self._rpc("initialize", {"protocolVersion":"2024-11-05","capabilities":{},
                                 "clientInfo":{"name":"sld-probe","version":"1"}})
        self._notify("notifications/initialized", {})
    def _send(self, obj):
        self.p.stdin.write(json.dumps(obj)+"\n"); self.p.stdin.flush()
    def _notify(self, method, params): self._send({"jsonrpc":"2.0","method":method,"params":params})
    def _rpc(self, method, params, timeout=90):
        self.n += 1; mid = self.n
        self._send({"jsonrpc":"2.0","id":mid,"method":method,"params":params})
        deadline = time.time()+timeout
        while time.time() < deadline:
            line = self.p.stdout.readline()
            if not line: raise RuntimeError("mcp server closed")
            try: msg = json.loads(line)
            except Exception: continue
            if msg.get("id") == mid:
                if "error" in msg: raise RuntimeError(str(msg["error"])[:200])
                return msg.get("result", {})
        raise TimeoutError(method)
    def tools(self):
        out, cur = [], None
        while True:
            r = self._rpc("tools/list", {"cursor":cur} if cur else {})
            out += r.get("tools", [])
            cur = r.get("nextCursor")
            if not cur: return out
    def call(self, name, args):
        r = self._rpc("tools/call", {"name":name,"arguments":args}, timeout=120)
        parts = [c.get("text","") for c in r.get("content",[]) if c.get("type")=="text"]
        return ("\n".join(parts))[:4000] or json.dumps(r)[:2000]
    def close(self):
        try: self.p.terminate()
        except Exception: pass

def to_openai(mcp_tools):
    return [{"type":"function","function":{"name":t["name"],
             "description":(t.get("description") or "")[:400],
             "parameters":t.get("inputSchema") or {"type":"object","properties":{}}}}
            for t in mcp_tools]

# --------------------------------------------------------------- the gh-through-bash side
ENV = dict(os.environ, GH_PAGER="cat", GIT_PAGER="cat", PAGER="cat", NO_COLOR="1")
GH_TOOLS = [{"type":"function","function":{"name":"bash",
  "description":"Run a shell command and return its output. This is also how you use git and gh.",
  "parameters":{"type":"object","properties":{"command":{"type":"string","description":"The shell command to run."}},"required":["command"]}}}]
GH_SYS = f"""You answer questions about a GitHub repository by running the `gh` command through bash.
It is already signed in. Use these forms and do not use `gh api`:
  gh pr list --repo OWNER/NAME --state open --limit 20 --json number,title
  gh pr view NUMBER --repo OWNER/NAME --json number,title,state,mergedAt
`--json` takes a comma-separated list of fields. Quote arguments containing & ? * or a space.
When you have the answer, state it in plain prose and make no further tool calls."""
MCP_SYS = """You answer questions about a GitHub repository using the tools provided.
Check with a tool before answering; never guess.
When you have the answer, state it in plain prose and make no further tool calls."""

def agent(model, system, tools, dispatch, num_ctx, max_steps=8):
    msgs = [{"role":"system","content":system},{"role":"user","content":QUESTION}]
    tin = tout = 0; t0 = time.time(); steps = 0; ans = ""
    for step in range(1, max_steps+1):
        steps = step
        body = {"model":model,"messages":msgs,"tools":tools,"stream":False,
                "options":{"num_ctx":num_ctx,"temperature":0},"keep_alive":"10m"}
        req = urllib.request.Request(BASE+"/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req, timeout=2400) as r: o = json.load(r)
        except Exception as e:
            return {"steps":steps,"in":tin,"out":tout,"s":round(time.time()-t0,1),
                    "answer":f"[error: {str(e)[:80]}]","ok":False}
        m = o.get("message",{})
        tin += o.get("prompt_eval_count",0) or 0; tout += o.get("eval_count",0) or 0
        calls = m.get("tool_calls") or []
        if not calls:
            ans = (m.get("content") or "").strip(); break
        msgs.append(m)
        for c in calls:
            fn = c["function"]["name"]; args = c["function"].get("arguments") or {}
            if isinstance(args,str):
                try: args = json.loads(args)
                except Exception: args = {}
            try: res = dispatch(fn, args)
            except Exception as e: res = f"ERROR: {e}"
            msgs.append({"role":"tool","content":str(res)[:4000]})
    return {"steps":steps,"in":tin,"out":tout,"s":round(time.time()-t0,1),"answer":ans[:200],"ok":True}

def schema_tokens(tools):
    return len(json.dumps(tools))//4

def main():
    model = sys.argv[1] if len(sys.argv)>1 else "qwen3-coder:30b-a3b-q4_K_M"
    windows = [int(x) for x in (sys.argv[2] if len(sys.argv)>2 else "8192,32768").split(",")]
    tok = subprocess.run(["gh","auth","token"],capture_output=True,text=True).stdout.strip()
    menv = dict(os.environ, GITHUB_PERSONAL_ACCESS_TOKEN=tok)
    argv = ["docker","run","-i","--rm","-e","GITHUB_PERSONAL_ACCESS_TOKEN",
            "ghcr.io/github/github-mcp-server:latest","stdio"]

    print("connecting to the GitHub MCP server ...", flush=True)
    mcp = MCP(argv, menv)
    mtools_raw = mcp.tools()
    mtools = to_openai(mtools_raw)
    print(f"MCP server offers {len(mtools)} tools, schemas measure ~{schema_tokens(mtools)} tokens")
    print(f"gh-through-bash offers {len(GH_TOOLS)} tool,  schema measures ~{schema_tokens(GH_TOOLS)} tokens\n")

    rows = []
    for w in windows:
        for label, tools, system, dispatch in (
            ("gh+bash", GH_TOOLS, GH_SYS,
             lambda fn,a: subprocess.run(a.get("command",""),shell=True,capture_output=True,
                                         text=True,timeout=120,env=ENV).stdout[:4000] or "(no output)"),
            ("mcp",     mtools,   MCP_SYS, lambda fn,a: mcp.call(fn,a)),
        ):
            overhead = schema_tokens(tools)
            pct = 100.0*overhead/w
            r = agent(model, system, tools, dispatch, w)
            r.update({"window":w,"mode":label,"schema_tok":overhead,"pct_of_window":round(pct,1)})
            rows.append(r)
            print(f"num_ctx={w:<7} {label:<8} schemas {overhead:>5} tok ({pct:5.1f}% of window)  "
                  f"steps {r['steps']}  in {r['in']:>6}  {r['s']:>7}s  {r['answer'][:60]!r}", flush=True)
            json.dump(rows, open("exp/mcp-vs-gh.json","w"), indent=1)
    mcp.close()

if __name__ == "__main__": main()
