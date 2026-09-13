# Week 11 — self-hosted AI kit (experimental)

**Status: being proven on the demo node.** This folder is the kit described in
[`docs/self-hosted-ai-kit.md`](../../docs/self-hosted-ai-kit.md) (Plan A), with
[Plan B](../../docs/self-hosted-ai-kit-plan-b.md) spending Oracle's trial credit and
[Plan C](../../docs/self-hosted-ai-kit-plan-c.md) using no Oracle at all; read Plan A first.
It becomes the Week 11 example once the numbers in the plan's results table are measured
and the student guide is written from a run that worked.

| File | Plan phase | What it is |
|---|---|---|
| `bench.py` | 2 | Benchmarks models on the node's Ollama and prints the results-table row. Standard library only. |
| `student-bench.sh` | 2 | Runs `bench.py` over rungs 1–3 on your own node and writes `results/community/<username>.md` for you to pull-request. Pins the model list and settings so every student's numbers are comparable. |
| `sld-battery.sh` | 2 | Instructor-side counterpart: runs the whole ladder unattended on the demo node, dropping the page cache before each model and sampling memory beside it. Produced the 16 OCPU / 96 GB table in the plan's §6. |
| `docker-compose.yml` | 3b, 3c | Open WebUI (the chat interface) and Caddy (HTTPS front door), both on the host network. |
| `Caddyfile` | 3c | Two lines: your hostname, proxy to the UI. |
| `.env.example` | 3c | Copy to `.env`; holds your `sslip.io` hostname and the signup switch. |
| `client.py` | 4 | Ten lines that ask the node a question from a laptop or a Raspberry Pi. |
| `cost.py` | Plan B §1, §6; Plan C §4 | Hourly, monthly, and days-the-credit-lasts for any Ampere size or the A10 GPU, with the free allowance you assume; `cost.py planc` prints the no-Oracle pieces. Standard library only. |

Ollama itself is installed natively (plan, Phase 1), not from this folder.

**Redaction note for screenshots:** the `sslip.io` hostname *is* your IP address with
dashes. Blur it wherever it appears — address bar, `.env`, Caddy logs, certificate pane —
exactly as you would a raw address. `.env` is git-ignored for the same reason.
