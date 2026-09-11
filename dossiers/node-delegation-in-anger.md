# Delegation against a codebase somebody cares about

**Week 13 follow-up · PSAM 5600 B, Fall 2026**

> **Dossier.** This is a development record, kept for the instructor and the models developing the course, with its mistakes and corrections left in place. The student guide distilled from it is [`docs/coding-on-your-node.md`](../docs/coding-on-your-node.md); [`README.md`](README.md) says which of its claims still stand.

> *"In anger" is a British idiom meaning "on real work, for real stakes" — as opposed to
> in testing or rehearsal. It comes from military usage: a weapon *fired in anger* was
> fired in actual combat rather than on the practice range. Nobody is cross. Everything
> before this document was measured on fixtures written for the purpose; this is the
> first time the toolkit was pointed at a real job in somebody else's repository.*

<!--
STATUS: one real task, run 2026-09-09 against mercurious/etk at 9387089. Not yet a
student guide. Raw traces, diffs and usage JSON: examples/week13-delegation/exp/in-anger/.
-->

Everything in [`node-harness.md`](node-harness.md) was measured on fixtures written for
the purpose. Fourteen of them, in three languages, and both executors passed all
fourteen — which is exactly the result you should distrust, because the person who wrote
the tasks also wrote the tests.

So: one real task, on a real repository, chosen by its author.

> **Add a `quick-update` mode to `etk/install.sh` so it only pushes new/changed files
> and skips every other step.**

