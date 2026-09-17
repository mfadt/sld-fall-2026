# Self-hosted AI on the free Ampere node — experimental deployment plan

**Week 11 preparation · PSAM 5600 B, Fall 2026**

> **Moved 2026-09-17 from `docs/self-hosted-ai-kit.md`.** This is the development record:
> the plan, the measurements, and the corrections, with section numbers unchanged so that
> every `§` reference elsewhere still lands. The student guide written from it now lives at
> [`docs/self-hosted-ai-kit.md`](../docs/self-hosted-ai-kit.md). The Week 4 survey (10 of
> 15: "understandable but too dense") is why the two were separated.

<!--
STATUS: PLAN, not yet a guide. This document proposes an experiment to run on the demo
node (`profcarroll`) before Week 11, so the Week 11 student guide is written from a
deployment that was actually proven on the free shape, with redacted screenshots, the
way docs/oracle-ampere-node.md was.

Facts to establish by running the experiment are marked inline as:
  MEASURE[...] — a number or behaviour we will not guess; the node tells us.
Every MEASURE marker must be closed (or turned into a documented unknown) before any of
this is rewritten as student-facing steps.

Companion files: examples/week11-self-hosted-ai/ holds the kit itself — the compose
file, the reverse-proxy config, and the benchmark script this plan refers to.
The facts below were re-checked against sources on 2026-09-03 (corrections are marked
inline), and every number marked *measured* was read off the demo node on the date given.
-->

> **Plan B exists.** `docs/self-hosted-ai-kit-plan-b.md` spends the 30-day $300 trial credit on a
> bigger version of this kit, and turns day 25 into a cost lesson. Read §7 of this plan first: the
> free allowance this plan is built on may have been halved, which would make Plan B's day-25
> decision apply to every student's node, not only the ambitious ones.
> **Plan C exists too.** `docs/self-hosted-ai-kit-plan-c.md` uses no Oracle at all: the GitHub
> Student Developer Pack for the assistant and the API, the student's own Pi for the model, a free
> tunnel for the front door, and an €8 arm64 server if they want one always on.

<a id="why-this-experiment"></a>
## Why this experiment

The Week 3 guide made students a promise: *"This node comes back in Week 11, when you
host your own model on it. That is why you took the full 4 OCPU / 24 GB and the large
disk."* The syllabus lists Week 11 as **Workshop: Self-Hosted AI — enable cloud node with
self-hosted model**, Week 12 as **MCP, agentic methods, advanced modalities**, and the
materials note offers *"found hardware plus a self-hosted model on a free cloud node"* as
the budget path for a student who cannot pay for an AI product. `ATTRIBUTION.md` already
shows what the commit trailer looks like for that student:
`Co-Authored-By: Qwen3-Coder (self-hosted) <noreply@localhost>`.

So the question this experiment answers is concrete:

> **What AI can one student reasonably run on the free Oracle Ampere node — a CPU-only
> machine with 4 cores and 24 GB — and is it good enough to use for real work in this
> course?**

And the method is the lesson: **direct an AI assistant to deploy open-source software on
a free cloud node**, one step at a time, checking every step, and measuring the result
instead of trusting a claim. The transcript of doing it is a coursework artifact.

Three outcomes we want from the demo run, in order of importance:

1. **An honest capability map.** Which model sizes are *instant*, *usable*, *patient*,
   and *batch-only* on this box, with measured numbers, not forum numbers.
2. **A kit that a beginner can stand up in one session** — with an assistant, one command
   at a time, "you know this worked when…" after each — and tear down cleanly.
3. **Redacted screenshots** for the Week 11 guide, captured under the same rules as
   `docs/shot-list.md`, plus one new rule this kit introduces (see §8).

## 1. The box we are working with

Everything below is dictated by the shape the Week 3 guide had students build. Nothing
here is adjustable without leaving the free tier.

