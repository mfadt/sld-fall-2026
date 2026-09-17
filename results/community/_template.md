# Benchmark — @your-github-username

<!-- `examples/week11-self-hosted-ai/student-bench.sh` writes this file for you, filled in.
     Use this template only if you ran bench.py by hand, or the script could not finish.
     Rename the file to your GitHub username: results/community/<username>.md -->

Rungs 1–3 measured with the unmodified `examples/week11-self-hosted-ai/bench.py`.
Thinking off, `--ctx 8192`, one model resident at a time.

## The machine

| | |
|---|---|
| Cores | `nproc` |
| Memory | `free -h`, the total |
| Free disk at run time | `df -h /`, the avail |
| Architecture | `uname -m` |
| OS | the `PRETTY_NAME` in `/etc/os-release` |
| Kernel | `uname -r` |
| Ollama | `ollama --version` |
| Cloud shape | e.g. `VM.Standard.A1.Flex — 4 OCPU, 24 GB`, or "Raspberry Pi 5, 8 GB" |
| Measured (UTC) | `date -u` |

**No hostnames, no IP addresses, no `sslip.io` names** — see the note in
`results/community/README.md`.

## Results

One row per model, exactly as `bench.py` prints it.

| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Notes |
|---|---|---|---|---|---|---|---|
| `qwen3.5:0.8b` | | | | | | | |
| `qwen3.5:4b` | | | | | | | |
| `qwen3.5:9b` | | | | | | | |

A model that would not load or did not finish gets a row saying so. That is a
measurement, not a failure to report.

## What I noticed

Two or three sentences in your own words. Some questions worth answering:

- Which rung would you actually use day to day, and why?
- How long did the long prompt feel — did you wait, or go and do something else?
- Did anything fail, run out of memory, or behave differently from the guide?

A result that contradicts `dossiers/self-hosted-ai-kit.md` §6 is the most valuable kind.
Say so plainly; do not round it towards the published table.
