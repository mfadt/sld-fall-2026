# Plan A, first session — the runbook for `profcarroll`

**Week 11 preparation · PSAM 5600 B, Fall 2026 · companion to `dossiers/self-hosted-ai-kit.md` §9**

<!--
STATUS: RUNBOOK for three evenings on the demo node. The first covers Plan A's Phase 0 and
Phase 1 and the first two rows of the results table; the second (Phase 2, steps 10–14)
fills the rest of the ladder and runs the first vision test; the third (Phase 3, steps
15–23) puts Open WebUI up behind the tunnel and stops before 3c, the first open door, on
purpose.

Everything here was checked against sources on 2026-09-03 before the node was touched:
the Ollama install script and its environment-variable list (from the ollama/ollama
repository), the model tags and sizes in Ollama's library, the Ubuntu 24.04 package
list, the Open WebUI configuration source, and Oracle's Free Tier documentation. What
was NOT checked is anything only the node can tell us — those are the MEASURE[...]
blanks below, same convention as the plan.

Fill the blanks in this file as you go, then paste the results into the plan's §6.
-->

The first evening is one sitting, roughly ninety minutes, most of it waiting for downloads;
the second (Phase 2) is about an hour, nearly all of it waiting for the benchmark; the third
(Phase 3, first half) is about forty minutes of clicking and window-switching. Every step
has a command, a sentence on what it does, and a **You know this worked when…** line.
Nothing here opens a port. You do all of it over the SSH connection you already have.

The division of labour is the one ETK's Track Manual calls bytes-to-atoms: the assistant
works in bytes — reads, checks, runs, reports — and a human decides at the moments that
reach the physical world: deploying to hardware, spending money, publishing. Nothing counts
as done until it shows on a surface you can see — here, a terminal and the console, later
a handheld's screen.

**How this run was done, and how the next one should be.** The first pass through this
runbook (2026-09-02) was run from a cloud session with no access to the laptop or the
node, so every command was pasted by hand and every result pasted back. That was worth
doing exactly once: it is how a beginner works in Week 3, and it is why the fallback boxes
below know what the screen shows when things go wrong. It is not the method. The
professional way — and the course's endgame — is a local assistant session with SSH access
to the node, where the assistant reads outputs and runs the checks itself and the student
directs, judges, and approves the three thresholds above. Do the second evening that way.

Two things to do in the **console** before you SSH in, and the first one settles the open
question that hangs over the whole Week 3 guide.

## Before you connect

### 0.1 — Read the A1 limit off your own tenancy

The question is still open, and the sources disagree, so read it off your own tenancy
rather than off anyone's summary. What was on the table on 2026-09-03:

- **This tenancy's console, 2026-09-02** (frame 35): *"Each tenancy gets the first 3,000
  OCPU hours and 18,000 GB hours per month for free … (equivalent to 4 OCPUs and 24 GB
  of memory)."* The demo node was created at 4 / 24 and is running.
- **Oracle's docs disagree with each other.** The *Arm-Based Compute* reference says all
  tenancies *"including paid and trial accounts"* get 3,000 OCPU-hours and 18,000
  GB-hours; the *Always Free Resources* page says 1,500 and 9,000, *"equivalent to
  2 OCPUs and 12 GB"* for an Always Free tenancy; and the *What Happens When the
  Promotion Expires* page keeps the old sentence — *"before your trial ends, ensure that
  you have no more than 4 OCPUs and 24 GB"*. All three also say that a tenancy with more
  A1 than an Always Free tenancy is allowed has *all* its A1 instances disabled, then
  deleted after 30 days, unless it upgrades to a paid account.
- **Press reports** (InfoQ, Linuxiac, July–August 2026) say the Always Free figure was
  halved on 2026-06-15 and over-limit Always Free instances terminated from 2026-08-18,
  and that Oracle support has told some customers Pay As You Go tenancies keep 4 / 24.
- **A lapsed trial that kept 4 / 24.** The instructor runs a second tenancy — the build
  node that ETK's `forge.sh` compiles kernels, drivers and emulators on, see
  `github.com/mercurious/etk` — whose 30-day trial has expired, with the $300 credit
  unspent and no upgrade. Its 4 OCPU / 24 GB instance is still there (confirmed
  2026-09-03). MEASURE[lapsed-4-24]: record the date that trial ended and, today,
  `nproc` and `free -h` on that node: `________`. If the trial ended after 2026-08-18,
  this is the strongest evidence on the table, and it says the cut has not reached a
  lapsed trial tenancy.

The reading that fits all of it: **trial and paid tenancies see 4 / 24, and at least one
lapsed trial still does.** Documentation alone cannot settle it; two tenancies of our own
can. The demo tenancy's trial ends on or about **10/1**, a week or more before any
student's, which makes this node the canary. Until then, read what the console says the
limit is:

#### Finding the Limits page

The page is called **Limits, Quotas and Usage**, and it is not under Compute, where you
would look for it. Three ways in; the first is the one to teach, because it works no
matter how the menus are arranged this month:

1. **The search box.** The dark bar at the top of every console page has a search field
   reading *Search resources, services, documentation, and Marketplace* (frame 35 shows
   it). Click it, type `limits`, and in the results pick **Limits, quotas and usage**
   under **Services**. This is the console's own shortcut for anything you cannot find;
   it is worth learning for its own sake.
2. **The address bar.** Type `cloud.oracle.com/limits` and sign in if asked. The console
   adds your region to the address by itself (tested 2026-09-02: it lands on the page).
3. **The menu.** The three stacked lines at the top left → scroll the menu to
   **Governance & Administration** → under **Tenancy Management** → **Limits, quotas and
   usage**. This is the path Oracle's own documentation gives; it is the longest of the
   three and the menu's section names have moved before.

**You know you are there when…** the page heading reads **Limits, quotas and usage**, the
left-hand panel shows **Tenancy Management** with that entry highlighted, and under a
**Filters** tab three rows read **Service**, **Scope** and **Compartment** — each with a
dash beside it, and a table underneath saying **No items to display**. That empty table
is normal: nothing shows until you set the filters, and the filters are not on the page.
They are behind the **Edit filters** button on the right.

#### Reading it

1. Click **Edit filters**. A panel opens with three dropdowns.
2. **Service** — choose **Compute**.
3. **Scope** — A1 limits are set **per availability domain**, so choose the one your
   instance lives in (**AD-1** on the demo node, per frame 35), not a regional scope.
4. **Compartment** — leave it on the tenancy root, which is normally preselected.
5. Apply the panel. The table fills with dozens of Compute rows, one per shape family.
6. In the **Search and Filter** box above the table, type `standard-a1` and press
   **Search**. (Not just `A1`: that also matches the A10 and A100 GPU rows, and the table
   sorts by limit name, so the rows you want end up far down the list.) Three rows come
   back; ignore the DVH one. The two you came for:
   - **Cores for Standard.A1 based VM and BM instances** (`standard-a1-core-count`)
   - **Memory for Standard.A1 based VM and BM instances** (`standard-a1-memory-count`)

Each row has three columns: **Service Limit** (what the tenancy may have), **Usage**
(what it has), and **Available** (the difference). Write down all three for both rows.

**What the demo tenancy showed on 2026-09-02:** Usage **4** and **24** — and Service
Limit and Available both reading **Dynamic**, not a number. On a trial tenancy Oracle
does not publish a fixed A1 limit here; the ceiling is enforced somewhere this page does
not show. So this page records what you *use*, and proves you can find the console's
limits at all, but it cannot by itself say whether the tenancy will be held to 4 / 24 or
2 / 12 after the trial. That makes the 9/30 re-read below, and the lapsed-trial tenancy
above, the two tests that count.

The little ▸ beside each of the two rows expands it. On 2026-09-02 it read: *"This limit
applies to a single availability domain. Change the scope to see the regional limit:
standard-a1-core-regional-count. Dynamic Limits automatically adjust as your tenancy
grows."* So there is one more place to look: **Edit filters → Scope → the regional
entry** (the region name with no AD suffix) → **Update**, search `standard-a1` again, and
read `standard-a1-core-regional-count` and `standard-a1-memory-regional-count`.

