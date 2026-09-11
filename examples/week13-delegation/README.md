# Week 13 — the free node as a working tool

**How to run it:** [`docs/coding-on-your-node.md`](../../docs/coding-on-your-node.md),
Part 4. **Where the numbers come from:**
[`dossiers/node-harness.md`](../../dossiers/node-harness.md) (what the node is good for),
[`dossiers/node-delegation.md`](../../dossiers/node-delegation.md) (the delegation
pipeline and why the test is the gate), and
[`dossiers/node-delegation-in-anger.md`](../../dossiers/node-delegation-in-anger.md) (the
same tool against a 3,368-line file in a repository someone cares about, with a
paid-model control). Raw traces and diffs from that run are in `exp/in-anger/`.

Your paid model is expensive and your node is free. Let the paid model decide *what* to
do and judge the result; let the node do the typing. This directory is the tool that
does that, plus every measurement used to justify a decision inside it.

## The tool

```bash
# from your laptop, with the tunnel up:
ssh -f -N -L 11434:127.0.0.1:11434 mynode

python3 delegate.py --test "python3 -m pytest tests/test_parse.py::test_missing_length" \
                    "make parse_header() tolerate a missing Content-Length"
```

`--test` is required, and **you** write it — that is the whole design. A free model
asked to review its own work endorsed 1 in 5 broken diffs and did so *stably*, agreeing
with itself five times out of five. The test caught every one, deterministically, for
nothing. So the test is the gate and the review is a footnote.

It refuses to start if the test already passes, if the tree is dirty, or if you are not
in a git repo. It resets between retries and feeds the failing test output into the next
attempt. It never edits the test, and says so loudly if the model tried. Exit codes:
`0` pass, `1` fail, `2` tampered, `3` refused.

Flags worth knowing: the code's default `--model` is still `qwen3-coder:30b-a3b-q4_K_M`;
pass `--model qwen3.5:4b`, which is the executor every measurement recommends — not
because it is the strongest, but because at 3.4 GB it leaves room for the rest of your
harness, and it is *faster* than the 18 GB model on anything with a long file in it.
`--review-model` is off by default; it costs a model swap and buys little.

## The measurements

| File | Question |
|---|---|
| `exp/prefill.py` | How fast does the node read? (~17–24 tok/s — the number that governs everything) |
| `exp/ctx_ram.py` | What does a bigger context window cost in RAM? |
| `exp/mcp_vs_gh.py` | Real GitHub MCP server vs `gh` through bash, with the window as a variable |
| `exp/concurrency.py` | **A benchmark that produced a confident wrong answer.** Kept deliberately. |
| `exp/concurrency2.py` | The corrected version |
| `exp/review_variance.py` | Is a reviewer's verdict stable? (yes — stably wrong) |
| `exp/prompt_ab.py` | Did a word in the system prompt decide whether a bug was caught? |
| `exp/whitespace.py` | Three ways of showing the same diff to a reviewer |
| `exp/summary.py` | Regenerates every table in the findings docs from the raw JSON |
| `exp/test_retry.py` | Unit-tests the retry machinery with a stubbed model (it never fired in a real run) |
| `exp/test_tamper.py` | Tamper detection, both directions — it must fire on a rewritten test and stay quiet on a correct fix |
| `deleg.py` | Runs a whole task set end to end and scores it |
| `negatives.py` | Writes plausible-but-wrong diffs, so the reviewer is actually tested |

Raw results are the `exp/*.json` files. The docs never hand-transcribe them —
`python3 exp/summary.py --inject` rewrites the tables from the JSON.

## The task sets

`tasks/` — seven ordinary jobs you would delegate, in Python, C and shell: an
off-by-one, input validation, an empty-list case, a behaviour-preserving refactor, a
function from prose, a ring-buffer bounds bug, and shell word-splitting on filenames
with spaces.

`hard/` and `hard2/` — two attempts at finding where the node stops: a multi-file
signature change, a regression trap, a complexity fix, a 302-line file whose bug sits
past the read tool's truncation, an eight-rule state machine from prose only, a bug
whose cause is two files from its symptom, and a globals-to-instances refactor.

Every task starts red, carries its own test, and the harness — not a model — decides
whether it passed. If you add one, check it fails before you trust it passing.

## Four things to copy into your own project

**Run your benchmark end to end before you believe it.** A microbenchmark here said the
big model was 20× faster. Measured on real tasks it was 1.26×, and on long-file tasks it
was *slower*. The wrong number survived in a commit for an hour.

**Print the prompt next to the score.** Changing "the diff" to "the change" in a
reviewer's system prompt took one model from 9/20 to 15/20 on the same diffs, with no
extra false vetoes. A score without its prompt is not a measurement of a model. When a
reviewer misses things, reword before reaching for a bigger model.

**Check your test against a reference solution before you delegate.** The only task
failure in the whole exercise was a two-word contradiction between a spec and its own
test. It made the task 6-13x more expensive and unsolvable for the smaller model, and
from the outside it looked exactly like a capability ceiling. Five lines of reference
implementation would have caught it in seconds.

**Run the thing end to end before you believe it works.** `delegate.py` passed its
guard-rail tests and nine retry unit tests while carrying a bug that reported every
correct fix as test tampering — because `logparse.py` is a substring of
`tests/test_logparse.py`. Only a real run found it.
