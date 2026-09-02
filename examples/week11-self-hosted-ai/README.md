# Week 11 — self-hosted AI kit (experimental)

**Status: being proven on the demo node.** This folder is the kit described in
[`docs/self-hosted-ai-kit.md`](../../docs/self-hosted-ai-kit.md); read the plan first.
It becomes the Week 11 example once the numbers in the plan's results table are measured
and the student guide is written from a run that worked.

| File | Plan phase | What it is |
|---|---|---|
| `bench.py` | 2 | Benchmarks models on the node's Ollama and prints the results-table row. Standard library only. |
| `docker-compose.yml` | 3b, 3c | Open WebUI (the chat interface) and Caddy (HTTPS front door), both on the host network. |
| `Caddyfile` | 3c | Two lines: your hostname, proxy to the UI. |
| `.env.example` | 3c | Copy to `.env`; holds your `sslip.io` hostname and the signup switch. |
| `client.py` | 4 | Ten lines that ask the node a question from a laptop or a Raspberry Pi. |
| `cost.py` | Plan B §1, §6 | Hourly, monthly, and days-the-credit-lasts for any Ampere size or the A10 GPU, with the free allowance you assume. Standard library only. |

Ollama itself is installed natively (plan, Phase 1), not from this folder.

**Redaction note for screenshots:** the `sslip.io` hostname *is* your IP address with
dashes. Blur it wherever it appears — address bar, `.env`, Caddy logs, certificate pane —
exactly as you would a raw address. `.env` is git-ignored for the same reason.