MEASURE[a1-regional-rows], 2026-09-02: cores limit / usage / available: `16 / 4 / 12` ·
memory (GB): `96 / 24 / 72`.

**What that means.** The regional rows carry a real number, and it is not the free
allowance. The **service limit** is the most A1 this tenancy may *create* — on a trial, 16
OCPU and 96 GB, on credit, with no upgrade. The **Always Free allowance** is a billing rule
about what is *free*, and it lives in the Instances-list banner (frame 35), not on this
page. So this page cannot show 4 / 24 versus 2 / 12 and never will; what it shows is that
the ceiling students hit is the chapter 3 capacity lottery, not a quota. It also closes
Plan B's second open question: a trial tenancy can resize the node up to 16 / 96 without
leaving the trial (`docs/self-hosted-ai-kit-plan-b.md` §1, §7).

Take a screenshot with both rows in frame. Redact the tenancy name — it appears in the
**Compartment** filter row as *name (root)* — the tenancy-specific prefix in the **Scope**
row, and any OCIDs, per `docs/shot-list.md`.

![The Limits, quotas and usage page filtered to standard-A1: the cores row reads Dynamic / 4 / Dynamic and the memory row Dynamic / 24 / Dynamic; the compartment name is redacted](images/ch-w11-limits-a1.png)

MEASURE[a1-limit-rows], 2026-09-02: cores limit / usage / available: `Dynamic / 4 / Dynamic` ·
memory (GB): `Dynamic / 24 / Dynamic`. Re-read on 9/30: `________`

**You know this worked when…** you have the two rows written down with today's date,
and a calendar reminder for **9/30** to read them again and check that the instance is
still **Running** and still **4 / 24** on the Instances list. If the rows read a number
instead of *Dynamic* on any day, that number is the answer; if they read *Dynamic* on 9/30
and the node is still up on 10/2, the tenancy has crossed the line intact, which is the
result that matters. Do not change chapter 3 of the Week 3 guide on tonight's evidence;
change it on the October reading.

### 0.2 — Back up the boot volume

The "make the replacement before you remove the original" habit from chapter 4, applied
to a disk. The free tier includes five backups. Take one now, before anything is installed,
so the whole experiment can be undone.

A backup is made **from the boot volume's own page**, so go to the volume, not to the
backups list. Two routes to the volume:

- **Menu → Storage → Block Storage → Boot Volumes** → click your volume's **name** (the
  row of about 145 GB); or
- **Compute → Instances → your instance → Storage tab → Boot volume** → click its name.

The volume's page opens on its **Details** tab, under two amber warnings — one of them
saying the volume has not been backed up in the last 7 days, which is the console asking
you to do this step. Beside the volume's name sit two chips, **Available** and
**Always Free**; the second is your receipt that the disk costs nothing. In the tab row
under the warnings — **Details · Attached instances · Backups · Clones · Replicas ·
Monitoring · Tags** — click **Backups**, then **Create boot volume backup** (the **Actions**
menu at the top right offers the same). Name it `before-ai-kit`, type **Full**.

> **The decoy:** **Storage → Block Storage → Boot Volume Backups** is a *list* of backups
> that already exist. On a fresh tenancy it says **No items to display** and has no
> create button. That is not where you make one; it is where you will see it afterwards.

**You know this worked when…** the backup row reads **Available**. It takes a few minutes;
you can start step 1 while it runs, but do not install anything (step 3) until it is done.

---

## Phase 0 — Baseline

### 1 — Connect and record what the machine is

```bash
ssh mynode
```

`mynode` is the name from chapter 6, step 6.1 of the Week 3 guide. If you skipped that
step, `ssh ubuntu@<your-reserved-ip>` works just as well tonight — but do step 6.1 first
if you can spare a minute, because every later command in this runbook, and the SSH
tunnels in Phase 3, are written against that name.

<details>
<summary><strong>Permission denied (publickey)</strong> — you have more than one key</summary>

This bit the demo run. Once you own two nodes (or two tenancies) you own two keys, and
`ssh` offers its default key first, not the one you gave *this* node's wizard. Find out
what you have and what was offered (typing your real address in place of
`<your-reserved-ip>`, brackets and all removed — `bash: syntax error near unexpected
token` means the brackets went in):

```bash
ls -l ~/.ssh/*.pub
ssh -v ubuntu@<your-reserved-ip> 2>&1 | grep -E 'Offering|Trying private key|Authentications that can continue'
```

The `ls` alone is often enough: the key whose date matches the evening you built this
node is the one. Connect with it named explicitly, `ssh -i ~/.ssh/<that-key>
ubuntu@<your-reserved-ip>`, and make it permanent with one `Host` block per node in
`~/.ssh/config`, each pinned to its own key. The block is **text for a file on your
laptop**, not commands — typed at a prompt it produces `Host: command not found`, which
is how the demo run learned this. Run this on the **laptop**, at the `dave@laptop:~$`
kind of prompt, not on the node; it appends the block to the file, creating it if needed:

```bash
mkdir -p ~/.ssh && cat >> ~/.ssh/config <<'EOF'
Host mynode
    HostName <your-reserved-ip>
    User ubuntu
    IdentityFile ~/.ssh/<key-for-this-node>
    IdentitiesOnly yes
EOF
```

`IdentitiesOnly yes` stops `ssh` trying every key it can find, which some servers punish
by closing the connection after a few wrong offers. Two nodes means two blocks with two
names; that is the whole system for managing two accounts, and it fits in one file.

**You know this worked when…** `ssh mynode` lands on the `ubuntu@…:~$` prompt with no
`-i` and no address typed.
</details>

Then, on the node — `tee` prints each command's output *and* saves a copy to a file, so
the numbers survive the evening:

```bash
{ uname -m; nproc; lscpu | grep -E 'Model name|Flags'; free -h; df -h /; } | tee ~/phase0-baseline.txt
```

What it does: architecture, core count, the processor's name and instruction flags,
memory, and disk — the five numbers §1 of the plan is built on.

**You know this worked when…** `uname -m` prints `aarch64`, `nproc` prints `4`, `free -h`
shows about `23Gi` total, and `df -h /` shows a `140G` disk with about `137G` free. If
`nproc` prints `2`, you are on a 12 GB node — read the box at the end of this file before
going on.

Demo node, 2026-09-02: `aarch64`, `4`, **Neoverse-N1**, `23Gi` total with `672Mi` used,
`/dev/sda1` 140G with 137G free — and **swap 0B**. No swap is worth knowing before
Phase 5: a model that does not fit will be killed cleanly by the kernel, not thrash the
disk for an hour, so "does not fit" will be a fast, honest answer. Leave it that way for
this runbook; the Week 12 guide adds swap in its Part 1, Step 1.3, once a model is going
to stay loaded for hours with a coding tool on top of it.

Now the one flag check that decides a later A/B test:

```bash
lscpu | grep -o -E 'asimddp|i8mm|sve' | sort -u
```

**You know this worked when…** it prints exactly one line, `asimddp`, and neither `i8mm`
nor `sve`. That confirms §1's claim about the Neoverse N1 and means the `Q4_0`
dot-product path is the one worth testing in Phase 5.

MEASURE[cpu-flags], 2026-09-02: `asimddp` — and neither `i8mm` nor `sve`. Confirmed.

### 2 — Confirm the firewall is still the Week 3 firewall

```bash
sudo iptables -L INPUT -n --line-numbers
```

**You know this worked when…** there are **five** rules and rule 5 is `REJECT`. This is the
"list" half of list-change-list, taken before anything changes. Nothing in this runbook
should alter it.

### 3 — Updates, and the automatic-updates check

```bash
sudo apt update && sudo apt upgrade -y
```

What it does: refreshes the package index, then upgrades everything. On a fresh node this
is a few minutes. If it ends by mentioning a kernel, check whether a reboot is wanted:

```bash
[ -f /var/run/reboot-required ] && echo "reboot needed" || echo "no reboot needed"
```

