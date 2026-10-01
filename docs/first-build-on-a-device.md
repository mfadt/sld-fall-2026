# Your first build on a device

**PSAM 5600 B, Fall 2026 · about 30 minutes once the device is on the network**

> **Status: beta.** Steps 1–7 were run against an emulated Raspberry Pi, not a real one;
> steps 3–6 were also recorded with Claude Code for the class video.
> Step 0 and finding the Pi on your network were **not tested on real hardware**. If a
> step doesn't match your screen, open a **Help request** issue with the exact text.

**Watch it first:** [the three-minute video](videos/first-build-on-a-device.mp4) shows
steps 3 to 7a, everything except the push to GitHub. It has captions and no sound.

You will make your device describe itself in one plain sentence:

```
I have been awake for 2 minutes and I am using 15% of my memory.
```

That sentence is small on purpose. The point is the loop that makes it. Claude Code runs
on your **laptop**, inside a git **repo** (a folder git keeps a history of). It writes the
script there, copies it to the device over **SSH** (a secure way to run commands on
another computer), runs it there, and reads back what the device said.

```
 your laptop                                      your device
 ~/first-build/  (repo + Claude Code)  -- scp -->  ~/first-build/status.py
                                       -- ssh -->  python3 runs it
                                       <-- the device's sentence
```

Any Linux device you can SSH into works. This guide shows a Raspberry Pi. Steps marked
**Pi only** are for a Pi; on another device, use its own name and address.