| Resource | What the free node has | What it means for AI |
|---|---|---|
| Processor | 4 OCPU Ampere Altra, 3.0 GHz — **Neoverse N1** cores, one core per OCPU (no hyperthreading) | Everything runs on the CPU. There is no GPU and there will never be one on this shape. Run inference with exactly **4 threads**. |
| CPU instructions | Armv8.2: NEON and **dot-product** (`asimddp`) yes; **I8MM no, SVE no** (measured 2026-09-02: `lscpu` shows `asimddp` and neither `i8mm` nor `sve`) | llama.cpp's fastest Arm kernels (the I8MM and SVE paths) do not apply. The dot-product `Q4_0` path is the fast one here — one of the A/B tests below. |
| Memory | 24 GB (≈ 23.4 GiB usable) | The hard ceiling on model size. Budget ≈ 20 GB for model weights + context cache, ≈ 3–4 GB for the OS, Docker, and the web UI. Memory *bandwidth*, not compute, is what limits tokens per second. |
| Disk | 145 GB boot volume (≈ 139 GB reported), ≈ 55 GB of free-tier block storage still unclaimed | Room for a whole ladder of models (≈ 40–50 GB total for everything in §4) plus Docker images. Watch `df -h` anyway — model files are the biggest things a student has ever downloaded. |
| Network | One reserved public IP; security list allows only **TCP 22**; in-node `iptables` has `REJECT` at rule 5 | Any web front door means opening **both** firewall doors (the guide's chapter 3 box), or using an SSH tunnel and opening nothing. |
| Operating system | Ubuntu 24.04 `aarch64`, login `ubuntu` | Ollama, Docker, llama.cpp, Caddy and Open WebUI all publish arm64 builds. The tutorials the students will find match this machine. |
| Reclamation | Oracle reclaims idle Always Free machines | A model server that classmates actually use is the best idle-protection there is. |

**Memory budget** (the number that decides everything else):

```
 24.0 GB  total
 -0.8 GB  Ubuntu, sshd, journald, Docker daemons (0.69 + 0.12, measured 2026-09-06)
 -0.8 GB  Open WebUI (0.73 GB idle with embedding offloaded to Ollama, measured 2026-09-06)
 -0.1 GB  Caddy
 ≈ 22 GB  left for Ollama: weights + KV cache + a little page-cache slack
```
MEASURE[idle-footprint]: `free -h` with the full kit up and no model loaded. Expect ≈ 2.5 GB used.
(Measured 2026-09-06 with Docker and the UI up, no Caddy yet, no model loaded: **1.5 GB** used.)
(OS alone, measured 2026-09-02: 0.67 GB used, 0.69 GB after updates.)
MEASURE[ram-per-model], 2026-09-04, model + 8k context by `free -m`: 4B 4.6 GiB, 7–9B
5.3–7.3 GiB, 14B 10.6 GiB, 30B MoE 18.8 GiB — every rung through 4 leaves 12 GiB or
more on this node; rung 5 leaves 4.4 GiB.

## 2. What the kit is

Three open-source pieces, each the one the internet's tutorials assume, chosen for the
same reason chapter 3 chose Ubuntu over Oracle Linux: *the help a student finds will match
the machine they have.*

```
  laptop / phone / classmate            Raspberry Pi (the device)
        │  https://…                          │  http://…:11434/v1  (over SSH tunnel
        ▼                                     │   or a private tailnet — never raw)
  ┌─────────────┐   reverse proxy   ┌───────────────┐   http://127.0.0.1:11434   ┌──────────┐
  │ Caddy       │ ───────────────▶  │ Open WebUI    │ ────────────────────────▶ │ Ollama   │
  │ :80/:443    │   (TLS for free)  │ :3000         │                            │ (native) │
  │ (Docker)    │                   │ (Docker)      │                            │ + models │
  └─────────────┘                   └───────────────┘                            └──────────┘
                                                                                      ▲
                                                                     ollama run …  ───┘  (the terminal)
                                                                     curl /v1/…    ───┘  (any script)
```

| Piece | Role | Why this one | Runs as |
|---|---|---|---|
| **Ollama** | Downloads, stores and serves models; OpenAI-compatible API on `:11434` | The `ollama run <model>` moment in a terminal is Week 11's "hello world". Every tutorial and every assistant answer assumes it. Wraps llama.cpp underneath. | Native install, `systemd` service, bound to **localhost only** (its API has no authentication, so it must never face the internet) |
| **Open WebUI** | A chat interface in the browser: accounts, chat history, document upload (RAG), model switching, and a place classmates can share | The de-facto open-source chat front end for Ollama; supports MCP-style tool servers, which is Week 12's topic | Docker container, host network, listens on `:3000` |
| **Caddy** | Reverse proxy with automatic HTTPS | The only web server that gets a real certificate with a two-line config. Free hostname from `sslip.io` (the reserved IP spelled with dashes), so no domain purchase | Docker container, host network, `:80` and `:443` |
| *(optional)* **llama.cpp** `llama-server` | The engine Ollama wraps, run bare | For the A/B experiment only: is the wrapper costing us speed on this CPU, and does the `Q4_0` dot-product path beat `Q4_K_M`? An "expert shortcut" box, not the main path | Built from source on the node (the "compiler builds itself overnight" promise from chapter 3, cashed) |

**Why native Ollama but Docker for the rest.** Ollama in the terminal is what students
need to *feel*; Docker would put a layer between them and it. Open WebUI's own docs assume
Docker, so that is where the tutorials point. Both containers use `network_mode: host`,
which keeps the guide's **two-doors** lesson literally true: a container on the host
network is subject to the node's `iptables` INPUT rules exactly like a native program, and
Ollama stays on `127.0.0.1` with nothing to configure. (The alternative — publishing
container ports the normal Docker way — makes Docker punch its own hole through door 2,
which is a real gotcha and worth a sentence in the guide, but not the path to teach.)

**What this kit is not.** Not a GPU. Not fast. Not a replacement for a frontier model.
The point is to measure what "free and self-hosted" is worth in 2026 and let each
student decide what to use it for — a private model for drafts and summaries, an API
their device can call, a chat their classmates share, or simply a benchmark they can
speak about with numbers.

## 3. Phases

Each phase ends when its check passes. Each phase is one sitting on the demo node; the
whole plan is roughly three evenings. Commands are written to be pasted into an
assistant *as the thing to explain first*, in the course's own habit: ask what it does,
run it, verify.

### Phase 0 — Baseline and hygiene (½ hour)

Record what the machine is before we change it. These numbers go into the results table.

```bash
uname -m && nproc && lscpu | grep -E 'Model name|Flags'
free -h && df -h / && sudo iptables -L INPUT -n --line-numbers
```

Then the routine that keeps a public machine safe while it runs 24/7:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y unattended-upgrades htop curl git build-essential
sudo dpkg-reconfigure -plow unattended-upgrades
```

Take a **boot volume backup** in the console before installing anything (the free tier
includes 5). This is the "make the replacement before you remove the original" habit from
chapter 4, applied to a disk: the experiment can now be undone.

- MEASURE[cpu-flags]: confirm `lscpu` shows `asimddp` and does **not** show `i8mm` or
  `sve`. That decides the §5 A/B test.
- **You know this worked when…** `nproc` prints `4`, `free -h` shows ≈ 23 Gi, the backup
  shows **Available** in the console, and `iptables` still lists five rules ending in
  `REJECT`.

### Phase 1 — Ollama and the first model (½ hour)

The install is a `curl … | sh`, which chapter 7 told students to question before running.
Good: **read the script first**, then run it. That is the lesson, not an obstacle.

```bash
curl -fsSL https://ollama.com/install.sh -o install-ollama.sh
less install-ollama.sh        # what does it do? ask the assistant, with the script pasted
sh install-ollama.sh
```

Then pin the service to this machine's reality — one model in memory at a time, one
request at a time, stay loaded for half an hour, and stay on localhost. Write the
systemd drop-in directly rather than through `systemctl edit`, whose editor template
silently discards lines typed below its comment marker:

```bash
sudo mkdir -p /etc/systemd/system/ollama.service.d
sudo tee /etc/systemd/system/ollama.service.d/override.conf >/dev/null <<'EOF'
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_KEEP_ALIVE=30m"
Environment="OLLAMA_CONTEXT_LENGTH=8192"
EOF
sudo systemctl daemon-reload && sudo systemctl restart ollama && systemctl status ollama
```

(An earlier draft also set `OLLAMA_NUM_THREADS=4`. That variable does not exist — it is
not in Ollama's `envconfig/config.go`, whatever the blogs say. Ollama picks its thread
count from the physical cores by itself, which is four here; the per-request
`num_thread` option is the knob if the Phase 5 A/B test ever needs one.)

(`OLLAMA_CONTEXT_LENGTH` was added 2026-09-06. Without it the server's default is 4096, and
a chat in the UI ends mid-sentence, with no error, when the window fills; 3b's step 7 shows how to add the line to a node set up before it.
8192 is the context every §6 number was measured at.)

First model: the smallest useful one, so the download is seconds (475 MB/s on the demo
node, 2026-09-02; the plan had allowed a minute) and the first answer comes in seconds.

```bash
ollama pull qwen3.5:0.8b
ollama run qwen3.5:0.8b --verbose
```

Type a question. Read the answer. Then read the statistics `--verbose` prints below it:
`prompt eval rate` and `eval rate`, in tokens per second. **Those two numbers are the
whole experiment**; everything after this phase is about moving them around.

- MEASURE[first-tok-s]: generation rate for the 0.8B model. Expect 20–30 tok/s.
  **Measured 2026-09-02: 37.9 tok/s** from `bench.py`, and 35.6–38.3 tok/s in `--verbose`
  chat with thinking on or off — the rate measures the machine, not the model's mood.
- **You know this worked when…** a model answers a question in your terminal, on your
  own machine in a data center, and `ollama list` shows one row. No port was opened; you
  did this over SSH.

### Phase 2 — The model ladder and the benchmark (one evening, mostly waiting)

Pull one model per size class (§4), run the benchmark script against each
(`examples/week11-self-hosted-ai/bench.py`, three fixed prompts including a ≈ 4,000-token one, reads
Ollama's own timing fields, prints a markdown row), and fill in the results table (§6).

```bash
for m in qwen3:8b qwen3.5:9b qwen2.5-coder:7b qwen3:14b; do ollama pull $m; done
nohup python3 bench.py qwen3:8b qwen3.5:9b qwen2.5-coder:7b qwen3:14b > bench.log 2>&1 &
```

While a 14B model is downloading, watch `htop`: the pull is network-bound, the run is
CPU-bound on all four cores, and the two look completely different. That is a screenshot.

- MEASURE[ladder]: every row of §6. In particular the **prompt-eval** column — on a CPU,
  reading a long prompt is slower than most students expect and is the number that
  decides whether RAG and coding agents are usable at all. **Measured 2026-09-04:** rungs
  1–4 in §6 (34 minutes of benchmark for four models under `nohup`); `qwen3.5:9b`, which
  the library added after this plan was written, beat `qwen3:8b` in every column and is
  the rung-3 pick. Rung 5 ran on its own afterwards: it fits.
- MEASURE[ram-per-model]: `free -h` while each is loaded; `ollama ps` shows its own view.
  **Measured 2026-09-04** by a `free -m` sampler beside the benchmark:
  the two views agree to within the context cache; §1 has the numbers.
- **You know this worked when…** the table has a measured number in every cell for at
  least four size classes, and you can say which rung is *usable* out loud.

### Phase 3 — The front door, in three steps of increasing exposure (one evening)

Do them in this order. Each step is a legitimate stopping point; a student can stop at
3a and have a private AI for the semester with **no open ports at all**.

**3a — SSH tunnel, nothing opened.** **Laptop window:**

```bash
ssh -N -L 11434:127.0.0.1:11434 mynode
```

The window goes quiet and shows no prompt. **It will look like it hung. It did not.** That
is the tunnel, working — `-N` means "open no shell on the node, just hold the tunnel" —
and nothing will print in this window again until you press Ctrl-C, which closes the
tunnel. So do not type in it: open a second laptop window for everything else, starting
with `curl http://127.0.0.1:11434/api/tags`. The node's model is now "on" the laptop,
through the door that was already open. This is also how
the Raspberry Pi should reach the node: a tunnel (or a private tailnet, §5), never a
public `11434`.

**3b — Open WebUI, still private.** Two windows, and one rule that keeps them straight.

*Set up the windows before you start.* 3a's tunnel is not needed in 3b: if it is still
running, click into that window and press Ctrl-C, and it gets its prompt back. That is
your **laptop window** — a terminal on your own machine, whose prompt is whatever your
laptop shows. Next to it, open the **node window**: a new terminal, then `ssh mynode`, so
that its prompt starts `ubuntu@instance-…`. Keep the two apart on screen for all of 3b.
One more rule about windows: a window that is holding a tunnel (3a, and step 5 below) has
no prompt and is never typed in — if you need a prompt, open another terminal rather than
pressing Ctrl-C there, because Ctrl-C closes the tunnel. Every command block below is
headed **Node window** or **Laptop window** — before you paste, check that the prompt
matches. The rule: **the node does the work.** The laptop has two jobs
only: relay one copy of the kit folder to the node (step 1, which says why a relay is
needed at all), and later hold a tunnel open (step 5). After step 1 the kit exists in
two places — the repo's copy on the laptop,
which Phase 3 never touches again, and the node's working copy at
`~/week11-self-hosted-ai`, which every later command uses. When 3c asks for a `.env`, it
is created on the node, in that folder. Nothing in 3b opens a port.

**1. Send the kit to the node.** The kit is a folder in the class repo, and the node
cannot fetch it for itself, because the class repo is **private** — on purpose. Private
is what lets you experiment in it all semester without public scrutiny: a project card
with a typo, a pull request that takes three rounds of review, a help issue with your
exact error pasted in. None of it is visible beyond the class. The price of private is
that reading the repo takes your GitHub identity, and that identity belongs on your
laptop, not on a machine that sits on the public internet — the Week 3 guide's caution,
in chapter 7, about credentials on the node. So the laptop, which already holds both the
repo and the key to the node, relays the folder: once, in this step, the same way
`bench.py` travelled in Phase 2. Three parts: get to your copy, bring it up to date, copy
the folder over. All three are laptop work; this is the only step in 3b that is.

*Get to your copy.* **Laptop window:** `cd` into the folder where you cloned the class
repo in Week 4. It is called `sld-fall-2026` unless you renamed it, and `ls` inside it
shows `SYLLABUS.md`. Then:

**Laptop window:**

```bash
git remote -v
git status
```

**You know you are in the right place when…** `git remote -v` prints lines containing
`mfadt/sld-fall-2026` and `git status` begins `On branch main`. Three other answers, and
what each means:

- *fatal: not a git repository* — this is not the clone. Either `cd` into it, or you are
  typing in the node window.
- The remote shows **your own username** instead of `mfadt` — this is your Week 4 fork, and
  a fork does not receive the instructor's new files by itself. Sync it first on GitHub
  (your fork's page → **Sync fork** → **Update branch**), then continue.
- `On branch` anything other than `main` — `git switch main`.

No clone anywhere? Make one, once, in your home folder, with the same address form you use
to push your own repos. **Laptop window:**

```bash
cd ~
git clone git@github.com:mfadt/sld-fall-2026.git
cd sld-fall-2026
```

(HTTPS instead of SSH: `git clone https://github.com/mfadt/sld-fall-2026.git`.)

*Bring it up to date.* **Laptop window:**

```bash
git pull
```

**You know this worked when…** the last line is `Already up to date.` — or a list of files
followed by a summary such as `4 files changed`. Both are success. Two answers that are
not:

- *There is no tracking information for the current branch* — you are on a branch of your
  own; `git switch main` and pull again.
- *Your local changes to the following files would be overwritten* — you have unsaved edits
  in the clone (a project card, most likely). Put them on a branch first, as
  `CONTRIBUTING.md` step 2 says, or `git stash`, pull, then `git stash pop`.

Then look for the kit before copying it. **Laptop window:**

```bash
ls examples/week11-self-hosted-ai
```

lists `docker-compose.yml`, `Caddyfile`, `bench.py` and their neighbours. If the folder is
missing, you pulled a fork that has not been synced — see above.

*Copy the folder over.* **Laptop window:**

```bash
scp -r examples/week11-self-hosted-ai mynode:~/
```

(No `mynode` yet? `scp -r -i ~/.ssh/<key-for-this-node> examples/week11-self-hosted-ai ubuntu@<your-reserved-ip>:~/`.)

**You know this worked when…** `scp` prints a progress line per file ending in `100%`, and
in the **node window** `ls ~/week11-self-hosted-ai` lists `docker-compose.yml` among the
files. The laptop's copy is finished with; from here on, the node's copy is the kit. There
is no `.env` yet, and 3b does not need one — the compose file's defaults *are* the private
setup; 3c creates `.env`, on the node.

**2. Install Docker.** Installing software needs `sudo`; every install in this plan does.
Ubuntu's own packages are the plain path on 24.04 arm64.

**Node window:**

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo docker compose version
sudo docker ps
```

Docker itself only answers root, so every `docker` command in this plan carries `sudo`.
(If you would rather not type it each time: `sudo usermod -aG docker ubuntu`, then `exit`
and `ssh mynode` again, because group membership is read at login. That makes `ubuntu`
root-equivalent on this node, which is fine on a box only you log into. This plan keeps
the `sudo`, so that the node window never has to be closed and reopened.)

**You know this worked when…** `sudo docker compose version` prints a version and
`sudo docker ps` prints an empty table with a header row. MEASURE[docker-install]: the
versions Ubuntu shipped, and `free -h` before and after, which is the daemon's line in
§1's budget. *Measured 2026-09-06:* `docker.io 29.1.3`, `docker-compose-v2 2.40.3`,
`containerd 2.2.1`, installed in 8 s; the two daemons cost 0.12 GB.

**3. Pull the embedding model.** The UI hands document reading to Ollama so that the UI
itself stays light, which needs one more small model on the box.

**Node window:**

```bash
ollama pull nomic-embed-text
```

**You know this worked when…** `ollama list` shows `nomic-embed-text` (about 270 MB).

**4. Start the UI.** Only the UI, not Caddy. The first run downloads the image, which is
large, so this is a wait, not a hang.

**Node window:**

```bash
cd ~/week11-self-hosted-ai
sudo docker compose up -d open-webui
```

**You know this worked when…** `sudo docker compose ps` shows `open-webui` as `Up` (it may
say `health: starting` for a minute or two while it initialises), and

**Node window:**

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000
```

prints `200`. If it prints `000`, wait thirty seconds and try again; `sudo docker compose
logs --tail 20 open-webui` shows what it is doing meanwhile. MEASURE[webui-image]: the
image size and the pull time. *Measured 2026-09-06:* 6.5 GB, pulled in under three minutes.

**5. Open a tunnel to it.** The same trick as 3a with port `3000`. This is the laptop's
second job, and from here to the end of 3b the laptop window does nothing but hold this
tunnel: everything you still type goes in the node window, and everything you look at is
in the browser.

**Laptop window:**

```bash
ssh -N -L 3000:127.0.0.1:3000 mynode
```

**You know this worked when…** the window goes quiet with no prompt. **It will look like
it hung. It did not.** That is the tunnel; leave the window alone, and open another
terminal if you ever need a laptop prompt while it runs — Ctrl-C here closes the tunnel,
which you do only when you are done for the day. (If the laptop answers *Address already
in use* instead, something of yours is already on 3000 — use `-L 3001:127.0.0.1:3000` and
open `localhost:3001` below.)

**Laptop browser:** `http://localhost:3000`.

**You know this worked when…** the page shows Open WebUI's welcome screen and asks you to
create an account. **Create it — the first account becomes the administrator.** The e-mail
address only needs to look like one; nothing is sent. Then, before anything else: click
your name at the bottom left → **Admin Panel** → **Settings** → **Admin** → **Authentication** → turn **New
Sign ups** off → **Save** (the path as seen on the image pulled 2026-09-06; Open WebUI moves
its settings between releases, so if it is not there, search the admin settings for
"sign"). Do it here, not in `.env`: Open WebUI stores this setting in
its database on first start and ignores the environment variable afterwards, so editing
`ENABLE_SIGNUP` and restarting changes nothing (unless `ENABLE_PERSISTENT_CONFIG=false` is
set, which the kit does not do).

**6. Use it.** **Laptop browser:** pick `qwen3.5:4b` in the model selector at the top (the
kit sets it as the default) and ask something. Then click **+** in the message box, attach
a PDF, and ask a question about it: that is RAG, with `nomic-embed-text` doing the reading.
Notice what happens after an answer ends: the cores stay busy for a while and a spinner
appears beside the chat in the sidebar. That is the UI asking the model for a title, tags
and follow-up questions — not the model still working on you. Step 8 explains it, and the
choice it gives you.

MEASURE[webui-ram] — **Node window:** `free -h` with the UI idle and again after the PDF
question, plus `sudo docker stats --no-stream open-webui` — whether the UI stays near
1 GB — *measured 2026-09-06:* 729 MiB idle after a chat, and the 4B loads under the UI at
a 4096-token context, Ollama's default, which step 7 raises. Then the risk table's first row: with the UI still running, give
`qwen3-coder:30b-a3b-q4_K_M` a short prompt in `ollama run` with `free -h` beside it — does
rung 5 still fit, or is 3b's price that the 30B becomes a model you stop the UI for?
*Measured 2026-09-06:* it fits — loaded in 4 m 36 s with the UI running, peak 19.4 GB used and 4.5 GB
available, the UI flat at 735 MiB, no OOM, 16.1 tok/s on a short prompt.
The cost is time, not memory: the 4B and the 30B cannot both stay resident, so every
switch between them is a cold load.

**7. Two settings before anyone else uses it.** Without them, a hard question's answer
ends in the middle of a sentence with no error — not a crash, a limit. Ollama gives a
model a window of 4,096 tokens by default, prompt and answer together, and Qwen3.5 thinks
before it answers, inside that same window, so a hard question can spend the whole window
thinking. Two changes, two minutes: a bigger window, and thinking off for chat.

*The window.* The setting lives in the service's override file that Phase 1 wrote — the
one with the four `Environment=` lines. You are going to add a fifth line to it with the
editor `nano`, which is what the node opens. **Node window:**

```bash
sudo systemctl edit ollama
```

What you see: `nano` fills the window, showing the override file wrapped in comment lines
that begin with `#`. Between the top comment block and the one that says *edits below this
comment will be discarded* sit `[Service]` and the four lines from Phase 1 — that is the
file. (Nothing between the two comment blocks? Then Phase 1's block was never written on
this node: type all of it here, `[Service]` first.) Use the arrow keys — the mouse does
nothing in `nano` — to put the cursor at the end of the `OLLAMA_KEEP_ALIVE` line, press
Enter to open a new line, and type exactly:

```
Environment="OLLAMA_CONTEXT_LENGTH=8192"
```

Save and leave: **Ctrl-O**, then **Enter** to accept the file name `nano` shows, then
**Ctrl-X**. Back at the prompt, `systemctl edit` has written the file and re-read the
service definition; the running service keeps the old value until it restarts:

```bash
sudo systemctl restart ollama
systemctl cat ollama --no-pager | grep CONTEXT
```

**You know this worked when…** the `grep` prints the line you added and nothing else.
A model takes its window when it loads, so the first question after the restart is what
applies it: ask any model anything in the browser, then, **node window**:

```bash
ollama ps
```

shows `CONTEXT 8192` where it showed `4096` before. Why 8192 and not more: it is the window
every number in §6 was measured with, and it keeps the 30B's room to fit beside the UI
(step 6). Double it again and the 30B no longer does.

*Thinking, off for chat.* This is set in the browser, once per model, so that every chat
anyone starts with that model inherits it. **Laptop browser:** click your name at the
bottom left → **Admin Panel** → the **Settings** tab → **Models** → click `qwen3.5:4b` in
the list, which opens the model's editor → scroll to **Advanced Params** and click
**Show** → find the row labelled **think (Ollama)**; its value reads *Default* — click
that value until it reads **Off** (the clicks cycle Default, On, Off, Custom; Custom asks
for a level such as *low* or *high*, which this model does not have, so pass it by) →
scroll to the bottom → **Save & Update**.

**You know this worked when…** you start a **New Chat**, pick `qwen3.5:4b`, ask something
hard, and the reply begins within a few seconds with no *Thinking…* box above it. For one
chat only, without changing the model: the **Controls** icon at the top right of the chat
opens a panel with the same **Advanced Params** and the same **think (Ollama)** row.

*Measured 2026-09-06:* at the 4,096 default, a long answer stopped at exactly 4,096
tokens (`done_reason: length`) in the middle of a sentence; at 8,192 a hard prompt still
thought for ten minutes before its answer was cut; with thinking off, the same prompt's
answer was, in the instructor's words, dramatically better. What thinking buys on four CPU
cores is a minute per short answer for little in return; questions that really need it
are the 30B's, with its 4.5 GB of headroom.

**8. Tune it: what each knob trades.** Everything you have set so far is a choice between
depth and speed on a machine with four CPU cores and no GPU, and every choice is yours to
change for your own purpose — a chat companion, a coding helper your Pi can reach, a bot
the class shares, or a box that mostly builds kernels and answers a question now and
then. The knobs, where they live, what more of each one buys, what it costs, and what the
demo node measured:

| Knob | Where | More of it buys | What it costs | Measured here |
|---|---|---|---|---|
| **Model size** (the ladder, §4) | the model picker at the top of a chat | better answers | slower reading and writing, more memory, longer loads | 4B: 10 tok/s, 3.9 GB. 9B: 6 tok/s, 6.3 GB. 30B: 14 tok/s on short prompts but 4 tok/s once the window is full, 19.6 GB, and a four-minute load (§6) |
| **Thinking** (`think (Ollama)`, step 7) | per model in Admin Panel → Settings → Models → Advanced Params; per chat under **Controls** | more careful answers to hard questions | minutes of reasoning before the first word, spent inside the same window as the answer | a short answer with thinking on cost a minute and 2,766 tokens; a hard prompt thought for ten minutes and was cut; the same prompt with thinking off answered far better, because the whole window went to the answer |
| **Context window** (`OLLAMA_CONTEXT_LENGTH`, step 7; or **Context Length** per model in the same Advanced Params) | the override file on the node; per model in the browser | longer conversations and longer answers before anything is forgotten or cut | memory for every loaded model — a little for the 4B (0.2 GB from 4,096 to 8,192 by `ollama ps`), more for the big ones | 4,096 cuts answers mid-sentence; 8,192 is what every number here was measured at; 16k would push the 30B out of the box beside the UI |
| **Background jobs** (title, tags, follow-up questions) | Admin Panel → Settings → Interface: **Title Generation**, **Tags Generation**, **Follow Up Generation**, and the task model above them | named chats, tags, and suggested next questions after every answer | up to three more model calls after each reply, each re-reading the conversation; with one request served at a time, your next question waits behind them, and the cores stay busy for minutes after the answer stops | one follow-up job took four minutes on the 4B, thinking as it went; the 0.8B would do the same work in about twenty seconds, if it is made the task model and allowed to stay loaded |
| **One at a time** (`OLLAMA_MAX_LOADED_MODELS`, `OLLAMA_NUM_PARALLEL`, Phase 1's override) | the override file on the node | more loaded models: no reload when you switch; more in parallel: two people answered at once | memory for each loaded model; parallel requests share the four cores, so everyone gets slower | one and one keeps the 30B possible; two loaded models (4B + 0.8B) fit with room to spare |
| **Keep-alive** (`OLLAMA_KEEP_ALIVE`, Phase 1's override) | the override file | the model stays warm, so the second question is not a cold start | memory held while idle; a build on the same node waits, or evicts it with `ollama stop` | 30 minutes; a cold reload is about a minute for the 4B off the disk and four and a half for the 30B |

Four recipes to start from:

- **Fast chat for one person** — the setup this guide leaves you with: the 4B, thinking
  off, 8,192, the background jobs off. Answers start in seconds and nothing queues.
- **Depth when it matters** — switch the picker to the 30B for one short, hard question:
  accept the four-minute load, keep the prompt short, and turn thinking on if you can wait.
  Switch back afterwards; the two cannot both stay loaded.
- **Classmates on one node** (Phase 5) — one model, thinking off, jobs off, one request at a
  time: the queue is honest, nobody crashes it, and the model server's memory stays
  predictable.
- **Convenience on a budget** — keep the background jobs, but give them the 0.8B as the
  task model and allow two loaded models in the override, so titles and follow-ups cost
  seconds instead of minutes.

None of these is right in general; each is right for a purpose. Change one knob at a time,
watch `htop` and `ollama ps` while you use it, and keep what you measured.

**Stopping point.** This is a private AI with a web page and no open ports; a student can
stay here for the semester. **Node window**, from `~/week11-self-hosted-ai`:
`sudo docker compose stop open-webui` pauses the UI and gives its memory back, and
`sudo docker compose start open-webui` brings it back with every chat intact.

**3c — Public, with HTTPS.** Only now open doors — and read this paragraph before you do.

*What you are about to change.* Until now the node has had one open door, port 22, and
the chat page has been reachable only through your own SSH tunnel: `localhost:3000` in
your browser was your laptop talking to itself, with the node on the far end of a wire
that only you could use. Nobody else could even see that a page existed. 3c closes that
tunnel and replaces it with a real address on the public internet — a chatbot that works
from your phone, from a classmate's laptop, from anywhere, with no SSH involved. The
price is exactly that: it goes from a private setup to a discoverable one. The address is
made from your IP, so anyone who knows your IP knows your address; the certificate you
are about to get is published, by design, in public logs the moment it is issued, so
within minutes your hostname is searchable by anyone; and automated scanners try every
public port 443 on the internet within hours of it opening — you will see them in the
logs, and that is normal. Signup is off (3b), so a stranger meets a login page and stops
there. But you now own a public service: keep signup off, use a real password, keep the
updates from Phase 0 running, and know how to close the doors again (step 9). If you
later give it a real domain name or post the link anywhere, it is no longer obscure at
all — it is a known site, and it should be treated like one. Stopping at 3b is a
legitimate choice; a private AI for the semester is a fine outcome.

**1. Back up the disk first.** A snapshot before opening doors means the whole of 3c can
be undone. A backup is made from the boot volume's own page, so go to the volume, not to
the backups list. **Console:** menu (three stacked lines, top left) → **Storage → Block
Storage → Boot Volumes** → click your volume's **name** (the row of about 145 GB). On the
volume's page, in the tab row under the amber warnings — *Details · Attached instances ·
Backups · Clones · Replicas · Monitoring · Tags* — click **Backups**, then **Create boot
volume backup**. Name it `before-public`, type **Full**. (**Storage → Block Storage →
Boot Volume Backups** is a *list* of backups that already exist; it has no create
button. That is where you will see this one afterwards, not where you make it.)

**You know this worked when…** the backup row reads **Available**. It takes a few
minutes; steps 2–4 can happen while it runs, but do not open a door (step 5) before it
is done.

**2. Close the tunnel.** Click into the laptop window that has been holding the 3000
tunnel since 3b and press **Ctrl-C**; the prompt comes back. In the browser, the
`localhost:3000` tab will now fail to load — that is expected and correct, because from
here on the page has a real address instead. The node window is untouched.

**3. Make the name.** Your reserved public IP is the address you SSH to (the `HostName`
line of `mynode` in your laptop's `~/.ssh/config`, or the instance's page in the console).
Replace every dot with a dash and add `.sslip.io`: the IP `203.0.113.7` becomes
`203-0-113-7.sslip.io`. That is a free public DNS service that answers any name of this
shape with the IP spelled inside it — nothing to register, nothing to log into, and, for
the same reason, nothing private about it. **Node window:**

```bash
getent hosts 203-0-113-7.sslip.io
```

with your own name. **You know this worked when…** it prints your IP followed by the
name. Nothing printed means a typo: count the dashes.

**4. Write `.env`.** The kit reads the name from a file that does not exist yet. **Node
window:**

```bash
cd ~/week11-self-hosted-ai
cp .env.example .env
nano .env
```

`nano` opens the copy: comment lines beginning with `#`, and three settings. Arrow down
to the line `SITE_ADDRESS=` and type your name after the `=`, with no spaces and no
`https://`. Leave the other two lines alone — `ENABLE_SIGNUP` no longer matters, because
the UI remembered the choice you made in 3b in its own database, and `DEFAULT_MODELS` is
already the 4B. **Ctrl-O**, **Enter**, **Ctrl-X**. Then:

```bash
grep SITE_ADDRESS .env
```

**You know this worked when…** it prints `SITE_ADDRESS=` followed by your name. This file
*is* your IP address, spelled with dashes: it is git-ignored on purpose, and it gets
blurred in any screenshot exactly as a raw address would.

**5. Door 1 — the network, in the console.** The same walk as the Week 3 guide's chapter
3, done twice in one form. Menu → **Networking → Virtual cloud networks →** your VCN (the
`vcn-`-and-a-date one the wizard made) **→ default security list → Security rules** tab.
You land on the **Ingress Rules** table, where the first rule — source `0.0.0.0/0`, TCP,
destination port `22` — is why SSH has worked all semester. Click **Add Ingress Rules**
and fill the form: **Stateless** off, **Source Type** CIDR, **Source CIDR** `0.0.0.0/0`
(reachable from anywhere, which a public page needs), **IP Protocol** TCP, **Source Port
Range** empty, **Destination Port Range** `443`, **Description** `HTTPS for the chat UI`.
Click **+ Another Ingress Rule** and fill the second one the same way with **Destination
Port Range** `80` and the description `HTTP: redirects to HTTPS, and proves the name to
Let's Encrypt`. Then **Add Ingress Rules** at the bottom.

**You know this worked when…** you are back on the table and it has two new rows, with
`443` and `80` in the **Destination Port Range** column.

**6. Door 2 — the machine.** The node's own firewall refuses everything but SSH at rule
5, and a rule placed after the refusal never gets read, so both new rules go in *at*
position 5. List, change, list again. **Node window:**

```bash
sudo iptables -L INPUT -n --line-numbers
sudo iptables -I INPUT 5 -p tcp --dport 443 -j ACCEPT
sudo iptables -I INPUT 5 -p tcp --dport 80  -j ACCEPT
sudo iptables -L INPUT -n --line-numbers
```

The two inserts print nothing; silence is success here. **You know this worked when…** the
second listing has seven rules where the first had five, `ACCEPT … tcp dpt:80` and
`… dpt:443` sit at positions 5 and 6, and `REJECT` has moved down to 7. Rules like these
are forgotten at reboot, so make them stick:

```bash
sudo apt install -y iptables-persistent
sudo netfilter-persistent save
```

The install pauses on a blue text dialog asking whether to save the current IPv4 rules,
then IPv6: choose **Yes** both times (Tab moves between the buttons, Enter chooses). The
`save` prints a few `run-parts: executing …` lines; that is it working.

**7. Start the front door, and watch the certificate arrive.** **Node window:**

```bash
sudo docker compose up -d
sudo docker compose logs -f caddy
```

What it does: starts Caddy, the small web server that owns ports 80 and 443, and restarts
the UI once because its address changed — your chats are safe in its volume. Caddy then
asks Let's Encrypt for a certificate for your name, which is why port 80 had to be open
first: Let's Encrypt calls your node on port 80 to prove the name is yours. The log
follows live. **You know this worked when…** a line appears containing **certificate
obtained successfully** — usually within a minute. Press **Ctrl-C** to stop watching the
log: unlike the tunnel, Ctrl-C here only ends the log view; Caddy keeps running.

MEASURE[tls]: does Let's Encrypt issue for the `sslip.io` name on the first try? If the
log instead repeats errors mentioning *rate limit*, the name's shared domain has hit
Let's Encrypt's weekly quota. Two ways out, in order of preference: a free **DuckDNS**
name (one account, one name pointed at your IP, then that name in `.env` and this step
again), or Caddy's own certificate authority — `nano Caddyfile`, remove the `#` before
`tls internal`, save, `sudo docker compose restart caddy` — which works everywhere but
makes each browser warn once before letting you through. Record which one you needed.

**8. The proof, from outside.** On your **phone, on cellular** — not the same Wi-Fi as
the laptop — open `https://` and your name. **You know this worked when…** the page loads
with a padlock, shows Open WebUI's login page, and offers **no way to sign up**: that is
3b's setting doing its job in public. Log in with the account you made in 3b and ask the
4B a question; the answer streams to the phone from your node, with no tunnel anywhere.
Then three checks from the **laptop window**, all against the public address:

```bash
curl -sI https://203-0-113-7.sslip.io | head -1
curl -sI http://203-0-113-7.sslip.io | head -1
curl -m 6 http://<your-reserved-ip>:11434; curl -m 6 http://<your-reserved-ip>:3000
```

**You know this worked when…** the first prints `HTTP/2 200`, the second prints a
redirect (`308`) to the `https://` address, and the two on the last line **fail** to
connect: the model server and the UI's own port are as private as they were in 3b. Only
Caddy faces the world, and Caddy only speaks to the UI.

**9. What you now own, and how to close it again.** From here the weekly login includes
`sudo docker compose logs --since 24h caddy | wc -l`, and the number will surprise you:
most of those lines are strangers' robots knocking, which is what a public port looks
like from the inside. Three habits keep this safe: signup stays off; the admin password
lives in a password manager, not a text file; the unattended updates from Phase 0 stay
on. Two ways back. To take the site off the air but keep everything ready, **node
window**, from the kit folder: `sudo docker compose stop caddy` — the address stops
answering within a second, the tunnel from 3b works again unchanged, and
`sudo docker compose start caddy` reopens the site. To return fully to 3b, delete the two
rules by number — list, change, list again — with `sudo iptables -D INPUT <n>` for each,
then `sudo netfilter-persistent save`, and remove the two ingress rows in the console
(each row's **⋮** menu → **Remove**). MEASURE[caddy-ram]:
`sudo docker stats --no-stream caddy`, against the 0.1 GB in §1's budget.

### Phase 4 — Using it for work (one sitting)

Now the node is an API. Three worked clients, the same shape as chapter 7's "three worked
starting points":

1. **From any script.** Ollama speaks the OpenAI dialect at `/v1`, so the `openai` Python
   package works with `base_url="http://127.0.0.1:11434/v1"` and any string as the key.
   `examples/week11-self-hosted-ai/client.py` is the ten-line version.
2. **From the device.** The same script on the Raspberry Pi, through a tunnel or tailnet:
   the small device asks the big node a question. This is *"build on the node, run on the
   device"* with the model living on the node.
3. **From a coding tool.** Point Aider or a Continue/Cline-style editor extension at the
   node with the 7B coder model, and be honest about what happens: chat and single-file
   completions are fine; an agentic loop that re-reads a codebase every turn spends most
   of its time in prompt-eval at CPU speed. MEASURE[coding-usable]: time for one real
   edit on a small repo. This is the row that tells a student whether "self-hosted" can
   be their *only* model or a *second* one.

Plus one for Week 12, and the architecture is the opposite of the web UI's. The tools
the students will want — **Blender** first, **Figma** as the stretch — run on the laptop
beside the desktop app they drive, so the MCP *client* runs on the laptop too and only the
model is remote, reached through the Phase 3a tunnel. Not `mcpo` on the node.

- **Blender MCP, the demo.** A dozen tools, the main one "run this Python in Blender": a
  code-shaped task the coder models already handle, with a result on screen. Ask for a
  spiral of cubes; the model writes twenty lines of `bpy`; Blender runs them. MEASURE[mcp]:
  out of ten requests, how many produce a well-formed tool call rather than prose about
  one — with `qwen3.5:4b` first (if it passes, every 12 GB node can do Week 12), then
  `qwen3-coder:30b-a3b-q4_K_M`. Also the tool models on the box today: `qwen2.5-coder:7b`
  and `gemma4:e4b`.
- **Figma MCP, the stretch.** Dozens of tools with long descriptions, and design-context
  replies that come back as large blocks of node data — both long prompts, on a box that
  reads prompts at 20–30 tok/s (§6). MEASURE[mcp-figma]: tokens the tool schema adds to
  a request; time to first token on the first turn and on the second, which tells whether
  Ollama's prefix cache pays the schema once or every turn. This decides whether Figma is
  a live demo or a screencast in Week 12.

### Phase 5 — Stretch experiments (as time allows, each independent)

- **The big one: `qwen3-coder:30b-a3b-q4_K_M`** — 30B parameters, only 3.3B active per
  token, **18.6 GB on disk**. Mixture-of-experts means it should generate at roughly a
  3–4B model's speed while answering like something much larger. It is also, to the
  letter, the model `ATTRIBUTION.md` uses as its self-hosted example. The fit is tight:
  stop Open WebUI first, set `num_ctx` to 8192, and watch `free -h` and `dmesg` for the
  out-of-memory killer. MEASURE[moe-fits], MEASURE[moe-tok-s]. If it fits, it is the
  headline of the whole guide. If it does not, the smaller `IQ4_XS` or `Q3_K_M` quants
  are the next thing to try, and "it doesn't fit and here is why" is still a result.
- **llama.cpp bare, and `Q4_0` vs `Q4_K_M`.** Build llama.cpp from source with
  `-DGGML_NATIVE=ON`, run `llama-bench` on the same 4B GGUF in both quantizations. On a
  Neoverse N1 the dot-product `Q4_0` kernels are the optimized path; MEASURE[q4-ab]:
  how much faster, if at all, and how much Ollama's wrapper costs.
- **Classmates on one node.** Turn signup back on for an hour in class, have ten people
  chat at once. `OLLAMA_NUM_PARALLEL=1` means they queue; MEASURE[queue-feel]: what does
  a ten-person queue on a 4B model feel like, and is `NUM_PARALLEL=2` better or worse on
  4 cores? This is the time-sharing lecture from Week 2 made physical.
- **Private device path with Tailscale.** A free tailnet puts laptop, Pi and node on one
  private network with a real certificate via `tailscale cert`, and needs *no* open
  ports. It costs a third-party account, which is why it is a stretch, not the main
  path. MEASURE[tailnet]: minutes from zero to the Pi calling the node.
- **Vision.** `gemma4:e4b` takes images. Send a photo from the phone through the UI:
  MEASURE[vision-latency]. If it is under a minute, the design students will care.

### Phase 6 — Ops, teardown, and the weekly habit (½ hour)

- **Keep-alive** is now free: a model server people use is not idle. The weekly login
  becomes `ollama ps`, `docker compose ps`, `df -h`, and `sudo apt upgrade`.
- **One node, two jobs.** The same machine is a student's forge — kernels, drivers, an
  emulator, as in the ETK case study — *and* their model server. Not at the same instant:
  a compile and a loaded 8B model do not share 24 GB, so the bench gets cleared before a
  big job. `ollama ps` shows what is loaded; `ollama stop <model>` unloads it;
  `docker compose stop` parks the UI and keeps its data; `docker compose start` brings it
  back when the build is done. Most of the time nobody has to do even that: with
  `OLLAMA_KEEP_ALIVE=30m` a model evicts itself half an hour after the last question, so a
  build started at night finds the memory free. This is time-sharing from the Week 2
  lecture, done by hand on a machine you own, and it is the point: not what you would do
  in production, but how you do more with one free computer.
- **Disk:** `ollama list` shows sizes; `ollama rm <model>` frees them; models live under
  `/usr/share/ollama/.ollama/models`. Docker images and the UI's data under
  `/var/lib/docker`. MEASURE[disk-total] after the full ladder.
- **Backup** the boot volume again once the kit works. Two snapshots: *before* and
  *working*.
- **Teardown** is two commands: `docker compose down -v` and `sudo apt remove ollama`
  (or leave Ollama and remove models). The node returns to Week 3 state, minus the two
  firewall rules, which the student removes by number — list, change, list again.
- **Security review** before publishing the guide: Ollama on localhost only; UI signup
  off; only 22/80/443 open; unattended upgrades on; no secrets in `.env` beyond the
  hostname; Open WebUI's admin password in a password manager, not a text file.

## 4. The model ladder

By **size class**, not by name. Names below are the tags in Ollama's library at time of
writing; check `ollama.com/library` the week before class, because the small-model
generation turns over every few months and the *class* is what stays true. All are 4-bit
quantizations unless noted; disk size ≈ memory needed at rest, plus context.

| Rung | Class | Candidate tags (2026-09) | Disk | Expected on this box | Verdict to test |
|---|---|---|---|---|---|
| 1 | ≈ 1B | `qwen3.5:0.8b`, `llama3.2:1b`, `gemma4:e2b` (check size) | 0.6–1.3 GB | 20–30 tok/s, first token < 1 s — **measured 37.9 tok/s** (§6) | *Instant.* Toy quality, perfect for learning the mechanics. |
| 2 | ≈ 4B | **`qwen3.5:4b`** (default, 3.4 GB), `gemma4:e4b` (vision, tools — **9.6 GB** on disk and 9.4 GB loaded, because its per-layer embeddings ship with it; rung-2 speed all the same: 8.6 tok/s measured 2026-09-04), `phi4-mini` | 2.5–3.4 GB (gemma 9.6) | 8–12 tok/s — **measured 10.2 tok/s** (§6) | *Usable.* The sweet spot — probably the daily driver. |
| 3 | ≈ 8B | `qwen3:8b`, `qwen3.5:9b` (6.6 GB, same family as rungs 1–2), `llama3.1:8b`, **`qwen2.5-coder:7b`** (code) | 4.7–6.6 GB | 5–8 tok/s | *Patient.* Reading speed, roughly. Fine for drafts and code review, not for chatting. |
| 4 | ≈ 14B | `qwen3:14b` | ≈ 9 GB | 3–4 tok/s | *Batch only.* Ask, go make tea. |
| 5 | 30B MoE (3B active) | **`qwen3-coder:30b-a3b-q4_K_M`**, `qwen3:30b-a3b` (the newer `qwen3.5:35b-a3b` is 24 GB — bigger than the box) | 18.6 GB | **measured 14.0 tok/s** on short prompts, 4.0 with a full context; fits with 4.4 GiB spare (§6) | *The headline, or the cautionary tale.* |
| E | embeddings | `nomic-embed-text`, `bge-m3` | 0.3–1.2 GB | fast | Required for RAG in the UI. |

Expected numbers are from published runs on this exact shape and from CPU rule-of-thumb;
they are hypotheses. The table in §6 replaces them.

## 5. What we expect to learn (hypotheses to be confirmed or killed)

1. **Generation is fine; prompt reading is the wall.** CPU prompt-eval on an 8B model
   runs perhaps 3–5× its generation rate. A 4,000-token prompt (one big source file, or a
   RAG hit) means a minute or two before the first word. This, not tokens per second, is
   what makes coding agents impractical here and chat perfectly practical.
   *Confirmed for the 4B, 2026-09-02:* 131 s to the first word on the ≈ 4,000-token
   prompt, prompt-eval at 3× generation, and generation down to 7.9 tok/s once the
   context was full (§6). *Confirmed at rungs 3 and 4, 2026-09-04:* 260 s to the first
   word at 8B, 457 s at 14B; prompt-eval 15–18 tok/s at 8B and 8.8 at 14B — only
   2.4–3× generation, not the 3–5× guessed — and generation roughly halves once the
   context is full at every rung. Chat is practical to rung 3; agents and RAG are not.
   *Re-measured on 16 OCPU / 96 GB, 2026-09-13:* the wall is lower and still a wall —
   69.5 s to the first word at 8B, 56.8 s at the 30B MoE. Four times the cores lifted
   prefill 3.3–3.8× but decode only 2.3–2.7×, because decode is bound by memory
   bandwidth rather than arithmetic (§6). The ratio the hypothesis guessed at is now a
   measured property of the machine, not of the model, and it is why the gap a GPU
   would close is almost entirely prefill.
2. **The 4B class is the daily driver.** Good enough to explain a Linux error, draft a
   README, summarize a PDF, or write a small function; fast enough that a student will
   actually wait for it. *Supported 2026-09-02:* reading-speed chat at 10.2 tok/s (§6);
   whether a student actually waits is Phase 4. *Sharpened 2026-09-06:* the 4B **without
   thinking** is the daily driver — with thinking on, a hard prompt spent ten minutes and
   most of an 8192 window before its first word and the answer was cut; with thinking off
   the same answer was dramatically better (3b, step 7).
3. **The MoE 30B fits, barely, and is the best model on the box** — or it thrashes the
   page cache and teaches a memorable lesson about memory budgets. Either way it is the
   most interesting hour of the experiment. *Confirmed 2026-09-04, both halves:* it
   fits (19.5 GiB used, 4.4 GiB free, nothing killed) and answers short prompts at
   14.5 tok/s, faster than the 4B — and it drops to 4.0 tok/s with a full context and
   takes four minutes to load (§6). *Measured beside the web UI,
   2026-09-06:* it fits beside the UI too — 19.4 GB used at peak with 4.5 GB
   available, the UI flat at 735 MiB, no OOM, 16.1 tok/s on a short prompt after a 4 m 36 s
   cold load. The 4B and the 30B cannot both stay resident, so switching
   between them is a cold load each way.
   *Settled on the resized node, 2026-09-13:* not a cautionary tale — the pick. At
   16 OCPU / 96 GB the MoE generates at 33.5 tok/s, faster than **every** dense model
   on the box including the 4B, because it touches only ~18% of its weights per token.
   On the 4 OCPU free node the original finding stands unchanged: it fits with 4.4 GiB
   spare and wants short prompts.
4. **`Q4_0` beats `Q4_K_M` on Neoverse N1**, by a margin worth a sentence in the guide,
   because this chip has dot-product but not I8MM.
5. **Ollama's wrapper costs ≈ 10% over bare llama.cpp**, which is not worth a
   beginner's time — but the measurement is worth showing.
6. **Ten classmates on one 4B model queue but do not crash it**, and the node's idle
   reclamation problem disappears for the semester.

## 6. Results template

One row per model, from `bench.py`. Columns are Ollama's own timing fields; nothing is
estimated. `TTFT` is time to first token on the long prompt.

| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load (s) | Verdict |
|---|---|---|---|---|---|---|---|
| `qwen3.5:0.8b` | 1.0 GB | — | 177.2 | 37.9 | 22.7 | — | *Instant.* Answers in a blink and invents things (its log summary reported a sensor node that does not exist). Mechanics only. |
| `qwen3.5:4b` | 3.4 GB | 3.9 GB | 30.7 | 10.2 | 131.1 | 6.4 | *Usable.* Reading-speed chat; but two minutes to the first word on a 4,000-token prompt, and generation slows to 7.9 tok/s once the context is full. RAG and coding agents will feel that. |
| `qwen3:8b` | 5.2 GB | 6.7 GB | 15.4 | 6.3 | 260.4 | 122.5 | *Patient.* Reading speed on a short question, but four and a half minutes to the first word of the 4,000-token summary and 3.3 tok/s after it. Superseded by the 9B below. |
| `qwen3.5:9b` | 6.6 GB | 6.3 GB | 17.9 | 5.9 | 225.1 | 91.0 | *Patient, and the rung-3 pick.* Bigger than `qwen3:8b` and better in every column; the only 8B-class model that held 5 tok/s with a full context and finished the summary. |
| `qwen2.5-coder:7b` | 4.7 GB | 5.5 GB | 18.0 | 7.0 | 223.6 | 66.0 | *Patient.* Reads short prompts at 40 tok/s, twice the others; the same four minutes on the long one. The code model for Phase 4. |
| `qwen3:14b` | 9.3 GB | 10.9 GB | 8.8 | 3.7 | 456.6 | 90.3 | *Batch only.* Seven and a half minutes to the first word, 2.1 tok/s once the context is full, 10.6 GiB of RAM. Ask, go make tea. |
| `qwen3-coder:30b-a3b-q4_K_M` | 18.6 GB | 19.6 GB | 20.1 | 14.0 | 199.6 | 226.8 | *The headline, and the cautionary tale.* Fits, with 4.4 GiB to spare and no UI running. 14.5 tok/s on a short prompt — faster than the 4B — but 4.0 tok/s and 200 s to the first word once 4,000 tokens sit in the context, and four minutes to load. Best answers on the box; feed it short prompts. |

Measured 2026-09-02 on the demo node (Ollama 0.33.2, thinking off, `--ctx 8192` for the
4B row, 4096 for the 0.8B row; the long prompt is ≈ 4,000 tokens). The 4B model's memory
cost, loaded with that context, was 4.6 GiB by `free -h`. Two 4B runs agreed within one
percent.

Rungs 3 and 4 measured 2026-09-04, same settings, with `free -m` watched beside each
model: the 8B class costs 5.3–7.3 GiB loaded with an 8k
context, the 14B 10.6 GiB. The **Load** column is cold: with one model in memory at a
time, each load first unloads the last, and the weights came off the boot volume at
43–103 MB/s rather than out of the page cache. Budget a minute for a model switch.

Plus the non-model measurements: idle footprint (**0.67 GB** bare, measured; **1.5 GB** with Docker and the UI up and no model, measured 2026-09-06), UI footprint (**measured 2026-09-06**: Open WebUI idle at 0.73 GB with embedding offloaded to Ollama), TLS
outcome, ten-user queue, one coding-tool edit, one MCP tool call, one image (**measured
2026-09-04**: `gemma4:e4b` described a 273 KB photo correctly in `ollama run` — cat, colour,
eyes, the red strip behind it — in 76 s: 280 prompt tokens including the image at 18 tok/s,
523 tokens of answer at 8.6 tok/s with thinking on; 10 GiB used by `free -h` while loaded).

### The same battery on a resized node — 16 OCPU / 96 GB

**This is not the free tier, and the table above is still the one that applies to your
node.** On 2026-09-13 the demo node was resized in place (Plan B, T1.1) from 4 OCPU /
24 GB to 16 OCPU / 96 GB on trial credit, and the whole ladder was re-measured with
[`sld-battery.sh`](../examples/week11-self-hosted-ai/sld-battery.sh) — the same
`bench.py`, the same three prompts, `--ctx 8192`, thinking off, one model resident at a
time, and the page cache dropped before each model so that **Load** stays cold and
comparable with the 2026-09-04 column above.

| Model tag | Disk | RAM loaded | Prompt eval (tok/s) | Generation (tok/s) | TTFT, long prompt (s) | Load, cold (s) | Peak RAM | Load, warm (s) |
|---|---|---|---|---|---|---|---|---|
| `qwen3.5:0.8b` | 1.0 GB | 1.5 GB | 413.0 | 68.9 | 9.7 | 15.2 | 4.1 GiB | 3.6 |
| `qwen3.5:4b` | 3.4 GB | 3.9 GB | 101.4 | 23.4 | 39.6 | 47.5 | 6.9 GiB | 6.4 |
| `qwen2.5-coder:7b` | 4.7 GB | 5.5 GB | 67.3 | 19.2 | 59.9 | 65.7 | 7.5 GiB | 8.4 |
| `qwen3:8b` | 5.2 GB | 6.7 GB | 57.8 | 17.3 | 69.5 | 73.7 | 8.6 GiB | 7.9 |
| `qwen3.5:9b` | 6.6 GB | 6.3 GB | 61.2 | 14.2 | 65.6 | 91.4 | 9.5 GiB | 9.9 |
| `gemma4:e4b` | 9.6 GB | 9.6 GB | 103.4 | 20.4 | 39.6 | 57.2 | 7.2 GiB | 8.2 |
| `qwen3:14b` | 9.3 GB | 10.9 GB | 33.2 | 10.1 | 121.3 | 130.7 | 12.6 GiB | 13.4 |
| `gemma4:26b` | 18.6 GB | ⚠ 1.4 GB | 76.5 | 21.5 | 53.6 | 263.6 | 22.2 GiB | 23.6 |
| **`qwen3-coder:30b-a3b-q4_K_M`** | 18.6 GB | 19.6 GB | **70.7** | **33.5** | **56.8** | 262.0 | 20.6 GiB | 26.4 |

Measured 2026-09-13, Ollama 0.34.0, nine models, no failures. **Peak RAM** is the highest
`free -m` used figure from a sampler running every 15 s beside each model, which is why it
exceeds **RAM loaded** — it includes the OS and the page cache. **Load, warm** is a second
load of the same model straight out of page cache.

#### What four times the cores actually bought

| | 4 → 16 OCPU | parallel efficiency |
|---|---|---|
| Prompt eval (prefill) | **3.3–3.8×** | ≈ 90% |
| Generation (decode) | **2.3–2.7×** | ≈ 65% |
| Cold load from disk | **0.9× — slower** | n/a |

Prefill is matrix-matrix work and rides the extra cores almost linearly. Decode is
matrix-vector: it must read the weights once per token, so it runs into memory bandwidth
rather than arithmetic. Multiply each dense model's generation rate by its resident size
and they all land in a band of **89–116 GB/s regardless of which model it is** — and when
bytes-per-second stops depending on the model, that number is the machine, not the model.
That is the decode ceiling on this shape, and more cores will not move it. This is
hypothesis 5's territory reached from the other direction, and it is the reason a GPU's
value here is almost entirely in prefill.

Cold load went *backwards* (227 s → 262 s for the 30B; ≈ 73–84 MB/s either way) because it
is disk-bound, and sixteen cores cannot make a boot volume faster. What the extra 72 GB of
RAM does buy is the **warm** reload — 26.4 s instead of 262 s, a 9.9× cut. Model switching
stopped being expensive; first load did not.

#### The MoE wins outright, and the arithmetic says why

`qwen3-coder:30b-a3b-q4_K_M` generates at **33.5 tok/s** — 2.4× the best dense 8B-class
model and 1.4× the 4B daily driver, while being 30B-class. Its implied bandwidth is
657 GB/s, which this box cannot do. Run that backwards against the measured ~115 GB/s
ceiling and it is touching about **3.4 GB of its 19.6 GB per token, roughly 18%** — the
active-expert fraction plus the shared layers. It is not reading most of itself. That is
hypothesis 3 confirmed in its strong form, and it is the most useful row in this table:
30B-class answers, faster than the 4B, on a CPU.

#### Caveats, in order of how much they matter

- **16/96 is trial credit, not Always Free.** The allowance is 4 OCPU / 24 GB. The demo
  tenancy's trial ends about 10/1, so this table describes a machine that stops existing
  in this shape — see [`self-hosted-ai-kit-plan-b.md`](../docs/self-hosted-ai-kit-plan-b.md) §6.
  Nothing in the student-facing guide should be re-written around these numbers.
- `gemma4:26b`'s **RAM loaded** cell is wrong: Ollama's `/api/ps` reported 1.4 GB for a
  model whose sampled peak was 22.2 GiB. Marked rather than silently corrected, because
  the cell is what the API returned.
- The 0.8B is the one soft comparison here. Its 2026-09-02 row was taken at `--ctx 4096`
  and this one at 8192, so its 2.3× prefill ratio is not like-for-like. Every other row is.

## 7. Risks and known unknowns

| Risk | Likelihood | Handling |
|---|---|---|
| The MoE model does not fit alongside the UI (alone it leaves 4.4 GiB, measured 2026-09-04) | **measured 2026-09-06** | **Fits.** Peak 19.4 GB used, 4.5 GB available, UI flat at 735 MiB, no OOM kill, UI answering afterwards — the UI's 0.7 GB came out of page cache, not the model's margin. The real cost is the 4 m 36 s cold load, since the 4B and the 30B cannot both stay resident |
| Let's Encrypt rate-limits `sslip.io` | low–medium | DuckDNS fallback (free, one account) or Caddy internal CA; guide teaches whichever worked |
| Model names in this plan are stale by November | high | Ladder is by size class; the guide will say "the current ≈4B model" and name one at publish time |
| Students expose `:11434` to the internet | medium | Never in the main path; `OLLAMA_HOST=127.0.0.1` is set explicitly; the guide's check is that the public port *fails* |
| Students' chats end mid-sentence: the 4096 context default, then Qwen3.5's thinking eating the window | **hit 2026-09-06** | `OLLAMA_CONTEXT_LENGTH=8192` in the Phase 1 drop-in, and think (Ollama) → Off on the 4B in the UI's model settings (3b, step 7) |
| Docker install path differs (`docker.io` vs Docker's repo) | resolved 2026-09-06 | Ubuntu's `docker.io` + `docker-compose-v2` installed in 8 s and ran the kit; teach that one |
| Student is on a 2 OCPU / 12 GB foothold node (chapter 3's out-of-capacity advice) | medium | Rungs 1–3 still work; note the 12 GB variant of the budget table |
| Disk fills from a ladder of models | low | `ollama rm`; one model per class in the guide, the ladder is the demo's job |
| Oracle reclaims the demo node mid-experiment | low | Boot volume backup after Phase 0 and after Phase 3 |
| **The Always Free A1 allowance may be 2 OCPU / 12 GB after the trial** (the console on this tenancy said 4/24 on 2026-09-02, and the 4/24 node runs) | **unresolved, high impact.** As of 2026-09-03 Oracle's own pages disagree: the *Arm-Based Compute* reference says all tenancies "including paid and trial accounts" get 3,000 OCPU-hours (4/24); the *Always Free Resources* page says 1,500 (2/12) for Always Free tenancies; the *Promotion Expires* page still says "no more than 4 OCPUs and 24 GB". Press reports say the cut applies to Always Free tenancies and that Pay As You Go keeps 4/24. Against the cut: the instructor's second tenancy (ETK's build node) let its trial lapse, never upgraded, and still runs 4/24 as of 2026-09-03 | Stays ASK-OPERATOR[a1-allowance] in the Week 3 guide. The demo tenancy's trial ends about 10/1, before any student's. The first session found that the Limits page **cannot** decide it: the per-AD A1 rows read *Dynamic*, and the regional rows (16 / 96) are the trial's create ceiling, not the free allowance. What decides it is the Instances-list banner and whether the node is still **Running** at 4 / 24 after about 10/2; re-read both on 9/30. Chapter 3 does not change on documentation alone. Every rung in §4 must be re-measured at 12 GB (rungs 1–3 fit; 4 and 5 do not), the memory budget halves (§1's block, at 12 GB), and the day-25 shrink-or-pay decision in `docs/self-hosted-ai-kit-plan-b.md` §6 becomes mandatory for every student by Week 7 |

## 8. What lands in the repo afterward

- **`docs/self-hosted-ai.md`** — the Week 11 student guide, written from the proven run,
  in the voice and structure of `docs/oracle-ampere-node.md`: chapters, "you know this
  worked when…", "with your AI assistant" prompts, expert-shortcut boxes for llama.cpp
  and Tailscale, and a fallback box for the 12 GB foothold node.
- **`examples/week11-self-hosted-ai/`** — the kit, promoted from experimental to the
  Week 11 example: compose file, Caddyfile, `bench.py`, `client.py`, and the results
  table filled in from the demo node.
- **`docs/shot-list.md`** — a Week 11 section. Same capture rules, plus **one new
  redaction rule this kit introduces: the `sslip.io` hostname *is* the IP address,
  spelled with dashes.** It appears in the browser's address bar, in Caddy's logs, in
  `.env`, and in the certificate. Every frame that shows it must blur it, exactly as a
  raw address would be blurred. Also blur: Open WebUI account names and avatars, chat
  contents that mention a student, and the certificate details pane.
- **`ATTRIBUTION.md`** — no change needed; its self-hosted example becomes a real
  option. Possibly a footnote naming the exact tag a student would write.
- **A wiki page** mirroring the guide, as the Week 3 guide is mirrored.

## 9. The first session, in outline

The shape of it, in order, with the assistant explaining each command first:

1. Phase 0 entirely, including the console backup.
2. Phase 1 through `ollama run qwen3.5:0.8b --verbose`, then `/set nothink` and the same
   question. Screenshot the statistics blocks.
3. Pull `qwen3.5:4b` with `htop` open in a second terminal, run `bench.py` on both under
   `nohup`. Two rows in §6, and the `htop` pair (network-bound pull, CPU-bound run).
4. Stop. Push the two rows and the four screenshots (the limits page, the statistics
   blocks, the `htop` pair) to this branch. Everything else is the next evening.

**With your AI assistant** (the prompt the guide will open with):

> My cloud node is Ubuntu 24.04 on arm64 (aarch64) with 4 CPUs, 24 GB of RAM, no GPU,
> and about 140 GB of disk. I connect to it over SSH and it has a fixed public address.
> I want to run an open-source language model on it with Ollama, measure how fast it is,
> and later put a web chat interface in front of it. Give me one command at a time, tell
> me what each one does before I run it — especially anything with `sudo` or `curl … |
> sh` — and after each one tell me how to check it worked. I'm new to Linux.

---

*Every phase in this plan ends with something you can see. If the experiment finds one
that doesn't, that's a bug in the plan — fix it here before it becomes a bug in the guide.*