If it says reboot needed: `sudo reboot`, wait a minute, `ssh mynode` again. The reserved IP
and everything on the disk survive a reboot (chapter 6's table).

Then the tools this plan uses:

```bash
sudo apt install -y unattended-upgrades htop curl git build-essential
```

Ubuntu's cloud image already ships `unattended-upgrades` switched on. Rather than
reconfigure it (the plan's `dpkg-reconfigure` opens a dialog that a beginner will not
expect), verify it:

```bash
cat /etc/apt/apt.conf.d/20auto-upgrades
```

**You know this worked when…** both lines end in `"1";` — package lists update daily and
security upgrades install themselves. If either reads `"0"`, run
`sudo dpkg-reconfigure -plow unattended-upgrades` and answer **Yes** in the dialog.

### 4 — Idle footprint, before anything else runs

```bash
free -h | tee -a ~/phase0-baseline.txt
```

MEASURE[idle-footprint-os]: used, with nothing but the OS: `672Mi` before updates,
`689Mi` after (2026-09-02; the plan estimated 0.6 GB).

**Phase 0 is done when…** the backup shows **Available** in the console, the baseline file
has the five numbers, the firewall has five rules, and the automatic-updates file says `1`
twice.

---

## Phase 1 — Ollama and the first model

### 5 — Download the installer and read it before running it

Chapter 7 told students to question any `curl … | sh`. So this step has **two halves**:
download the script to a file and *look* at it, then, as a separate command, *run* it.
Nothing executes in the first half. That is not the step failing; that is the step.

```bash
curl -fsSL https://ollama.com/install.sh -o ~/install-ollama.sh
less ~/install-ollama.sh
```

`less` is a viewer: space pages down, `q` quits, and `/` followed by a word searches for it
(`n` jumps to the next match). Four things to find, in this order — `/aarch64`,
`/useradd`, `/ollama.service`, `/127.0.0.1` — and here is what each one is, as read on
2026-09-03:

- detects the architecture — `aarch64` becomes `arm64` — and downloads
  `ollama-linux-arm64.tar.zst` (falling back to `.tgz`) from ollama.com, unpacking it under
  `/usr/local`;
- creates a system user `ollama` with home `/usr/share/ollama` (which is where models will
  live: `/usr/share/ollama/.ollama/models`);
- writes `/etc/systemd/system/ollama.service` running `ollama serve` as that user, then
  enables and starts it;
- **does not** touch the firewall, and the API listens on `127.0.0.1:11434` — the script's
  own last line says so.

It also looks for GPUs it will not find here, which is most of its length.

**You know this worked when…** you have seen the `useradd`, the systemd unit, and the
final `127.0.0.1:11434` line with your own eyes. Then:

```bash
sh ~/install-ollama.sh
```

**You know this worked when…** the script ends with the line saying the API is available at
`127.0.0.1:11434`, followed by *"Install complete"* and a **WARNING: No NVIDIA/AMD GPU
detected. Ollama will run in CPU-only mode.** That warning is correct, not a problem: it
is the script noticing what §1 of the plan already said. Then:

```bash
systemctl status ollama --no-pager | head -5
curl -s http://127.0.0.1:11434/api/version; echo
```

shows `active (running)` and a JSON version string.

MEASURE[ollama-version], 2026-09-02: `0.33.2`, installed and `active (running)` on the
first try, about a minute end to end.

### 6 — Pin the service to this machine

The plan's Phase 1 lists five environment settings. **One of them does not exist**:
`OLLAMA_NUM_THREADS` is not among the variables Ollama reads (the full list is in
`envconfig/config.go` in its repository; blogs that name it are wrong). Ollama sizes its
thread count from the physical cores on its own — four, here — so nothing is lost by
dropping it, and a per-request `num_thread` option exists if the A/B test in Phase 5 ever
wants to change it.

The plan also uses `systemctl edit`, which opens an editor with a template in it and
silently discards anything typed in the wrong half of the file. Write the drop-in
directly instead:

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
sudo systemctl daemon-reload && sudo systemctl restart ollama
```

What it does: localhost only (the default already, now written down so nobody "fixes"
it), one request at a time, one model in memory at a time, and a loaded model stays warm
for half an hour so the second question is not a cold start. (The context line joined the
block on 2026-09-06, after step 22 found the 4096 default; a node set up before that gets it
with `sudo systemctl edit ollama`.)

**This block is the chat profile, and it is the one every number in the plan's §6 was
measured at.** A coder tool is a different machine: it needs a 64k window, a quantized KV
cache, swap underneath it, and a smaller model to fit inside it. Do not merge the two
blocks. `OLLAMA_CONTEXT_LENGTH` is service-wide, so raising it here would ask rung 5 to load
at a 64k context and take the node down. The coder profile — and the four hours of OOM
kills that produced it, on 2026-09-10 — is in [`node-harness.md`](../dossiers/node-harness.md) §2.1
and §3.1.

```bash
systemctl cat ollama --no-pager
ss -ltn | grep 11434
```

**You know this worked when…** the first command prints the unit file and, below it, a
line naming `override.conf` followed by your four `Environment=` settings; and the second
shows `127.0.0.1:11434` — not `0.0.0.0:11434` or `*:11434`. (An earlier draft used
`systemctl show ollama -p Environment`, which the terminal cuts off at the right edge with a
`>` before it reaches your settings. `systemctl cat` shows the file instead.)

Demo node, 2026-09-02: the drop-in printed with all four lines under the stock unit
(which runs `ollama serve` as its own `ollama` user, `Restart=always`), and
`LISTEN … 127.0.0.1:11434` — localhost only, confirmed. Without `--no-pager` the first
command opens a viewer that ends in `lines 1-22/22 (END)`; `q` leaves it.

### 7 — The first model, in the terminal

```bash
ollama pull qwen3.5:0.8b
```

That tag exists and is **1.0 GB** in Ollama's library (checked 2026-09-03). On the demo
node it arrived at 475 MB/s — a few seconds, not the minute the plan allowed. The data
center's network is one of the things you are paying nothing for.

```bash
ollama run qwen3.5:0.8b --verbose
```

Ask it something short and real — *"In two sentences, what is a firewall?"* — and read the
answer. Then read the block of statistics printed under it. The two lines that matter:

```
prompt eval rate:     ___ tokens/s     ← how fast it reads
eval rate:            ___ tokens/s     ← how fast it writes
```

**Screenshot this block.** It is the Phase 1 frame for the Week 11 guide. Blur the
hostname suffix in the prompt and any address, per the shot list.

One thing to know about this model family: Qwen 3.5 *thinks* before it answers, and the
thinking tokens count in `eval rate`. Type `/set nothink` at the `>>>` prompt and ask the
same question again to see the difference in wall time; the tokens-per-second number
should barely move, which is the point — it measures the machine, not the model's mood.
`/bye` leaves the chat.

MEASURE[first-tok-s], demo node 2026-09-02, *"In two sentences, what is a firewall?"*:

| | thinking on | `/set nothink` |
|---|---|---|
| total duration | **1m17.9s** | **1.57s** |
| prompt eval | 19 tok @ 163.9 tok/s | 99 tok @ 256.2 tok/s |
| eval (generation) | **2,766 tok** @ 35.6 tok/s | 44 tok @ 38.3 tok/s |

Read the two rows together: the machine ran at the same speed both times, and the
77-second answer was 2,766 tokens of deliberation about a two-sentence question. That is
the frame to show a class — *this is what "thinking" costs, and it is the model's habit,
not the computer's limit*. Generation at 35–38 tok/s beat the plan's 20–30 estimate for
this rung. It also decides a benchmark setting: `bench.py` now runs with thinking **off**
by default, because a 300-token answer cap would otherwise be spent before any answer
began; `--think` turns it back on.

**You know this worked when…** a model answered you, on your own machine in a data
center, over SSH, with no port opened, and `ollama list` shows one row.

### 8 — The second model and the benchmark

```bash
ollama pull qwen3.5:4b
```

**3.4 GB** in the library — the plan's ladder said 2.3–3 GB for this rung; the plan is
corrected. A few minutes.

While it downloads, open a second terminal, `ssh mynode`, and run `htop`: the pull is
network-bound and the cores are idle. Screenshot it. Leave `htop` open for the run.

Now the benchmark script. It is in this repo, not on the node, and the repo is private,
so copy it over from your laptop. **Read your prompt before you type.** `ubuntu@instance-…`
is the node; `you@your-laptop` is the laptop. The next two commands are laptop commands —
on the node they fail with *"not a git repository"* and *"No such file or directory"*,
which is how the demo run learned to look at the prompt first. In a second terminal on
the laptop, `cd` into your clone of the class repo, make sure it is current, and copy:

```bash
git pull
scp examples/week11-self-hosted-ai/bench.py mynode:~/
```

(No `mynode` yet? `scp -i ~/.ssh/<key-for-this-node> examples/week11-self-hosted-ai/bench.py ubuntu@<your-reserved-ip>:~/`.)

**You know this worked when…** `scp` prints a one-line progress bar ending in `100%`, and
back in the node's window `ls -l ~/bench.py` shows the file.

Back on the node:

```bash
python3 --version
nohup python3 ~/bench.py qwen3.5:0.8b qwen3.5:4b > ~/bench.log 2>&1 &
tail -f ~/bench.log
```

`nohup … &` runs the benchmark in the background, immune to the window closing or the
connection dropping, and writes everything to `~/bench.log`; `tail -f` watches that file
live. The demo run learned this the usual way: a foreground run died with the window
partway through the 4B model. When the markdown rows appear at the bottom, `Ctrl` + `C`
stops the watching (the run is already finished). This is the same habit ETK's forge
uses for builds that outlive an SSH session.

What it does: for each model, one warm-up call (that is the **Load** column), then three
fixed prompts — short, code, and a ≈ 4,000-token log to summarize — reading Ollama's own
nanosecond timing fields, never a stopwatch. It prints progress to the terminal as it
goes, appends the raw JSON to `~/results/bench.jsonl`, and ends with two markdown rows.
Expect the 4B model's long prompt to take a minute or two; that *is* the measurement.

While the 4B model is running, in the `htop` terminal: all four cores pinned. Screenshot
it — the pair with the download frame is the "network-bound versus CPU-bound" lesson.

```bash
free -h; ollama ps
```

MEASURE[ram-per-model], 4B loaded, 2026-09-02: `free -h` used **5.3Gi** (against 0.7Gi
idle, so ≈ 4.6 GiB for the model and its 8,192-token context) with 18Gi still available;
`ollama ps` reports **3.9 GB**, `100% CPU`, context `8192`, and *"28 minutes from now"* —
the 30-minute keep-alive from step 6, seen working. Ten tokens a second, both runs, within
a percent of each other: a student's number can be compared with this one.

**You know this worked when…** the script's last two lines are markdown table rows with a
number in every column but the last, and `~/results/bench.jsonl` has six lines.

Demo node, 2026-09-02, `qwen3.5:0.8b`, thinking off, Python 3.12.3:

```
short  in    29 tok @  196.9 tok/s   out   78 tok @  37.7 tok/s   ttft    0.1s   wall    2.2s
code   in    47 tok @  215.9 tok/s   out  300 tok @  38.0 tok/s   ttft    0.2s   wall    8.1s
long   in  4018 tok @  177.2 tok/s   out   78 tok @  31.2 tok/s   ttft   22.7s   wall   25.2s
```

`qwen3.5:4b`, same run, first two prompts (the run stopped before the long one; the
re-run is below):

```
short  in    29 tok @   30.6 tok/s   out   96 tok @  10.2 tok/s   ttft    0.9s   wall   10.4s
code   in    47 tok @   30.9 tok/s   out  300 tok @  10.0 tok/s   ttft    1.5s   wall   31.4s
```

Ten tokens a second — inside the plan's 8–12 estimate for the rung-2 daily driver — and
prompt reading at 31 tok/s, which puts a 4,000-token prompt about two minutes from its
first word. The detached re-run at `--ctx 8192` finished the job:

```
short  in    29 tok @   30.5 tok/s   out   94 tok @  10.3 tok/s   ttft    1.0s   wall   10.1s
code   in    47 tok @   31.0 tok/s   out  300 tok @  10.1 tok/s   ttft    1.5s   wall   31.2s
long   in  4018 tok @   30.7 tok/s   out  300 tok @   7.9 tok/s   ttft  131.1s   wall  168.9s
| `qwen3.5:4b` | 3.4 GB | 3.9 GB | 30.7 | 10.2 | 131.1 | 6.4 | |
```

**131 seconds to the first word** on the long prompt, and generation down from 10 to 7.9
tok/s once 4,000 tokens of context sit behind every new one. That row is hypothesis 1 of
the plan, measured, and it is the number the Week 11 guide should put in front of anyone
planning to point a coding agent at this box.

Two things to read off the 0.8B rows. First, the plan's hypothesis 1 is already visible at rung 1:
this model *writes* at 38 tok/s but needed 22.7 s to *read* a 4,000-token prompt. Second,
that run caught a bug: the "long" prompt is ≈ 4,000 tokens, not the 2,000 the script
claimed, and with the context window at 4,096 only 78 output tokens fit before it was
full. The prompt-eval and TTFT columns are unaffected, which is what the table takes from
that prompt; `bench.py` now defaults to `--ctx 8192` and flags a full window.

### 9 — Record, then stop

Paste the two rows into `dossiers/self-hosted-ai-kit.md` §6, replacing the empty rows for
`qwen3.5:0.8b` and `qwen3.5:4b`, and fill the verdict column in your own words: *instant*
or *usable*, and for what. Add the two `MEASURE` values from steps 1 and 4 to §1 (the
idle-footprint line) and the CPU flags line. Commit the four screenshots to
`docs/images/` as `ch-w11-limits-a1.png` (from step 0.1), `ch-w11-verbose-stats.png`,
`ch-w11-htop-pull.png`, `ch-w11-htop-run.png`, add four rows to the shot list, and push
to this branch.

Everything else in the plan is the next evening. In particular: **do not open ports
tonight.** Phase 3 starts with an SSH tunnel and nothing opened, and that is a different
sitting.

**The session is done when…** the plan's §6 has two measured rows, the shot list has four
new frames, and the node's firewall still lists five rules ending in `REJECT`.

## Phase 2 — The ladder

The second evening, and the first one run the way the introduction says the course wants
it run: a local assistant session on the laptop with `ssh` to the node in its hands,
reading the node's outputs itself, the human watching and deciding. Nothing below needed
a paste. Nothing below opens a port; the firewall check from step 2 still shows five
rules ending in `REJECT` at the end of it. Budget: about an hour of downloads and
benchmark, of which you type for two minutes.

### 10 — Pull rungs 3 and 4

```bash
for m in qwen3:8b qwen2.5-coder:7b qwen3:14b; do ollama pull $m; done
```

What it does: three downloads back to back — **5.2 GB**, **4.7 GB** and **9.3 GB** in the
library (the plan's ladder said ≈ 9 GB for the 14B; close enough). Type it as written;
the assistant ran it detached under `nohup` with the output going to `~/pull.log`, the
habit from step 8, so that its own connection could drop without costing a download.

Demo node, 2026-09-03: the 8B arrived in **24 s** (≈ 220 MB/s), the coder model in 70 s,
the 14B in **2 min 18 s** (≈ 67 MB/s) — slower per byte than step 5's 475 MB/s, which is
Ollama's registry serving big blobs, not your node. If you want to see the network-bound
half of the `htop` pair again, this is the pull to watch; the frame from step 8 already
covers it.

A fourth pull the plan did not list, added on the night because the library grew: the
qwen3.5 family — rungs 1 and 2 above — now has a **9B at 6.6 GB**. Same family up and down
the ladder makes the comparison cleaner, so:

```bash
ollama pull qwen3.5:9b
```

**You know this worked when…** `ollama list` shows six rows, and `df -h /` shows about
**33G** used and **107G** free — models are now the biggest thing on the disk, and the
disk does not care.

### 11 — Benchmark the ladder, detached

```bash
nohup python3 ~/bench.py qwen3:8b qwen2.5-coder:7b qwen3:14b qwen3.5:9b > ~/bench.log 2>&1 &
tail -f ~/bench.log
```

Same script, same three prompts, same `--ctx 8192` default as step 8. **Expect about
thirty-five minutes** for the four models (33 min 41 s on the demo node); the 14B's long
prompt alone is nine of them. The assistant also left a sampler running beside it —
`free -m` and `ollama ps` every fifteen seconds into `~/mem.log` — so the *RAM loaded*
column comes from the kernel's view as well as Ollama's. That is worth folding into
`bench.py` some day; for now it is a loop, started before the benchmark:

```bash
( while :; do echo "$(date -u +%T) $(free -m | awk '/Mem:/{print "used="$3"M"}') | $(ollama ps | tail -n +2)"; sleep 15; done ) > ~/mem.log 2>&1 &
```

Demo node, 2026-09-03/04, Ollama 0.33.2, thinking off, `--ctx 8192`:

```
qwen3:8b
short  in    33 tok @   20.6 tok/s   out   69 tok @   6.4 tok/s   ttft    1.6s   wall   12.4s
code   in    51 tok @   20.2 tok/s   out  300 tok @   6.3 tok/s   ttft    2.5s   wall   50.4s
long   in  4022 tok @   15.4 tok/s   out  137 tok @   3.3 tok/s   ttft  260.4s   wall  302.1s

qwen2.5-coder:7b
short  in    46 tok @   40.2 tok/s   out   83 tok @   7.0 tok/s   ttft    1.1s   wall   13.0s
code   in    64 tok @   33.7 tok/s   out  300 tok @   6.9 tok/s   ttft    1.9s   wall   45.5s
long   in  4035 tok @   18.0 tok/s   out  102 tok @   4.3 tok/s   ttft  223.6s   wall  247.3s

qwen3:14b
short  in    33 tok @   10.9 tok/s   out   68 tok @   3.7 tok/s   ttft    3.0s   wall   21.3s
code   in    51 tok @   11.2 tok/s   out  181 tok @   3.6 tok/s   ttft    4.6s   wall   55.1s
long   in  4022 tok @    8.8 tok/s   out  150 tok @   2.1 tok/s   ttft  456.6s   wall  528.8s

qwen3.5:9b
short  in    29 tok @   16.9 tok/s   out  105 tok @   5.9 tok/s   ttft    1.7s   wall   19.6s
code   in    47 tok @   17.2 tok/s   out  300 tok @   5.8 tok/s   ttft    2.7s   wall   54.3s
long   in  4018 tok @   17.9 tok/s   out  300 tok @   5.0 tok/s   ttft  225.1s   wall  285.4s

| `qwen3:8b`         | 5.2 GB | 6.7 GB  | 15.4 | 6.3 | 260.4 | 122.5 | |
| `qwen2.5-coder:7b` | 4.7 GB | 5.5 GB  | 18.0 | 7.0 | 223.6 |  66.0 | |
| `qwen3:14b`        | 9.3 GB | 10.9 GB |  8.8 | 3.7 | 456.6 |  90.3 | |
| `qwen3.5:9b`       | 6.6 GB | 6.3 GB  | 17.9 | 5.9 | 225.1 |  91.0 | |
```

MEASURE[ram-per-model], 2026-09-04, peak `free -m` *used* while each model answered the
long prompt, against **0.74 GiB** idle before the run:

| Model | `ollama ps` says | `free` used, peak | Cost of the model + 8k context |
|---|---|---|---|
| `qwen3:8b` | 6.7 GB | 7.29 GiB | ≈ 6.5 GiB |
| `qwen2.5-coder:7b` | 5.5 GB | 6.07 GiB | ≈ 5.3 GiB |
| `qwen3:14b` | 10.9 GB | 11.35 GiB | ≈ 10.6 GiB |
| `qwen3.5:9b` | 6.3 GB | 8.09 GiB | ≈ 7.3 GiB |

The two views agree to within the context cache — except the 9B, whose cache Ollama
undercounts by a gigabyte — and every model leaves more than 12 GiB free on a 24 GB node.
The 12 GB box at the end of this file would run rung 3 with 3–5 GiB to spare and the 14B
with nothing.

Four things to read off the rows.

**The 8B class is the last one that answers at reading speed** — 6.4 and 7.0 tok/s on the
short prompts — and it is already *Patient*: four minutes to the first word of the log
summary, prompt-eval at 15–18 tok/s, and generation *halved* (3.3, 4.3 tok/s) once 4,000
tokens sit in the context. Hypothesis 1 holds at every rung and gets worse with size.

**The newer family wins its weight class.** `qwen3.5:9b` is bigger than `qwen3:8b` and
beats it in every column: 17.9 against 15.4 tok/s reading the long prompt, 5.0 against
3.3 tok/s writing with a full context, and it was the only rung-3 model that produced all
300 tokens of the summary. The plan's rung-3 pick should be the 9B, and the ladder's
"check the library the week before class" rule is why: a newer generation at the same
size is worth more than a smaller file.

**The coder model reads short prompts twice as fast as `qwen3:8b`** (40 vs 21 tok/s) at
the same generation rate — architecture, not size; on the long prompt they converge.

**The 14B is the ladder's floor.** 3.7 tok/s on short prompts, 2.1 once the context is
full, and seven and a half minutes (456.6 s) to the first word of the log summary, at
10.6 GiB of RAM. *Batch only*, as the ladder predicted.

And one column that surprised the run: **Load**. Step 8 loaded the 4B in 6.4 s; tonight
every model took one to two minutes (122 s for the 8B, 66–91 s for the rest). Two reasons,
both worth a sentence in the guide. `OLLAMA_MAX_LOADED_MODELS=1` means each load first
*unloads* the previous model, and the weights came cold off the boot volume: 5.2 GB in
122 s is 43 MB/s, which is what a free-tier block volume reads at when the file is not
already in the page cache. After step 8's pull the 4B *was* in the cache, so it loaded in
seconds. In practice: the first question after switching models costs a minute, the
thirty-minute keep-alive from step 6 is what makes the second question fast, and a chat UI
that lets ten classmates each pick a different model will spend its evening loading.

**You know this worked when…** `~/bench.log` ends with four markdown rows and
`~/results/bench.jsonl` has **20** lines — eight from step 8 and twelve from tonight.

### 12 — Rung 5: the model that may not fit

```bash
ollama pull qwen3-coder:30b-a3b-q4_K_M
free -h
```

**19 GB** in the library. The arithmetic before running it: 23.4 GiB total, 0.74 idle,
19 GB of weights is 17.7 GiB, plus about 0.8 GiB of context cache at 8,192 tokens and
some working buffers — call it 19 GiB of 22.6 available. It should fit with nothing else
running; it will not fit beside Open WebUI in Phase 3, which is the plan's risk table,
row one. Run it on its own so a failure cannot take the ladder's rows with it:

```bash
nohup python3 ~/bench.py qwen3-coder:30b-a3b-q4_K_M > ~/bench-30b.log 2>&1 &
tail -f ~/bench-30b.log
```

If it does *not* fit, the kernel kills Ollama's runner (no swap, step 1), `bench.py` prints
`FAILED 500` with Ollama's message, and `sudo dmesg -T | grep -i 'killed process'` names
the victim. That is a clean result and goes in the table as the *cautionary tale*.

Demo node, 2026-09-04: **it fits.** The pull took 3 min 46 s (18.6 GB, ≈ 82 MB/s). Then:

```
qwen3-coder:30b-a3b-q4_K_M
short  in    25 tok @   32.8 tok/s   out  113 tok @  14.5 tok/s   ttft    0.8s   wall    8.6s
code   in    43 tok @   32.2 tok/s   out  300 tok @  13.5 tok/s   ttft    1.3s   wall   23.5s
long   in  4014 tok @   20.1 tok/s   out  234 tok @   4.0 tok/s   ttft  199.6s   wall  258.4s
| `qwen3-coder:30b-a3b-q4_K_M` | 18.6 GB | 19.6 GB | 20.1 | 14.0 | 199.6 | 226.8 | |
```

MEASURE[ram-per-model], rung 5: `free -m` used peaked at **19.54 GiB** with **4.43 GiB**
still available; `ollama ps` says 19.6 GB; `dmesg` has no *killed process* line. Cost of
the model with its 8k context ≈ 18.8 GiB, leaving room on paper for Open WebUI's 1.5 GB
in Phase 3 — measure it then, do not assume it.

Hypothesis 3, the headline, confirmed on the short prompts: **14.5 tok/s** from the
biggest model on the box, faster than the 4B daily driver (10.2), because only three
billion of its thirty billion parameters work on each token. Then the cautionary tale in
the same rows: with 4,000 tokens of context it reads like an 8B (20 tok/s, 200 s to the
first word) and writes like a 14B (**4.0 tok/s**, from 14.5) — the mixture-of-experts
trick speeds up the weights, not the attention over a long context. And the load: nearly
four minutes (226.8 s) to bring 18.6 GB into memory, so the first question after
switching to this model waits that long, and the thirty-minute keep-alive is doing real
work. The verdict for §6: *the headline for chat and code, the cautionary tale for
anything that feeds it a long prompt.*

**Seen in use, the same night.** Asked for a p5.js sketch in `ollama run … --verbose`, the
30B answered the first prompt at rung-2 speed. By the third revision the chat itself had
grown to about the size of the benchmark's long prompt, and `--verbose` said so:

```
prompt eval count:    3799 token(s)
prompt eval rate:     888.45 tokens/s      ← cached context, not reading speed
eval count:           1088 token(s)
eval rate:            4.24 tokens/s        ← the §6 full-context number, live
total duration:       4m20s
```

Four minutes for one draft, and each revision costs more than the last, because every
turn of a chat is part of the next prompt. Two habits follow, and both belong in the
Week 11 guide next to the table: **start a fresh chat per attempt** (`/bye`, then
`ollama run` again — or `/clear` inside the chat) when iterating on code, and reach for
the 4B when the work is many small revisions rather than one good answer. The 888 tok/s
prompt-eval line is worth a sentence too: Ollama reuses the cached context from the
earlier turns and only reads the new tokens, so that number is not the machine's reading
speed — the §6 column is.

**You know this worked when…** `~/bench-30b.log` ends with one markdown row,
`~/results/bench.jsonl` has **23** lines, and `free -h` shows the model still resident
(`ollama ps`, *from now* counting down) with about 4 GiB available.


### 13 — Vision: show a model a picture

This is the step the course actually cares about. The students are in an art and design
school; what they will want from this box is not a chat about Linux errors but an answer
to *what can a free model do with an image, a sketch, a frame of video* — and the
benchmark rows above say nothing about that. One measured example is worth the table.

The vision model in the ladder is `gemma4:e4b`, and the first correction is its size:
**9.6 GB** on disk, not the 4B-class 2.5–3.4 GB the plan guessed (its per-layer
embeddings ship with the file). It runs at 4B speed all the same.

```bash
ollama pull gemma4:e4b
curl -L -o ~/test.jpg "https://upload.wikimedia.org/wikipedia/commons/3/3a/Cat03.jpg"
ollama run gemma4:e4b --verbose
```

What it does: pulls the model (about two minutes), fetches a 273 KB photograph *onto the
node* — the model can only see files on its own disk — and opens the chat. Then, at the
`>>>` prompt, ask the question and put the **path of the file** in the same line:

```
What is in this image? /home/ubuntu/test.jpg
```

`ollama run` recognises an image path in the prompt and attaches the file. **You know this
worked when…** the line `Added image '/home/ubuntu/test.jpg'` appears before the model
starts thinking. No `Added image`, no vision — whatever comes next is a guess.

Demo node, 2026-09-04: `Added image`, then a description that matched the photograph —
an orange tabby, yellow-green eyes, looking at the camera, outdoors on a pale surface,
*and a blurred red strip running behind it*. That last detail is the check: nothing in
the filename could have supplied it. The statistics:

```
prompt eval count:    280 token(s)         ← the image is about 260 of these
prompt eval duration: 15.49s               ← encoding the image, mostly
prompt eval rate:     18.07 tokens/s
eval count:           523 token(s)
eval rate:            8.60 tokens/s         ← thinking on; about a minute of answer
total duration:       1m16s
```

`ollama ps` while it was loaded: **9.4 GB**, context 4096; `free -h` used **10 GiB**. So
a photo costs about fifteen seconds before the first word on this box, whatever the
question, and the answer arrives at reading speed. For a critique, a caption, an
alt-text, or a "what is this diagram" it is usable. For video it is one frame every
quarter minute.

**The wrong way, recorded on purpose.** The first attempt on the demo node pasted a shell
script — `curl` the image, `base64` it, POST it to the API — *into the chat prompt*. The
model received the script as text, never saw a picture, and answered anyway: "a domestic
short-haired cat with a reddish-orange or tabby pattern … looking directly at the
camera". It had read the filename `Cat03.jpg` in the URL and invented the rest, and its
own thinking block said so: *"I must simulate the expected output."* Keep that exchange
for the class. The description was fluent, confident, plausibly correct, and made up; the
only thing that separates it from the real one is the `Added image` line.

So make the second test unfair to the model: copy the file to a name that says nothing —
`cp ~/test.jpg ~/a.jpg` — and ask something the filename cannot answer: what colour the
eyes are, what is behind the subject, how many of something there are. Then try your own
work: `scp` a sketch, a render, a photo of a maquette to the node and ask for a critique.
That is the Phase 4 exercise for this course, and it is one command.

The API form of the same call, for anything a student writes (`client.py`, a p5.js
sketch's back end, Week 12's tools) — run in the shell, not the chat, and note the full
tag, because plain `gemma4` names a tag you have not pulled:

```bash
IMG=$(base64 -w0 ~/test.jpg); curl -s http://localhost:11434/api/chat -d "{\"model\":\"gemma4:e4b\",\"stream\":false,\"messages\":[{\"role\":\"user\",\"content\":\"What is in this image?\",\"images\":[\"$IMG\"]}]}"
```

**You know this worked when…** a JSON reply whose `content` describes the picture, and
`ollama ps` shows `gemma4:e4b` resident afterwards.

### 14 — Record, then stop

Paste the new rows into `dossiers/self-hosted-ai-kit.md` §6 and write the verdicts; fold
the memory table above into §1's budget paragraph; mark hypotheses 1 and 3 in §5; fix the
vision model's size in the ladder and record the image result in §6's last line. Commit
and push to this branch. No new frames tonight — the `htop` pair from step 8 is the
picture, and the 14B version of it would be the same picture with **11G** in the memory
bar.

**The session is done when…** §6 has a number in every column of every row, and
`sudo iptables -L INPUT -n --line-numbers` still ends at rule 5, `REJECT`.

---

## Phase 3 — The front door, first half: the UI, still private

The third evening, run the way the second was: a local assistant session on the laptop
with `ssh` to the node in its hands, the human clicking in the browser and deciding. This
half covers the plan's 3a and 3b — the tunnel and Open WebUI — and stops before 3c, which
is the first step that opens a door. Nothing below opens a port; the firewall check at the
end still shows five rules ending in `REJECT`. Budget: about forty minutes, of which three
are downloads and the rest is reading, clicking, and switching windows.

This was also the evening that rewrote the plan's 3b. The paragraph the run started from
assumed `sudo`, a Docker group, an `scp` that runs on the laptop, an embedding model that
was never pulled, and a reader who knew which of two windows was which. Every trap below
was hit, in this order, and each became a step in the plan with a check; the steps here
record what the node said when it was hit.

### 15 — The tunnel, and what "hung" looks like

Laptop window:

```bash
ssh -N -L 11434:127.0.0.1:11434 mynode
```

What it does: forwards the laptop's port 11434 to the node's over SSH, with `-N` — no
shell. The window goes quiet with no prompt and stays that way. **It will look like it
hung. It did not.** On the demo laptop the tunnel was reported as hanging within the
minute, while `ss -ltnp` showed `ssh` listening on 11434 and a `curl` through it returned
Ollama's version. That `curl`, in a second laptop window, is the check:

```bash
curl http://127.0.0.1:11434/api/tags
```

**You know this worked when…** the JSON lists the node's models by name — every rung of
the ladder — and the same request against the node's public address returns nothing:
`curl -m 6 http://<your-reserved-ip>:11434` times out. Two checks, one lesson: the door
that was already open carries the tunnel, and the port itself is still closed.

Ctrl-C closes the tunnel. Close it before 3b: it is not needed there, and its window
becomes the laptop window for the next steps.

### 16 — Docker, and the first trap

Node window:

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo docker compose version
sudo docker ps
```

What it does: installs Docker and the Compose plugin from Ubuntu's own repository — the
plan's open question about which install path to teach, answered by taking the plain one
and having it work. Read the versions off the screen and record them.

**The trap, as hit at 00:33 UTC:** `apt install docker.io docker-compose-v2` without
`sudo` answers

```
E: Could not open lock file /var/lib/dpkg/lock-frontend - open (13: Permission denied)
E: Unable to acquire the dpkg frontend lock (/var/lib/dpkg/lock-frontend), are you root?
```

The plan's paragraph had printed the command bare. It now carries `sudo`, as every install
does. The demo run then also put `ubuntu` in the `docker` group and logged out and in,
which the plan at the time asked for; the plan now keeps `sudo` on every `docker` command
instead, so the node window never has to close, and both forms work on this node.

**You know this worked when…** `sudo docker compose version` prints a version and
`sudo docker ps` prints an empty table with a header row.

MEASURE[docker-install], 2026-09-06: `docker.io 29.1.3`, `docker-compose-v2 2.40.3`,
`containerd 2.2.1`, all from Ubuntu's repository; the install took **8 s** by
`/var/log/apt/history.log`; `systemctl is-active docker` reads `active`. The two daemons
cost **68 MB** (`dockerd`) and **49 MB** (`containerd`) resident — 0.12 GB against the
0.6 GB the plan's §1 budgeted for the whole base system, which measured 0.69 GB before
Docker. Call the base line 0.8 GB with Docker installed.

### 17 — The kit crosses over, and the second trap

The kit is `examples/week11-self-hosted-ai/` in the class repo, which is private, so the
laptop relays it — the plan's 3b step 1 now says why. Laptop window, inside your clone:

```bash
git remote -v
git status
git pull
ls examples/week11-self-hosted-ai
scp -r examples/week11-self-hosted-ai mynode:~/
```

**The trap, as hit:** `git pull` typed in the node window — it sits in the node's shell
history between `docker ps` and `ollama pull` — answers *fatal: not a git repository*,
the same lesson step 8 learned with `bench.py`. The plan's step 1 now opens with the two
checks that say which window and which clone you are in, and decodes the answers
`git pull` gives.

**You know this worked when…** `scp` prints one progress line per file ending in `100%`,
and in the node window `ls -la ~/week11-self-hosted-ai` lists eight files:
`docker-compose.yml`, `Caddyfile`, `.env.example`, `.gitignore`, `README.md`, `bench.py`,
`client.py`, `cost.py`. They landed at 01:25 UTC on the demo node. There is no `.env`, and
3b does not need one.

### 18 — The embedding model

Node window:

```bash
ollama pull nomic-embed-text
```

What it does: the kit's `RAG_EMBEDDING_ENGINE=ollama` hands document reading to Ollama,
so this small model has to exist on the box before the UI can read a PDF. The plan's
paragraph named it and never said to pull it.

**You know this worked when…** `ollama list` shows `nomic-embed-text:latest` at **274 MB**.

### 19 — The UI comes up

Node window:

```bash
cd ~/week11-self-hosted-ai
sudo docker compose up -d open-webui
sudo docker compose ps
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000
```

What it does: pulls the Open WebUI image and starts only that container — Caddy waits for
3c. The image is **6.5 GB**, the largest download in the kit; the pull is a wait, and
`docker compose` shows a progress bar per layer while it runs, unlike `ollama pull`'s
single line.

**You know this worked when…** `sudo docker compose ps` shows `open-webui` as `Up` and,
after a minute or two, `(healthy)`; the `curl` prints `200`. `000` means not yet.

MEASURE[webui-image], 2026-09-06: **6.5 GB** by `sudo docker images`, built the day
before. The pull was not timed to the second — the daemon's journal shows *image pulled*
at 01:27:45 UTC, under three minutes after the kit landed — so time it on the next run
with `time sudo docker compose pull open-webui` before the `up`. The container was created
three seconds after the pull and was `healthy` within a minute of starting.

### 20 — Through the tunnel: the first account, and signup off

Laptop window (the one that relayed the kit; the 3a tunnel is closed):

```bash
ssh -N -L 3000:127.0.0.1:3000 mynode
```

Quiet, no prompt, looks hung, is not. Laptop browser: `http://localhost:3000`.

**You know this worked when…** the welcome screen asks you to create an account. Create
it — the first account is the administrator. Then, before anything else, turn signup off,
and here the plan's click path was wrong. As seen on the image pulled tonight, the toggle
is **your name, bottom left → Admin Panel → Settings → Admin → Authentication → New Sign
ups**, not *Settings → General*. The plan and both kit comments now say so, with the date,
because Open WebUI moves its settings between releases.

Two checks from the laptop, both against the node's public address, both of which must
fail:

```bash
curl -m 6 http://<your-reserved-ip>:3000
curl -m 6 http://<your-reserved-ip>:11434
```

**You know this worked when…** both time out while `http://localhost:3000` in the browser
is the UI. On the demo run, `ss -ltn` on the node showed the UI listening on
`0.0.0.0:3000` — the container is on the host network and would answer the world — and the
world got nothing, because the security list and rule 5 of `iptables` are both still
closed. That is the Week 3 guide's two-doors rule doing its job unasked.
`sudo iptables -L INPUT -n --line-numbers` still ends at rule 5, `REJECT`.

### 21 — What it costs, and whether rung 5 still fits

Node window, with the UI up and after a chat or two:

```bash
free -m
ollama ps
sudo docker stats --no-stream open-webui
```

MEASURE[webui-ram], 2026-09-06, 01:43 UTC: the container at **729 MiB** resident and 0.8 %
CPU, idle after account creation and a short chat; `free -m` read **5.9 GB used** with
`qwen3.5:4b` loaded beside it. One thing `ollama ps` showed that the benchmark did not:
the UI's requests loaded the 4B with a **4096-token context** (`CONTEXT 4096`), not the
8192 that `bench.py` uses — Ollama's default, which the UI leaves alone unless a model's
settings in the UI say otherwise. Every §6 number was measured at 8192; a student's chat
runs at 4096 unless they change it, which is smaller, faster, and forgets sooner.

MEASURE[rung5-beside-ui], 2026-09-06, 01:45–01:50 UTC — the plan's §7 first row, run as
`ollama run qwen3-coder:30b-a3b-q4_K_M "Reply with exactly five words." --verbose` under
`nohup`, with a `free -m` sampler every five seconds beside it and the UI left running:

```
first:     01:45:53  used=5925MB   avail=18048MB  ui=728.5MiB
peak used: 01:50:27  used=19397MB  avail=4576MB   ui=734.7MiB
```

**It fits.** Ollama unloaded the 4B by itself to make room, then the 30B loaded in
**4 m 36 s** — a minute longer than alone in step 12, because the page cache was holding
the 4B and the UI's files rather than the 30B's weights — and answered *"Here are five
words: Hello world how are you today"* at **16.1 tok/s** (12 tokens; the prompt read at
26.6 tok/s). Peak **19.4 GB used with 4.5 GB still available**, the UI container flat at
735 MiB through the whole load, no memory line in `dmesg`, and `curl` on 3000 still `200`
afterwards. The risk table's first row closes as *fits, with the same margin as alone*: the
UI's 0.7 GB came out of the page cache, not out of the model's budget. What 3b costs rung 5
is time, not memory — the 4B and the 30B cannot both stay resident on 24 GB, so every
switch between them is a cold load: a minute for the 4B, four and a half for the 30B.