You need: the device, on the same network as your laptop; Claude Code installed and
signed in on your laptop; a GitHub account; and your clone of the class repo (see
[CONTRIBUTING.md](../CONTRIBUTING.md), *Getting a copy*). Commands are for the macOS
Terminal; Windows notes are in [When it goes wrong](#when-it-goes-wrong).

## The whole guide on one screen

- [ ] **0. Pi only: write the SD card** with Raspberry Pi Imager, SSH turned on.
  *Done when* the Pi has booted on your Wi-Fi. → [Step 0](#step-0--pi-only-write-the-sd-card)
- [ ] **1. Connect once by hand.** `ssh pi@raspberrypi.local`
  *Done when* your prompt reads `pi@raspberrypi:~$`. → [Step 1](#step-1--connect-once-by-hand)
- [ ] **2. Give it a short name** and a key, so no password is needed.
  *Done when* `ssh pi hostname` prints `raspberrypi` without asking anything. → [Step 2](#step-2--give-it-a-short-name)
- [ ] **3. Make a repo on your laptop** and start Claude Code in it.
  *Done when* Claude Code is waiting for you inside `~/first-build`. → [Step 3](#step-3--make-a-repo-and-start-claude-code)
- [ ] **4. Say what you want**, in two sentences. → [Step 4](#step-4--say-what-you-want)
- [ ] **5. Approve what it asks to run.** Read each one first. → [Step 5](#step-5--approve-what-it-asks-to-run)
- [ ] **6. See the device answer**, and check it yourself.
  *Done when* the sentence matches `uptime` and `free`. → [Step 6](#step-6--see-the-device-answer)
- [ ] **7. Commit and push** to a repo of your own.
  *Done when* GitHub shows `status.py`. → [Step 7](#step-7--commit-and-push)

---

## Step 0 — Pi only: write the SD card

*Not tested on real hardware.* Skip this if your Pi already boots and you know its
username and password.

1. On your laptop, install **Raspberry Pi Imager** from raspberrypi.com/software.
2. Choose your Pi model, then **Raspberry Pi OS** (the *Lite* version is enough; it has
   no desktop), then your SD card.
3. When Imager offers to customise the OS, set:
   - **Hostname:** `raspberrypi`
   - **Username:** `pi`, and a password you will remember
   - **Wi-Fi:** the same network your laptop uses
   - **SSH:** turned on. If it offers *public-key authentication* and fills in your
     key, take it; you can then skip `ssh-copy-id` in step 2.
4. Write the card, put it in the Pi, power it on, and wait two minutes.

*You know this worked when…* step 1 connects. There is nothing to check before that.

## Step 1 — Connect once by hand

**Laptop terminal:**

```bash
ssh pi@raspberrypi.local
```

The first time, SSH asks *Are you sure you want to continue connecting
(yes/no/[fingerprint])?* Type `yes`. Then type your Pi's password. Nothing shows while you
type it; that is normal. Not a Pi? Use your device's own `user@address`.

*You know this worked when…* the prompt changes to `pi@raspberrypi:~$`. You are now on
the Pi. Type `exit` to come back to your laptop.

## Step 2 — Give it a short name

Claude Code cannot type a password, so the Pi needs to know your laptop's **key** (a
file that proves who you are), and SSH needs a short name for the Pi.

**a. Make a key, if you don't have one.** **Laptop terminal.** If
`ls ~/.ssh/id_ed25519.pub` prints a file name, you have one; skip to b. Otherwise:

```bash
ssh-keygen -t ed25519
```

Press `Enter` at each question.

**b. Give the Pi a short name.** Open your SSH settings file:

```bash
nano ~/.ssh/config
```

Add these three lines at the end, then press `Ctrl+O`, `Enter`, `Ctrl+X` to save and leave:

```
Host pi
    HostName raspberrypi.local
    User pi
```

Not a Pi? Keep `Host pi` (it is only a nickname) and put your device's address and
username on the other two lines.

**c. Give the Pi your key.** It asks for the Pi's password one last time:

```bash
ssh-copy-id pi
```

*You know this worked when…*

```bash
ssh pi hostname
```

prints `raspberrypi` and asks for nothing. If it asks for a password, step c did not
work; see [When it goes wrong](#when-it-goes-wrong).

## Step 3 — Make a repo and start Claude Code

The class repo has a starter folder with one important file, `CLAUDE.md`: the note
Claude Code reads first. It says the device is `ssh pi`, its files go in
`~/first-build/` on the device, and it must run things there and show you the real
output.

**Laptop terminal.** (If your clone of the class repo is not at `~/sld-fall-2026`,
use its path.)

```bash
cd ~/sld-fall-2026 && git pull
cp -r ~/sld-fall-2026/examples/first-build-on-a-device ~/first-build
cd ~/first-build
git init -b main
git status
```

`cp -r` copies the folder. `git init -b main` makes it a new repo of its own, separate
from the class repo.

*You know this worked when…* `git status` says `On branch main` and `No commits yet`, and
lists `CLAUDE.md`, `README.md` and `.gitignore`.

Now start Claude Code, still inside `~/first-build`:

```bash
claude
```

The first time in a new folder, it asks whether you trust the folder. The highlight
starts on **No, exit**. Press the down arrow to **Yes, I trust this folder**, then `Enter`;
you just made these files.

*You know this worked when…* Claude Code shows an empty box waiting for you to type.

## Step 4 — Say what you want

Type this, exactly, and press `Enter`:

```text
Write a small Python script called status.py that makes my Pi describe itself in one plain sentence, like "I have been awake for 4 minutes and I am using 14% of my memory." Copy it to the Pi, run it there, and check the sentence against uptime and free.
```

Two sentences: what to make, and how to prove it works. Not a Pi? Write "my device"
instead of "my Pi".

## Step 5 — Approve what it asks to run

Claude Code asks before it creates a file and before each command. Expect something like
this, in about this order (its exact commands may differ a little):

| It asks to… | What that does |
|---|---|
| create `status.py` | writes the script on your laptop |
| `ssh pi 'mkdir -p ~/first-build'` | makes the folder on the device |
| `scp status.py pi:first-build/` | copies the script to the device |
| `ssh pi 'python3 ~/first-build/status.py'` | runs it **on the device** |
| `ssh pi` with `uptime` and `free` | asks the device for the numbers to check against |

It may fold the last two into one command; that is fine.

Read each command before you answer. Choose **1. Yes**, which is already highlighted, so
`Enter` is enough. Leave "don't ask again" and "switch to auto mode" alone for now: this
time, you want to see every step.

It asks because these commands reach another computer. You are the one letting it in.

*You know this worked when…* every request you approved shows the command and what came
back from it.

## Step 6 — See the device answer

Claude Code tells you what the device printed, something like:

```
I have been awake for 2 minutes and I am using 15% of my memory.
```

It folds the raw output of each command into a line like *Ran 1 shell command*, and
quotes the sentence for you. The check below shows you the raw output yourself.

Then check it yourself. Leave Claude Code with `/exit`, then, **laptop terminal:**

```bash
ssh pi 'python3 ~/first-build/status.py'
ssh pi 'uptime -p; free -h'
```

*You know this worked when…* `uptime -p` says about the same time (`up 3 minutes`), and
on the `Mem:` line of `free -h`, **used** divided by **total** is about the percentage.
(134Mi ÷ 916Mi is about 15%.)

Wrong sentence? Start `claude` again and say what is wrong in one sentence. It fixes the
file on your laptop, copies it again, and runs it again. That is the loop.

## Step 7 — Commit and push

**a. Save a snapshot.** **Laptop terminal**, in `~/first-build`:

```bash
git status
git add .
git commit -m "Make the device describe itself in one sentence" -m "Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

Name the model you actually used in the trailer
([ATTRIBUTION.md](../ATTRIBUTION.md)).

*You know this worked when…* `git log --oneline -1` prints your message.

**b. Make an empty repo on GitHub.** In your browser, go to github.com/new. Name it
`first-build`. Add **no** README, licence or `.gitignore`. Click **Create repository**.

**c. Push.** Put your GitHub username in the address:

```bash
git remote add origin https://github.com/yourusername/first-build.git
git push -u origin main
```

*You know this worked when…* the repo page on GitHub, refreshed, lists `status.py` and
`CLAUDE.md`.

## What next

You have seen the whole loop once: change the file on your laptop, copy it, run it on the
device, read what came back. Your project is built the same way, one small working thing
at a time, in your own project repo. Ask Claude Code for the next small thing your device
should do.

## When it goes wrong

- **`Could not resolve hostname raspberrypi.local`.** Your laptop cannot find the Pi on
  the network. Check both are on the same Wi-Fi. School Wi-Fi often stops devices from
  seeing each other; try at home or on your phone's hotspot. If you know the Pi's
  address (a screen and keyboard on the Pi, then `hostname -I`), put it on the
  `HostName` line instead.
- **`Connection refused` or `Operation timed out`.** The Pi is off, still starting, or
  SSH was not turned on in step 0.
- **`Permission denied (publickey…)`, or it still asks for a password.** The key did not
  reach the Pi. Run `ssh-copy-id pi` again. Check the `User` line matches the username you
  set in Imager.
- **`WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED`.** You rewrote the SD card, so the
  Pi has a new identity. Run `ssh-keygen -R raspberrypi.local`, then step 1 again.
- **Several Pis called `raspberrypi` in one room.** They clash. Give yours its own
  hostname in Imager, and use `yourname.local` everywhere this guide says
  `raspberrypi.local`.
- **Claude Code asks you for the address or a password.** `ssh pi hostname` must work in
  your own terminal first, without a password (step 2). And start `claude` from inside
  `~/first-build`, so it reads `CLAUDE.md`.
- **`scp: dest open "first-build/": Failure`.** The folder is missing on the device. Tell
  Claude Code: "make the folder on the device first."
- **`python3: command not found`** (not a Pi). Your device needs Python 3. Ask your
  assistant how to install it for your device's system, and install it yourself.
- **`Please tell me who you are`** on commit, or **`git push` rejects your password**.
  See *When it goes wrong* in [CONTRIBUTING.md](../CONTRIBUTING.md).
- **Windows.** Use PowerShell. The SSH settings file is
  `C:\Users\<you>\.ssh\config`, with no `.txt` on the end. Windows has no `ssh-copy-id`;
  this does the same (not tested here):
  `type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh pi "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"`
- **Anything else.** A **Help request** issue with the command you ran and the exact
  output. Text, not screenshots.

## Where this came from

A class survey found that most of you own a device and have not started building on it.
This guide shows the smallest complete build. How it was tested, what
the emulator could not show, and the video script are in
[`dossiers/first-build-video.md`](../dossiers/first-build-video.md). You do not need it
to get this working.
