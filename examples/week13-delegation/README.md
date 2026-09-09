# Week 13 — delegating grunt work to the node (experimental)

**Status: measured on the demo node, not yet a student guide.** The findings, including
every number below, are in [`docs/node-delegation.md`](../../docs/node-delegation.md).

The idea: your paid model is expensive and your node is free. Let the paid model decide
*what* to do and judge the result; let the node do the typing. This kit measures whether
that is safe, and what it saves.

| File | What it is |
|---|---|
| `probe.py` | Which models can **execute** (parseable tool calls) and which can **review** (strict JSON)? Different jobs, different answers. |
| `deleg.py` | Runs the pipeline end to end on the task set, scores it against each task's real test. |
| `negatives.py` | Writes five plausible-but-wrong diffs and verifies they genuinely fail — without these, the reviewer is untested. |
| `review.py` | A batched peer-review pass over diffs an executor already produced. |
| `analyse.py` | Scores reviewers against ground truth and prices the pipeline. |
| `tasks/` | Five grunt tasks, each with a spec and a test that starts red. |

## Running it

Ollama listens on the node's `127.0.0.1:11434`. On the node, that is all you need; from
your laptop, bring it over the tunnel you already know:

```bash
ssh -f -N -L 11434:127.0.0.1:11434 mynode
```

```bash
python3 probe.py                                             # capability map, ~10 min
python3 deleg.py --exec-model qwen3-coder:30b-a3b-q4_K_M \
                 --review-model none --out results-30b.json  # execute all five, ~8 min
python3 negatives.py                                         # add the poisoned diffs
python3 review.py reviewset.json qwen2.5-coder:7b reviewed-7b.json
python3 analyse.py
```

Run the executions and the reviews as separate passes, in that order. The node has 23 GB
and no swap, so an 18 GB executor and a separate reviewer cannot both stay resident —
interleaving them costs an 18 GB reload per task instead of one for the whole run.

## What to expect

Five tasks execute correctly in about 90 seconds each. Then the part worth your
attention:

```
refactor-BAD     FAIL   endorse X     endorse X     endorse X
```

Both free reviewers endorse a diff that deduplicates the code exactly as asked and
silently turns `"USER: Ada"` into `"USER:Ada"`. **The peer-review stage is the weakest
part of the pipeline, not the safety net** — which is why the test belongs on the paid
model's side of the line. See §3–4 of the findings.

## Two warnings

`bash` runs whatever the model asks, with no permission prompt — inherited from
[`week12-node-agent`](../week12-node-agent/). Scratch clones only, until you have
watched it work.

And the harness checks whether the executor edited the test file, because a passing test
proves nothing if the model rewrote the assertions. Yours should too.