MEASURE[idle-footprint], 2026-09-06: with Docker and the UI up and no model loaded —
derived, because chats in the UI kept reloading the 4B under the measurement — `free -m`
used **5,723 MB minus the resident `llama-server` at 4,188 MB ≈ 1.5 GB**: the OS at 0.69,
the two Docker daemons at 0.12, and the UI's `python3` at 0.83 by `ps` (0.74 by
`docker stats`). The plan's §1 had budgeted 2.2 GB for the same three lines and expected
≈ 2.5 GB for the full kit; with Caddy's 0.1 the kit will idle near **1.6 GB**, and rung 5
keeps the margin step 12 measured.

### 22 — The answer that stops mid-sentence: the 4096 default, then thinking

Seen in the UI within the hour, on a hard prompt: the 4B "gives up" — the reply ends
mid-sentence with no error. Neither a bug nor a race; two limits, stacked.

**The context default.** The UI sends no context size, so Ollama used its own default,
4096: `ollama ps` read `CONTEXT 4096` for the UI's model, and the runner's log said
`n_ctx_slot = 4096` and, two lines up, *KV cache shifting is not supported for this
context* — Qwen3.5's attention cannot slide the window, so a full window ends the
generation instead of forgetting the beginning. Reproduced on the 0.8B, node window:

