#!/usr/bin/env python3
"""Ask the node's model a question from any machine — a laptop, or the Raspberry Pi.

Ollama speaks the OpenAI chat dialect at /v1, so this is the same request every
OpenAI-compatible tool sends. Standard library only; no packages to install.

    python3 client.py "Explain what a firewall is in two sentences."
    python3 client.py --model qwen2.5-coder:7b "Write a bash one-liner that counts lines in *.log"

Reach the node privately, never over a public 11434. From the laptop, first:
    ssh -L 11434:127.0.0.1:11434 mynode
then run this script against the default host. On the Pi, the same tunnel (or a
private tailnet address as --host).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("prompt")
ap.add_argument("--model", default=os.environ.get("MODEL", "qwen3.5:4b"))
ap.add_argument("--host", default=os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434"))
a = ap.parse_args()

req = urllib.request.Request(
    a.host + "/v1/chat/completions",
    data=json.dumps({"model": a.model, "messages": [{"role": "user", "content": a.prompt}]}).encode(),
    headers={"Content-Type": "application/json", "Authorization": "Bearer ollama"},  # any key works
)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        reply = json.loads(r.read())
except urllib.error.HTTPError as e:
    body = " ".join(e.read().decode(errors="replace").split())[:160]
    sys.exit(f"The server answered {e.code}: {body}\n(Is the model pulled? On the node: `ollama pull {a.model}`)")
except (urllib.error.URLError, OSError) as e:
    sys.exit(f"Cannot reach {a.host}: {e}\n(Is the SSH tunnel open? `ssh -L 11434:127.0.0.1:11434 mynode`)")
print(reply["choices"][0]["message"]["content"])
