# PocketPedia: An Offline Wikipedia Agent for the Nokia N810
**Co-authored by keiiwia and Claude Opus 5.5**

- **GitHub**: [@keiiwia](https://github.com/keiiwia)
- **Repo**: https://github.com/keiiwia/sld-local
- **Device**: Nokia N810
- **Model(s)**: Anthropic Claude + Qwen
<!-- - **Status**: concept → proposal → prototype → working → released -->

## Overview
PocketPedia turns a 2008 Nokia N810 Internet Tablet, a device built to *browse* the
internet, into a self-contained knowledge tool that answers questions *without* it.
The device will store a compressed, indexed subset of Wikipedia and run a lightweight
local agent that retrieves relevant articles and returns concise answers entirely offline.

## Goals
- Download and process Wikipedia data from [Wikimedia Dumps](https://dumps.wikimedia.org/)
  (likely Simple English Wikipedia or a curated subset, to fit device storage)
- Build a compact full-text search index that runs on the N810's ARM11 CPU and 128 MB RAM
- Implement a retrieval-based Q&A agent: search → rank → summarize
- Experiment with tiny on-device language models (e.g., llama2.c-style models) for
  summarization, with an extractive (no-model) fallback
- Benchmark against a larger model (e.g., Qwen via Ollama on a laptop) to measure the
  tradeoff between answer quality and true offline independence

## Device
- **Hardware:** Nokia N810 (TI OMAP2420, 400 MHz ARM11, 128 MB RAM, miniSD storage)
- **OS:** Maemo Linux (OS2008), possibly Mer/postmarketOS if needed

## Approach
1. Process the Wikipedia dump on a desktop: strip markup, compress, and build the index
2. Cross-compile search and inference tools for ARMv6
3. Deploy to the N810's storage card and build a simple query interface
4. Iterate with the AI co-developer, documenting model choices, context management,
   and drift throughout the process

## Ethics & Policy Questions
- **Licensing:** Wikipedia content is CC BY-SA. How should answers attribute sources?
- **Accuracy:** How do we flag when a tiny model hallucinates or misrepresents an article?
- **Access:** What does offline knowledge mean for communities with limited connectivity?
- **Snapshot bias:** An offline copy freezes knowledge in time. How do we communicate that?

## Status
🟡 Concept / Proposal