```bash
curl -s http://127.0.0.1:11434/api/generate -d '{"model":"qwen3.5:0.8b","prompt":"Write a detailed 3000-word essay on the history of the Linux kernel, with numbered sections, dates, and examples.","stream":false}' > ~/trunc-test.json
python3 -c 'import json; d=json.load(open("/home/ubuntu/trunc-test.json")); print(d["done_reason"], d["prompt_eval_count"], d["eval_count"], repr(d["response"][-60:]))'
```

**You know you have found it when…** it prints `length 37 4059` — 4096 exactly — and an
answer that ends in the middle of a sentence; the runner's release line reads
`stop processing: n_tokens = 4095, truncated = 1`. On the demo run the essay stopped at
*"…such a popular choice"*, after 7,018 characters of thinking and 12,137 of answer, in
192 s at 34 tok/s. The UI shows the cut text and nothing else. Open WebUI's own client has
no timeout on chats (its `AIOHTTP_CLIENT_TIMEOUT` is unset, so `None`), which rules out
the other explanation — a seven-minute chat completed normally the same evening.

The fix is one more line in step 6's drop-in. 8192 is the context every §6 number was
measured at and keeps rung 5's margin; 16k would cost the 30B about 2 GB more beside the
UI. Node window:

```bash
sudo systemctl edit ollama
```

