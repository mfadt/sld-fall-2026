# Coding with the model on your free node

**Weeks 12–13 · PSAM 5600 B, Fall 2026**

By the end of Week 11 your free Oracle node runs a language model. This guide is what
you do with it next: give that model a coding tool, so it can read files, run tests and
edit code instead of answering in a chat window.

There are three ways to do that in this course, and **one setting on the node decides
which of them will work**. Every number below was measured on the demo node, the same
4-core, 24 GB, no-GPU machine you built in Week 3. The measurements, the dead ends and
the corrections live in [`dossiers/`](../dossiers/); this page is the short version.

---

## The whole guide on one screen

- [ ] **A working node.** Ollama is installed and a model answers (Week 11).
  *Done when* `ssh mynode ollama list` prints at least one model.
  → [Before you start](#before-you-start)
- [ ] **Know your profile.** The node runs a *chat* profile or a *coder* profile, never
  both. *Done when* you have read one number off the node and know which you have.
  → [Part 1](#part-1--one-setting-decides-everything)
- [ ] **Add swap, once.** Without it, a model that runs short of memory is killed and the
  warm-up is lost. *Done when* `swapon --show` on the node lists `/swapfile`.
  → [Step 1.3](#step-13--add-swap-once-whichever-profile-you-run)
- [ ] **Pick a route.** A ready-made coder tool on the node (A), the class assistant on
  your laptop (B), or delegating a task with a test (C).
  *Done when* you have read the table and chosen.
  → [Which route](#which-route)
- [ ] **Run it once on something you would not mind losing.** Every route here runs
  commands the model chooses, with no confirmation prompt.
  *Done when* you have watched a whole run finish in a scratch copy of a repo.
  → [Part 2](#part-2--route-a-a-ready-made-coder-tool-on-the-node) ·
  [Part 3](#part-3--route-b-the-class-assistant-on-your-laptop) ·
  [Part 4](#part-4--route-c-delegate-a-task-with-a-test)
- [ ] **Know the five facts.** Slow to read, silent when it overflows, one thing at a
  time, cold every morning, and bigger is not faster.
  *Done when* you can say which one bit you last.
  → [Part 5](#part-5--five-facts-about-your-node)

---

## Before you start

You need the node from Week 3 with the model setup from Week 11: Ollama installed as a
service, listening only on the node's own `127.0.0.1:11434`, and `ssh mynode` landing
you on it without typing an address. Check both from your laptop:

```bash
ssh mynode ollama list
```

**You know this worked when…** a table of model names prints, one per line. If it says
`command not found`, go back to the Week 11 runbook, Phase 1.

Routes B and C also need the class repo on your laptop, and route A needs it on the
node. Clone it wherever it is missing:

```bash
git clone https://github.com/mfadt/sld-fall-2026.git
```

## Which route

| Route | What it is | Runs on | Node profile | Use it for |
|---|---|---|---|---|
| **A. A ready-made coder tool** | OpenCode, driven by `gemma4:e4b`, started with `ollama launch` | the node, over SSH | **coder** | Working in a session: a chat that can open, edit and run your files |
| **B. The class assistant** | `nodeagent.py`, 195 lines, four tools, `qwen3.5:4b` | your laptop, through a tunnel | **chat** | Watching an agent work one step at a time, with what every step cost |
| **C. Delegating a task** | `delegate.py`: you write a test, the node makes it pass | your laptop, through a tunnel | **chat** | Handing grunt work to the node while your paid model keeps the judgement |

If you are not sure, start with **B**. It is the smallest, it prints everything it does,
and it runs on the profile your node already has.

---

## Part 1 — One setting decides everything

Ollama reads its settings from one file on the node, and one of those settings,
`OLLAMA_CONTEXT_LENGTH`, is the size of the model's working memory in tokens. It applies
to every model the service loads. A big window with a big model does not fit in 24 GB,
and the node does not warn you: it kills the model, restarts it, and the next question
waits five minutes for a reload.

So the node has two profiles, and it runs **one at a time**:

| | Chat profile | Coder profile |
|---|---|---|
| Context window | 8,192 tokens | 65,536 tokens |
| Loaded model stays for | 30 minutes | until the service restarts |
| Memory tricks | none | compressed cache, flash attention |
| Swap | 16 GB, from Step 1.3 | 16 GB, from Step 1.3 (`apply` adds it if missing) |
| Model it was measured with | the Week 11 ladder; `qwen3.5:4b` for agents | `gemma4:e4b` only |
| Set by | the block in Step 1.2 | `examples/coder-tools/coder-node.sh apply` |
| Routes | B, C | A |

### Step 1.1 — Read which one you have

On the node:

```bash
systemctl cat ollama --no-pager | grep CONTEXT
```

**You know this worked when…** one line prints, ending in `8192` (chat) or `65536`
(coder). No line at all means an older setup; the chat block in Step 1.2 adds it.

### Step 1.2 — Switching, and the one sharp edge

To the coder profile, on the node, from your clone of the class repo:

```bash
sudo ./examples/coder-tools/coder-node.sh apply
```

```bash
./examples/coder-tools/coder-node.sh verify
```

**You know this worked when…** `verify` prints `ok` beside every setting and `swap
present`. It backs up the previous settings file next to itself before writing, and it
creates the swapfile from Step 1.3 if you have not already.

Back to the chat profile, on the node. This writes the settings file and restarts the
service:

```bash
sudo tee /etc/systemd/system/ollama.service.d/override.conf >/dev/null <<'EOF'
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_KEEP_ALIVE=30m"
Environment="OLLAMA_CONTEXT_LENGTH=8192"
EOF
sudo systemctl daemon-reload && sudo systemctl restart ollama
```

Read it: listen on the node's own address only, one request at a time, one model in
memory at a time, keep a loaded model for half an hour, and an 8,192-token window. Swap
is not part of either profile; it stays, and you want it to (Step 1.3).

```bash
systemctl cat ollama --no-pager | grep CONTEXT
```

**You know this worked when…** the line ends in `8192`, and `ollama ps` a minute later
shows either nothing or a model you asked for.

### Step 1.3 — Add swap, once, whichever profile you run

Your node has no swap. The Week 11 runbook left it that way on purpose: while you were
measuring which models fit, a model that did not fit was killed by the kernel in seconds,
which is a fast, honest answer. Now you are about to leave a model loaded for hours with
a tool talking to it, and a kill is the worst thing that can happen: the model unloads,
the tool's warmed-up prompt goes with it, and the next turn pays the whole cold start
again. On the demo node that was happening about four times an hour until the coder
profile was worked out, and swap was the first of its three settings; see
[`node-harness.md`](../dossiers/node-harness.md) §2.1 for the order and why it matters.

Swap does not make a model fit. It turns "killed" into "slow for a moment", and the
measured amount it actually gets used is close to nothing. Check first:

```bash
swapon --show
```

**You know this worked when…** it prints a line for `/swapfile`, in which case skip the
rest of this step. If it prints nothing, add 16 GB, on the node, once:

```bash
sudo fallocate -l 16G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
echo 'vm.swappiness=10' | sudo tee /etc/sysctl.d/99-ollama-memory.conf
sudo sysctl --load=/etc/sysctl.d/99-ollama-memory.conf
```

Read it: reserve 16 GB of the 140 GB disk as one file only root can read, format it as
swap, turn it on now, make it come back after a reboot, and tell the kernel to touch it
only when memory is nearly gone (`swappiness=10`), so it is a safety net and not a
slower kind of RAM. The `grep` guard means running the block twice does no harm.

```bash
swapon --show && free -h
```

**You know this worked when…** `swapon --show` lists `/swapfile` at `16G`, and the
`Swap:` line of `free -h` shows `16Gi` total with `0B` or a few megabytes used. It stays
near zero in normal use; if `used` climbs into gigabytes, the model you loaded does not
fit and you are running on the disk (fact 5: go smaller).

`coder-node.sh apply` runs this same block before it touches the service, so if you have
already applied the coder profile you have swap. The chat profile does not add it, and
Routes B and C run on the chat profile, which is why this is its own step.

> ### ⚠️ Drop the window before you load a bigger model
> The window is service-wide. Loading a 26B-class model, or the 18 GB
> `qwen3-coder:30b`, while the coder profile's 65,536 is still set asks for more memory
> than the node has, and takes the node down. **Switch the profile first, then change
> the model.**

---

## Part 2 — Route A: a ready-made coder tool on the node

`ollama launch` on the node lists eighteen coding tools it can install and point at
your model. Three have been measured here, and they differ by one number: how much
prompt each sends before you type anything. The node reads about 15 tokens a second,
so that number *is* the first turn.

| Tool | Prompt it sends first | First turn | Every turn after |
|---|---|---|---|
| **OpenCode** | ~6,700 tokens | about 6 minutes | 2–3 seconds |
| Hermes | ~12,600 tokens | about 15 minutes | 4 seconds |
| Claude Code | ~19,800 tokens | about 30 minutes | 3–4 seconds |

Use **OpenCode**. The others work, and cost a longer wait once per session. Claude
Code also needs configuration that `ollama launch` does not give it; step 2.4 has it.
Hermes needs one line of its own if you point it at a model that does not do thinking,
which the coder-named models do not; step 2.5.

### Step 2.1 — Warm the node

On the node, with the coder profile applied (Part 1):

```bash
./examples/coder-tools/coder-node.sh warm
```

What it does: loads `gemma4:e4b` into memory and prints how long that took, then
tells you how to warm the tool itself. Loading the model is the cheap part.

**You know this worked when…** it prints `model resident after …s` and `ollama ps` below
it lists `gemma4:e4b`.

### Step 2.2 — One throwaway turn

```bash
ollama launch opencode -- run "hi"
```

This is the six-minute turn. Expect to see one or two errors with `500` in them before
the answer: the tool's own timeout is shorter than the node's first read, so the tool
gives up, retries, and **resumes where it left off**. It is not broken. Leave it alone.

**You know this worked when…** a reply arrives, and running the same command again
answers in a few seconds.

### Step 2.3 — Work

```bash
cd ~/your-project && ollama launch opencode
```

Turns land in two to three seconds now. The tool is a chat that can read, edit and run
files in the directory you started it from, so start it in a scratch copy until you have
watched it work.

**Your node goes cold on its own.** Ubuntu installs security updates overnight and
restarts Ollama to do it, which unloads the model. Run step 2.1 and 2.2 again each
morning, or before class.

### Step 2.4 — If you want Claude Code anyway: `claude-local`

Claude Code is the tool this course's paid track already uses, so it is tempting to
point it at the node. It works, and it is the slowest of the three by a wide margin: its
first turn costs about 30 minutes because it sends ~19,800 tokens before you type. Read
the table at the top of Part 2 before you decide. If you still want it, it needs three
things the other tools do not, and none of them is in the coder profile.

**Why plain `claude` fails.** OpenCode is configured by `ollama launch`, and the tunings
in Part 1 are all it needs; Hermes is configured there too and needs one line more of its
own (step 2.5). Claude Code is configured by *environment variables, per run*.
`ollama launch claude` sets them for that one run and nothing else.
Run `claude --model gemma4:e4b` on its own and there is no `ANTHROPIC_BASE_URL`, so the
request goes to Anthropic, which has no model by that name:

```
There's an issue with the selected model (gemma4:e4b). It may not exist or you may not have access to it.
```

**Why the coder profile is not enough either.** Even with the address set, Claude Code
does not know what `gemma4:e4b` is. It prints a warning that it will assume a 200,000-token
window, then keeps going. The node serves 65,536 in the coder profile, and 8,192 in the
chat profile, and Claude Code's opening prompt alone is ~19,800 tokens. On the chat
profile that prompt overflows silently (fact 2), the model never sees your question, and
it answers with a cheerful summary of the tools it just read about instead. So the window
has to be told to Claude Code explicitly, and it has to be the number the node is
actually serving.

**The fix is one shell function and two picker rows, and both are in the class repo.**
On the node, from your clone:

```bash
source ./examples/coder-tools/claude-local.sh
./examples/coder-tools/claude-local.sh setup
```

The first line defines `claude-local` in your shell. Its whole job is this:

```bash
claude-local() {
  local model="${1:-gemma4:e4b}"
  [ $# -gt 0 ] && shift
  ANTHROPIC_BASE_URL=http://127.0.0.1:11434 \
  ANTHROPIC_AUTH_TOKEN=ollama \
  CLAUDE_CODE_MAX_CONTEXT_TOKENS="$(ollama window, read from the service)" \
  claude --model "$model" "$@"
}
```

Read it: point Claude Code at the node's own address, hand it a token (Ollama ignores
the value, but Claude Code refuses to start without one), tell it the window Ollama is
actually serving, and pass everything else through. The script reads that window off
the `ollama` service so it follows whichever profile you applied in Part 1, and it warns
you if the window is too small for Claude Code's opening prompt. Plain `claude` is
untouched and still uses your paid login. To have `claude-local` in every shell:

```bash
echo 'source ~/sld-fall-2026/examples/coder-tools/claude-local.sh' >> ~/.bashrc
```

The `setup` line adds two rows to `~/.claude/settings.json` (it backs the file up first,
and running it twice adds nothing). They tell Claude Code to treat the node's models like
one it knows, which is what silences the catalog warning:

```json
"modelPicker": {
  "options": [
    { "model": "gemma4:e4b", "label": "Gemma 4 E4B (node)", "behavesAs": "claude-sonnet-5" }
  ]
}
```

```bash
claude-local gemma4:e4b -p "Reply with exactly the words: hello from the node"
```

**You know this worked when…** after the long first turn, the reply is those exact
words. One line about *claude.ai connectors are disabled* is expected: it prints every
time an `ANTHROPIC_` token is set, and it is harmless here. If instead the model
describes its tools and asks what you would like to do, it never saw your prompt: your
window is smaller than its opening prompt, and Part 1 is where to fix that.

Then work as in step 2.3, with `claude-local` in place of `ollama launch opencode`. If
you switch profiles, change `CLAUDE_LOCAL_CTX` to match, or Claude Code will be wrong
about the window again, in one direction or the other.

**Stay on `gemma4:e4b`.** The 18 GB `qwen3-coder:30b` is the better coder on paper, and
it does work under `claude-local`: asked to list the repo with a tool and then describe
the project, it ran the tool and wrote an accurate two-sentence description. It also
took the node an hour to get there, measured 2026-09-12 at a 32,768-token window:

| Model under `claude-local` | Resident | Prompt read | Cold start to first answer | Turn that adds a tool result |
|---|---|---|---|---|
| `gemma4:e4b` | 9.6 GB | ~15 tok/s | about 30 minutes | 3–4 seconds |
| `qwen3-coder:30b-a3b-q4_K_M` | 22 GB of 23 | ~8.5 tok/s | about 60 minutes | about 6 minutes |

The gap is fact 5 again. The big model fills memory to the last gigabyte, reads at half
the speed, and every tool result Claude Code appends is hundreds of tokens it has to
read again before answering, so the warm turns never get fast. Swap kept it alive where
the day before it would have been killed (Step 1.3); it did not make it quick. If you
want the 30B model, use it through Route B or C, where a turn carries a few hundred
tokens instead of twenty thousand.

### Step 2.5 — If you use Hermes: one line for a model that does not think

Hermes is the middle row of the table at the top of Part 2, and `ollama launch` does
wire it up. One thing it does not set is the *reasoning level*. If you have ever picked
one in `hermes setup` or `hermes model`, it is written into `~/.hermes/config.yaml` as
`agent.reasoning_effort`, and Hermes then sends it on every request. Ollama refuses it
for any model that does not do thinking, and the turn dies before it starts:

```
HTTP 400: "qwen3-coder:30b-a3b-q4_K_M" does not support thinking
```

Waiting does not help; this one is not the slow first turn (fact 1), it is a refusal.

**Which of your models this hits.** Ollama publishes the answer per model:

```bash
ollama show gemma4:e4b
```

Read the **Capabilities** block. `thinking` in that list means Hermes' setting is safe.
No `thinking` means it is not. Measured on the demo node, 2026-09-13: `gemma4:e4b`,
`gemma4:26b` and every `qwen3`/`qwen3.5` list `thinking`; **`qwen3-coder:30b-a3b-q4_K_M`,
`qwen2.5-coder:7b` and `qwen2` do not** — which is to say, the coder-named models, the
ones you would reach for here.

**The fix is one block in `~/.hermes/config.yaml`**, naming each model that has no
`thinking`:

```yaml
agent:
  reasoning_effort: medium
  reasoning_overrides:
    "qwen3-coder:30b-a3b-q4_K_M": none
    "qwen2.5-coder:7b": none
```

`reasoning_overrides` is per model and beats the `reasoning_effort` above it, so your
thinking models go on thinking and the coder models stop being asked to. Write each name
exactly as `ollama list` prints it, tag and all: `qwen3-coder` on its own matches nothing
and fails silently, leaving you with the same 400. Then one throwaway turn:

```bash
ollama launch hermes -z "Reply with exactly the words: hello from the node"
```

**You know this worked when…** after the long first turn — Hermes sends ~12,600 tokens,
so budget about 15 minutes — the reply is those exact words instead of the 400 above.

---

## Part 3 — Route B: the class assistant on your laptop

`nodeagent.py` is a coding assistant in 195 lines of plain Python. It runs on your
laptop; the model runs on your node. It has four tools, `bash`, `read`, `write` and
`edit`, and it reaches GitHub the way you do, by running `gh` in the shell.

### Step 3.1 — Open the tunnel

Ollama listens only on the node's own address, on purpose. This brings that address to
your laptop:

```bash
ssh -f -N -L 11434:127.0.0.1:11434 mynode
```

Read it: forward my laptop's port 11434 to the node's, in the background (`-f`), with no
shell (`-N`). It prints nothing. Check it:

```bash
curl http://127.0.0.1:11434/api/tags
```

**You know this worked when…** JSON prints naming the node's models.

### Step 3.2 — Run it in a scratch copy

The assistant has **no permission prompt**. It runs whatever command the model chooses.
So clone something you would not mind losing, go there, and give it a job:

```bash
python3 ~/sld-fall-2026/examples/week12-node-agent/nodeagent.py "the test in this directory fails; find the bug, fix it, and prove it passes"
```

Every step prints what it cost:

```
[step 1]   7.4s  in 1022 tok  out 65 tok
  -> bash({"command": "python test_wordcount.py"})
     FAIL: expected 9 words, got 8
```

**You know this worked when…** a later step runs the test again and it passes, and
`git diff` shows the one edit that did it. On the demo node a one-line bug took 7 steps
and about three minutes. Asking about a repo's pull requests takes two steps and about a
minute, and needs `gh auth status` to say you are signed in.

The default model is `qwen3.5:4b`, and that is the right one here: the 18 GB
`qwen3-coder:30b` is faster per step, takes more steps, and leaves no memory for
anything else. Pass `--model` to try another.

---

## Part 4 — Route C: delegate a task with a test

This is the arrangement the course keeps arriving at. Your paid model has judgement and
a metered budget. Your node has no judgement and unlimited patience. So the paid model
decides *what* to do and judges the result, and the node does the typing.

`delegate.py` runs one task on the node and hands back a packet: the diff, whether the
test passed, and what it cost. **The test is the whole design.** A free model asked to
review a diff endorsed one in five broken changes. The test caught all of them, for
nothing. So `--test` is required, the node is never allowed to edit it, and the exit code
is the test's verdict.

### Step 4.1 — Write the test, and watch it fail

Before anything else, you need a command that fails now and will pass when the job is
done, for example one `pytest` test. Run it yourself:

```bash
python3 -m pytest tests/test_parse.py::test_missing_length
```

**You know this worked when…** it fails, for the reason you want fixed. If it passes,
there is nothing to delegate; if it fails for a different reason, fix that first.

Then check the test against your own idea of the answer. A test that disagrees with your
prompt looks *exactly* like a task too hard for the node, and on the demo node such a
contradiction made a simple task six to thirteen times more expensive.

### Step 4.2 — Start clean, then run

The tunnel from step 3.1 must be up, and `git status` in your project must be clean,
because the packet is a diff and it has to be the node's diff alone.

```bash
python3 ~/sld-fall-2026/examples/week13-delegation/delegate.py --model qwen3.5:4b --test "python3 -m pytest tests/test_parse.py::test_missing_length" "make parse_header() tolerate a missing Content-Length"
```

Progress goes to the terminal as `[a1 step 3] …` lines. Expect one to three minutes for
a small task. A task the node cannot finish stops itself after 15 minutes.

### Step 4.3 — Read the verdict

The packet is the last thing printed:

```
=== PASS  python3 -m pytest tests/test_parse.py::test_missing_length
=== 1 attempt(s), <steps> steps, <seconds>s, <tokens> node tokens in / <tokens> out  [qwen3.5:4b]

 parse.py | 4 +++-
 <the diff>
```

| Exit code | Meaning | What to do |
|---|---|---|
| `0` | the test passes and the test file is untouched | read the diff, then commit or discard |
| `1` | the test still fails | read the test output at the bottom; sharpen the task |
| `2` | the node edited the test | discard everything; say in the task what must not change |
| `3` | it refused to start | the message says why: no git, dirty tree, test already passes, tunnel down |

**You know this worked when…** the first line says `PASS` and `git diff` shows a change
you can read and explain.

Read the diff anyway. On one real 3,368-line installer the node's fix passed every
check and still broke a rule written in a comment six hundred lines away. So did the
paid model's fix, in a thirtieth of the time. **Delegation saves money and headroom. It
does not save the review.**

**With your AI assistant**, the prompt that makes this a habit:

> I have a free coding model on my own server and a script, `delegate.py`, that gives it
> one task and one test command, then prints the diff and whether the test passed. I want
> you to write the task sentence and a single failing test for this change: *[describe
> the change]*. Keep the task specific; the model has no judgement to spare. I will run
> it and paste the packet back to you, and you tell me whether to keep the diff.

---

## Part 5 — Five facts about your node

1. **It reads slowly.** About 15 to 24 tokens a second, and everything in front of the
   model is re-read on every turn. Short prompts and few tools are what make it fast.
   Nothing in this guide uses a tool-schema server for that reason: `gh` in the shell
   costs a paragraph, and a set of typed GitHub tools cost more than the window.
2. **Overflow is silent.** Put more in front of it than the window holds and it does
   not fail. It drops the beginning and answers confidently anyway. `delegate.py` trims
   old output before that happens; a chat window does not.
3. **One thing at a time.** One request runs at once and one model is loaded at once.
   Asking for a second model unloads the first, and the big one takes five minutes to
   come back.
4. **It is cold every morning.** Security updates restart the service overnight. The
   first turn of the day pays the whole warm-up.
5. **Bigger is not faster.** On seven real tasks the 18 GB model beat the 3.4 GB one
   by a quarter, using five times the memory. Changing two words in a prompt moved a
   reviewer from 45% to 75% correct. Reword before you reach for a bigger model.

---

## When it goes wrong

| You see | It means | Do |
|---|---|---|
| The tunnel window is blank with no prompt | that is what a tunnel looks like | leave it; check with the `curl` in step 3.1 |
| `delegate: node unreachable` | the tunnel is down | run step 3.1 again |
| `the test already passes` | nothing to delegate | write a test that fails for the reason you want fixed |
| `working tree is not clean` | your own edits would mix into the diff | commit or stash them |
| `[budget] 900s exhausted` | the node could not finish | check that the test agrees with the task before assuming it was too hard |
| Exit code `2` | the node changed the test | discard the diff; forbid it in the task |
| `500` errors on a coder tool's first turn | it timed out and is resuming from cache | wait; the second turn is seconds |
| `ollama ps` prints an empty table for minutes | a model is *loading*, not gone | wait; `sudo dmesg -T \| grep -i oom-kill` shows whether it was killed |
| `dmesg` shows `oom-kill` and `swapon --show` prints nothing | the kernel killed the model; there is no swap to catch it | Step 1.3, then load a model that fits |
| The node stops answering after you changed model | the window and the model do not fit together | Part 1: switch profile first, then model |
| A confident answer about a file that is plainly wrong | the prompt overflowed | shorten what you sent; fact 2 |
| `There's an issue with the selected model (…)` from `claude` | it asked Anthropic for your node's model; no base URL was set | `source examples/coder-tools/claude-local.sh` (step 2.4), or `ollama launch claude` |
| `"gemma4:e4b" isn't described by this version's model catalog` | Claude Code does not know the model and is guessing a 200k window | step 2.4: set `CLAUDE_CODE_MAX_CONTEXT_TOKENS` and the `behavesAs` row |
| Claude Code answers with a tour of its tools instead of your question | its ~19,800-token prompt overflowed the 8,192 chat window | switch to the coder profile (Part 1); step 2.4 |
| `HTTP 400: "<model>" does not support thinking` from Hermes | Hermes is sending a reasoning level to a model that has none | step 2.5: add a `reasoning_overrides` line for that model |

Still stuck? Open a **Help request** issue with the exact text on your screen.

---

## Where the numbers came from

Every figure above was measured on the demo node and is dated in the dossiers, with the
mistakes left in because the mistakes are the lesson:

- [`node-coding-assistant.md`](../dossiers/node-coding-assistant.md) — the class
  assistant, and why it has four tools and no MCP.
- [`node-delegation.md`](../dossiers/node-delegation.md) — why the test moved to your
  side of the line.
- [`node-harness.md`](../dossiers/node-harness.md) — the node measured: reading speed,
  overflow, the two profiles, which model, where it stops.
- [`node-delegation-in-anger.md`](../dossiers/node-delegation-in-anger.md) — one real
  task in a real repo, against a paid-model control.
- [`node-coder-tools.md`](../dossiers/node-coder-tools.md) — OpenCode, Hermes and
  Claude Code on the node, and how each one breaks.

The code is in [`examples/week12-node-agent/`](../examples/week12-node-agent/),
[`examples/week13-delegation/`](../examples/week13-delegation/) and
[`examples/coder-tools/`](../examples/coder-tools/).