[ETK](https://github.com/mercurious/etk) is the Week 5 case study — a kernel, driver and
emulator kit for a handheld. `install.sh` is **3,368 lines, ~46,000 tokens**: 5.6× the
node's entire context window, and the file that writes a device the manual says "has
already been frankenbooted once".

## 1. The first thing a real repo did was invalidate the method

`delegate.py` requires an executable acceptance test, because
[`node-delegation.md`](node-delegation.md) §3 measured that a free model reviewing a diff
endorses 1 in 5 broken changes while a test catches all of them. That rule met ETK's
`CLAUDE.md`:

> **never run install/forge/publish "to check"** … `--dry-run`/`--status` are NOT
> exemptions … the rig can be bricked.

**You cannot write an executable acceptance test for a file you are forbidden to
execute.** The toolkit's central safety mechanism does not apply to the exact class of
file where the stakes are highest.

What replaced it was a *static* test: `bash -n`; evaluation of the argument-parsing
fragment in isolation (audited first for `ssh`/`rsync`/`rm`); and an `if`/`fi` depth
walker asserting that STEP 2's vault pull is inside a `QUICK_UPDATE` guard, that STEP 3's
pushes are not, and that a guarded `exit` sits between them. Ten checks. Weaker than
running the thing, and stronger than reading the diff.

**MEASURE[static-gates]:** how much does a static gate actually catch? §4 below is one
data point and it is not flattering.

Before delegating, the test was validated against a reference implementation — the
discipline `node-harness.md` §5.2 earned the hard way — and reverted.

## 2. The first run failed, and the harness was at fault

| | run 1 | run 2 (harness fixed) |
|---|---|---|
| result | **FAIL** — 2 of 4 requirements | **PASS** — 4 of 4 |
| attempts | 2, both exhausted | 1 |
| steps | 21 | 19 |
| wall clock | 1,255 s | 1,269 s |
| context at final step | **8,172 / 8,192** | 8,115, compacted twice |

Run 1 wrote two correct lines and stopped. The trace says why: context climbed
monotonically to within twenty tokens of the ceiling, and the model then announced it was
finished with half the task untouched — the silent-overflow-then-confident-answer failure
of `node-harness.md` §1.2, in production, on a real file.

The cause was mine. Every `grep` and `sed` result stayed in the conversation forever, so
46,000 tokens of file were dredged through an 8,192-token window until nothing was left.
Two changes to `delegate.py`:

- **Context compaction** — elide the oldest tool results once the conversation passes
  `--context-limit` (default 6,500, deliberately below the node's window so overflow is
  never reached). A grep from eleven steps ago has no value; the task does.
- **A done-check** — when the model says it has finished, run the test *inside the same
  attempt* and hand back the failure if it has not. Previously "done" was believed,
  burning a whole attempt and discarding correct work. Multi-part tasks could not
  succeed.

Same model, same task, same test, same cost — opposite outcome. **The conclusion "the
free node can only manage simple tasks" would have been wrong, and it was the conclusion
the first run supported.** It made four coordinated edits across a file 5.6× larger than
anything it can read, navigating entirely by `grep`.

## 3. The diff, reviewed

Control flow correct, placement correct, idiomatic, minimal — and three defects, none of
which any test in this repo would catch:

1. **A 123-line conditional, unindented.** `install.sh` indents its other large blocks
   (the 83-line one at ~1457). Syntactically fine; a review hazard in a file that can
   brick hardware.
2. **A misleading exit message** — "(vault push skipped)" when the exit actually skips
   eight subsystems including the Sentry restart and the custom kernel.
3. **A broken invariant, 600 lines from the edit.** The `EXIT` trap fires a STOPPED
   verdict to the handheld whenever `ETK_TOAST_FIRED` is still 0. Its own comment reads:
   *"Verified there is no legitimate exit-0 path between the trap arm and the COMPLETE
   block."* The new `exit 0` is the first such path. **A successful quick-update would
   have told the operator's device that the install died** — on a project whose charter
   is "every loop ends at a SURFACE".

Defect 3 is the one worth the whole exercise. It is invisible to the test, invisible in
the diff, and requires reading a comment nowhere near the change.

Two notes on my own review, because they matter more than the verdict. I flagged a fourth
defect — "TUI left mid-step" — that was not real; `tui_step_start 1` and `tui_step_done 1`
are both inside the guard and balanced. Checking that non-defect is what led to defect 3.
And my *first* fix was wrong: it matched the first bare `fi` after the guard rather than
the balanced one, mislabelled a nested `fi`, and indented 11 of 122 lines. **`bash -n`
passed and all ten static checks passed on that broken fix.** The same gate that green-lit
the node's diff green-lit mine.

## 4. The control: the paid model made the same mistakes

Same file, same prompt, same test, same pristine starting state. Sonnet 5 in Claude Code,
with the whole file inside a 1M-token context — no keyhole.

| | free node (`qwen3.5:4b`) | Sonnet 5 |
|---|---|---|
| result | PASS, 10/10 | PASS, 10/10 |
| wall clock | **1,269 s** | **42 s** |
| steps / turns | 19 | 10 |
| tokens | 107,515 in / 2,216 out | 266,374 cache-read + 23,266 cache-write / 3,923 out |
| cost at list price | **$0** | **$0.187** |

And the diffs are structurally near-identical — same guard placement, same exit position:

| defect | free node | Sonnet 5 |
|---|---|---|
| 123-line guard unindented | yes (0/122 indented) | yes (72/122 unindented) |
| exit message under-states what is skipped | yes | partly — names two of eight |
| **`ETK_TOAST_FIRED` invariant broken** | **yes** | **yes** |

Sonnet used the file's `say` helper and colour variables where the node used bare `echo`.
That is the entire quality difference.

**With thirty times the speed and a hundred times the context, the paid model missed the
same trap interaction.** Both diffs needed the same human review pass. On this task the
paid model bought speed, not correctness.

## 5. What the free node actually saves

**$0.187 per task, for twenty extra minutes.** That is **about $0.55 per hour of
patience** — below any minimum wage, and it is the honest headline.

List price is the wrong frame for anyone on a subscription, though: the marginal cost of
that Sonnet run was zero, and what it really consumed was *rate-limit headroom*. So the
node's value is not dollars. It is:

- **Metered credits.** A student spending a GitHub Education allowance is spending real
  units, and $0.19 a task is real to them.
- **Headroom.** Offloading grunt work near a cap keeps the paid model for judgement.
- **Sovereignty.** No account, no quota, no network dependency — a course value, and the
  only one of the three that does not evaporate when prices change.

What it does not buy is quality, because on this evidence quality did not differ.

## 6. The conclusion that survives

The pipeline's value was never the executor. Both executors wrote the same diff with the
same critical omission. **The value is the test and the human review**, which caught the
trap bug regardless of which model wrote the code — and the static gate, which caught
nothing, let a broken fix of mine through too.

Which reframes the trade this course is actually teaching. The question is not "is the
small model good enough?" — on everything measured here, it was. It is **"what does the
review cost, and who is doing it?"** Reviewing this 9-line diff properly took longer than
either model took to write it. That cost is identical whichever model you delegate to,
and it is the cost nobody prices.

## 7. Honest limits

- **One task, one repository, one language.** A shell installer is not a sample.
- **The static gate is weak and was measured to be weak** (§3): it passed a fix that was
  structurally wrong. Do not read "10/10 checks pass" as "correct".
- **The comparison is not harness-controlled.** Sonnet ran inside Claude Code's own agent
  loop with its own tools; `delegate.py` cannot call it without an API key. This measures
  two *paths*, not two models.
- **One run each.** No repeats, so the 30× speed ratio has no error bars.
- **The $0.187 is list price for one task shape.** Do not extrapolate to a semester
  without measuring your own.
- **Nothing here was deployed.** `install.sh` was never executed, per ETK's own rule; the
  Sonnet run was sandboxed with `ssh`/`scp`/`rsync` stubs, which logged zero calls.