add `Environment="OLLAMA_CONTEXT_LENGTH=8192"` under `[Service]`, save, then
`sudo systemctl restart ollama`. **You know this worked when…** `ollama ps` shows
`CONTEXT 8192` after the next question (3.9 GB for the 4B, up from 3.7).

MEASURE[ctx-default], 2026-09-06: applied by the instructor; the same hard prompt got much
further — and stopped again, after **ten minutes of thinking**: at chat speed that is
roughly six thousand tokens, spent before the first word of the answer.

**Thinking.** Qwen3.5 thinks unless told not to, and the UI leaves the model's default
alone. The switch is an advanced parameter labelled **think (Ollama)**, which cycles
Default → On → Off → Custom when clicked (Custom takes a level — high, medium, low, max —
for models that have levels; Qwen3.5 does not). Per model, so students inherit it: **Admin
Panel → Settings → Models → `qwen3.5:4b` → Advanced Params → think (Ollama) → Off → Save**.
Per chat: the sliders icon at the top right → Advanced Params → the same control. The UI
sends it as `"think": false` at the top level of the request — `/set nothink` by another
name. Confirmed on the API from the node window: `"think": false` gave no thinking, four
tokens and the answer; `"think": "false"` as a string was refused with *invalid think
value* — so not through **Add Custom Parameter**, whose value is text.

MEASURE[think-off], 2026-09-06: with thinking off, the same prompt's answer was, in the
instructor's words, dramatically better: the whole window went to the answer, and on four
CPU cores the 4B's thinking had been buying a minute per short answer (frame W2) for
little. Hypothesis 2 sharpens to *the 4B without thinking is the daily driver*; the
questions that need thinking are the 30B's, with its 4.5 GB of headroom.

### 23 — Record, then stop

Fold into the plan: §1's budget block (Docker daemons 0.12 GB; the UI at 0.73 GB, not
1.5), the results beside MEASURE[docker-install], MEASURE[webui-image] and
MEASURE[webui-ram] in 3b, §6's non-model line, §7's first row and its Docker row, and the
last sentence of hypothesis 3; then, from step 22, MEASURE[ctx-default] and
MEASURE[think-off] beside 3b's new step 7, the `OLLAMA_CONTEXT_LENGTH` line in Phase 1's
drop-in, hypothesis 2, and a new risk row. Three frames for the shot list, to capture on the next pass
through the UI: the welcome screen through the tunnel, the Authentication toggle, and one
chat with the 4B — account name and avatar blurred in all three, and no chat that
mentions a student.

**The session is done when…** the UI answers `200` on `127.0.0.1:3000`, the public
address answers nothing on 3000 or 11434, `sudo iptables -L INPUT -n --line-numbers`
still ends at rule 5, `REJECT`, and §7's first row has a verdict. 3c — the public door —
is the next evening, with a boot-volume backup first.

---

## If your node is 2 OCPU / 12 GB

Either because step 0.1 made you resize, or because a student took the foothold size from
chapter 3's out-of-capacity box. Everything above still runs; the numbers change:

```
 12.0 GB  total
 -0.6 GB  Ubuntu, sshd, journald, Docker daemon
 -1.5 GB  Open WebUI (Phase 3b onward)
 -0.1 GB  Caddy
 ≈ 9.8 GB  left for Ollama: weights + context cache
```

Rungs 1–3 of the ladder fit (the 8B class at ≈ 5 GB with a 4k context is comfortable).
Rung 4 (14B, ≈ 9 GB) only fits with the web UI stopped and is not worth teaching. Rung 5,
the 18.6 GB mixture-of-experts model, does not fit at all. Expect the 2-core box to run
each model at roughly half the 4-core rate. Record `nproc` in every screenshot's caption so
the two sets of numbers are never confused.

## If something fails

Paste it, do not describe it — chapter 7's pattern:

> Here is the exact error text: `<everything>`. Here is what I was doing: `<one
> sentence, naming the step number above>`. My node is Ubuntu 24.04 on arm64, 4 CPUs,
> 24 GB, no GPU, reached over SSH. What is wrong and how do I check?

Two failures worth predicting. `ollama pull` stalling at a percentage is the network, not
the node: wait, then re-run the same command; it resumes. `bench.py` printing
`Cannot reach Ollama` means the service is not up: `systemctl status ollama`, and
`journalctl -u ollama -n 30 --no-pager` shows why.

**With your AI assistant** — the opening prompt from the plan's §9, which is the one the
Week 11 guide will open with:

> My cloud node is Ubuntu 24.04 on arm64 (aarch64) with 4 CPUs, 24 GB of RAM, no GPU,
> and about 140 GB of disk. I connect to it over SSH and it has a fixed public address.
> I want to run an open-source language model on it with Ollama, measure how fast it is,
> and later put a web chat interface in front of it. Give me one command at a time, tell
> me what each one does before I run it — especially anything with `sudo` or `curl … |
> sh` — and after each one tell me how to check it worked. I'm new to Linux.

---

*Every step here ends with something you can see. If one doesn't, that is a bug in this
runbook — fix it here before it becomes a bug in the guide.*
