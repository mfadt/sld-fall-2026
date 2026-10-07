# First build on a device — the video and its validation

**Production dossier · PSAM 5600 B, Fall 2026 · written 2026-10-01**

<!--
STATUS: PLAN + RECORD. §2 to §4 are the plan as drafted. The take was recorded on
2026-10-01; §9 is its record, and says where it departs from the plan. The validation
record (§6) came first and is also real: every command in
docs/first-build-on-a-device.md that can run against an emulator was run against the
emulated Raspberry Pi 3B (QEMU raspi3b in rootless podman, Raspberry Pi OS Lite Trixie
arm64) on the instructor's aarch64 Linux laptop, 2026-09-30 23:59 to 2026-10-01 00:06
EDT. Claude Code's part was played by hand from the starter's CLAUDE.md and the exact
prompt; no Claude Code session was launched. MEASURE[...] marks what the recorded take
or a real Pi must answer. Conventions as in dossiers/README.md.
-->

Student guide: [`docs/first-build-on-a-device.md`](../docs/first-build-on-a-device.md).
Starter: [`examples/first-build-on-a-device/`](../examples/first-build-on-a-device/).

## 0. Why this exists

The 2026-09-30 survey ([`week4-pulse-survey.md`](week4-pulse-survey.md) §3.1, readings 2
and 5; §4) found "have one, not building" unchanged at 9 of 15 while the concept number
moved. The instructor's reading: many students have not watched a coding agent work
inside a repo and act on a device, and have not seen that a specific small thing has to
be built for an idea to become real. The answer proposed there is one foundational,
step-by-step walkthrough on familiar hardware, to the student-guide contract at the end
of §4. This is that walkthrough: a three-minute terminal-only video and its guide.

## 1. Decisions (instructor, fixed)

- **The loop:** Claude Code on the laptop, inside a git repo on the laptop, acting on the
  device over SSH: copy, run there, read the output. The agent never runs on the device.
- **The device shown is a Raspberry Pi**, because many students own one, but the course is
  not a Pi course. The guide says "any Linux device you can SSH into, shown here on a
  Raspberry Pi", and Pi-only steps are marked.
- **The build is tiny:** a script that makes the device describe its own state in one
  sentence from uptime and memory. No model on the device, no API key, Python 3 standard
  library only, too small to pass off as a semester project.
- **About three minutes, terminal only.**
- **Permission prompts for `ssh`/`scp` are shown and approved on camera**, with one line
  of narration saying why.

Choices made in drafting (open to the instructor):

- The SSH alias is `pi` even on a non-Pi device; the guide calls it "only a nickname".
  One alias keeps `CLAUDE.md` identical for everyone.
- Files on the device go in `~/first-build/`, following the `/home/pi/<project>/` layout
  of `examples/raspberrypi-harness.md`.
- `CLAUDE.md` gives the agent the exact four-command recipe (mkdir, scp, run, report). That
  makes the take predictable and the permission prompts legible; it also means the video
  shows an agent following written instructions, which is the Week 8 harness lesson in
  miniature.
- The student commits by hand (step 7) rather than asking the agent, so the
  `Co-Authored-By:` trailer is typed where students can see it.
- **The video discloses the emulator** in a lower-third caption (beat 2). The instructor
  owns no Pi; saying so costs one line and is the honest version. Remove only by
  instructor decision.

## 2. Script — timed beats, 3:00

Terminal only, one window. **Typed** means typed live; **pasted** means pasted from a
prepared clipboard, then a one-second pause so the line can be read. Waiting for the model
may be cut (§4 rule 9); device output may not.

| # | Time | On screen | Typed | Narration (N) / caption (C) |
|---|---|---|---|---|
| 1 | 0:00–0:08 | Cold open: close on the device's sentence, a clip from beat 8 of the **same take** | — | C: "A small Linux device, describing itself. Three minutes, start to finish." |
| 2 | 0:08–0:22 | Laptop terminal, prompt `laptop $`. One command, one answer | typed: `ssh pi hostname` → `raspberrypi` | N: "Claude Code runs here, on my laptop. The device is a Raspberry Pi, and I reach it over SSH. I've already given it the short name `pi`; the guide shows how." C (lower third, holds into beat 3): "Device in this video: an emulated Raspberry Pi 3B. Any Linux device you can SSH into works the same way." |
| 3 | 0:22–0:42 | Copy the starter, make it a repo | pasted: `cp -r ~/sld-fall-2026/examples/first-build-on-a-device ~/first-build` · typed: `cd ~/first-build` · typed: `git init -b main` | N: "First, a repo on the laptop. I copy the class starter folder and make it a repo of its own." |
| 4 | 0:42–1:00 | `CLAUDE.md`, the sections *The device* and *How to work* in frame | typed: `cat CLAUDE.md` | N: "This is the note Claude reads first. The device is `ssh pi`. Files go in `first-build`. Run things there, and show me what really comes back." |
| 5 | 1:00–1:20 | Start Claude Code; the prompt goes in | typed: `claude` · pasted: the prompt (below) · `Enter` | N: "Two sentences. What to make, and how to prove it works." |
| 6 | 1:20–1:35 | Claude Code proposes `status.py`; the create-file prompt; approve | `Enter` on **Yes** | N: "It asks before it writes a file." |
| 7 | 1:35–2:05 | Three prompts in turn: `ssh pi 'mkdir -p ~/first-build'`, `scp status.py pi:first-build/`, `ssh pi 'python3 ~/first-build/status.py'`. Pause on each so the command is readable; approve with plain **Yes**, never "don't ask again" | `Enter` ×3 | N (the one line on why): "It asks before every command that reaches the device. Read it, then say yes: you're the one letting it in." |
| 8 | 2:05–2:25 | The device's sentence in Claude Code's output; hold 3 s. Then the `uptime`/`free` check prompt, approved, and Claude's comparison | `Enter` | N: "That sentence came from the device, not from the model. And it checked itself against `uptime` and `free`." |
| 9 | 2:25–2:48 | Leave Claude Code, commit, push | typed: `/exit` · typed: `git add .` · pasted: `git commit -m "Make the device describe itself in one sentence" -m "Co-Authored-By: Claude <model> <noreply@anthropic.com>"` · pasted: `git remote add origin https://github.com/<teaching-account>/first-build.git` · typed: `git push -u origin main` | N: "Now it's mine. Commit, with the co-author line, and push to my own repo." |
| 10 | 2:48–3:00 | Closing caption over the terminal | — | C: "Change it here. Copy it there. Run it there. Read what comes back. That's the loop." C (small): "Step by step: docs/first-build-on-a-device.md" |

Beats sum to 180 s. MEASURE[take-length]: the raw take will run longer, mostly model
time in beats 6–8; record the raw length and what was cut.

**The prompt**, exactly as in the guide's step 4:

```text
Write a small Python script called status.py that makes my Pi describe itself in one plain sentence, like "I have been awake for 4 minutes and I am using 14% of my memory." Copy it to the Pi, run it there, and check the sentence against uptime and free.
```

The trailer in beat 9 names the model the take actually used, by its full name.

## 3. Shot list

One continuous take, cut only where §4 rule 9 allows. Frame: the terminal window's
content area only, title bar and tab strip cropped. Font at least 20 pt; window about
100 × 30 so every command fits one line at 1080p.

| Shot | Beats | What must be visible | What must be redacted or kept out |
|---|---|---|---|
| S1 | 1 | The device's sentence, large, nothing else in frame | Anything above it in Claude Code's output that shows a path |
| S2 | 2 | `laptop $ ssh pi hostname` and `raspberrypi` | The laptop's hostname and username (handled by the prompt, §4 rule 2) |
| S3 | 3 | The three setup commands and `Initialized empty Git repository in …` | The full path git prints: it contains the home directory, so the recording user must be `student` (§4 rule 2) |
| S4 | 4 | `CLAUDE.md`: *The device* and *How to work*, readable | — |
| S5 | 5 | Claude Code's input box with the whole prompt visible before `Enter` | Claude Code's welcome box: account display name, email, organisation, working-directory path (§4 rule 4) |
| S6 | 6 | The file-creation prompt with the filename `status.py` and some of the code | The "don't ask again … in `<path>`" option text if it shows a path |
| S7 | 7 | Each of the three command prompts, the full command readable, and the output after each | As S6 |
| S8 | 8 | The sentence; the `uptime`/`free` output; the agent's one-line comparison | `uptime` prints the device's clock time; fine, but see §5 on the time zone |
| S9 | 9 | `git commit` summary line, `git push` ending in `main -> main` | Any GitHub account other than the course teaching account; any credential prompt (do the first sign-in off camera) |
| S10 | 10 | Caption only | — |

## 4. Capture and redaction rules

Adapted from [`docs/shot-list.md`](../docs/shot-list.md), *Capture rules*. Video is less
forgiving than stills: one frame with a name in it is enough, and blur on moving text
drifts.

1. **Redact by setup, not by blur.** Arrange the machine so nothing identifying is ever
   on screen. If something identifying appears, re-shoot that beat; do not blur video.
2. **Record as a separate local user named `student`.** A real laptop prompt shows the
   local username, and so does every path: `git init` prints the full path, Claude Code
   prints its working directory, and its "don't ask again" option names the folder.
   With a `student` account all of these read `/home/student/…`. Set the prompt to
   `PS1='laptop $ '` in that account. Claude Code must be installed and signed in for
   that user before recording; the instructor does the sign-in, off camera.
3. **Fresh permissions.** The recording user must have no saved Claude Code allow rules
   for `ssh` or `scp` (`/permissions` inside Claude Code shows them), or the prompts the
   video exists to show will not appear. Default permission mode only: not auto-accept,
   never `--dangerously-skip-permissions`.
4. **Claude Code's welcome box** can show the account's display name, the organisation
   and the working directory. MEASURE[welcome-box]: what version 2.1.x shows. Start the
   recording after it is clean, or crop it out of S5.
5. **Blanket redaction list, every frame:** local username and laptop hostname; any real
   IP address; host-key fingerprints; the "Last login … from" line (no interactive login
   is planned, so it should not appear); Claude account name and email; any GitHub
   account other than the course teaching account; key material; browser anything.
6. **Never show the recording laptop's `~/.ssh/config`.** On the emulator it reads
   `HostName 127.0.0.1`, `Port 5555` and an `IdentityFile` path with a username in it. It
   would show the emulator and a path. The student's three-line version is in the guide.
7. **Fresh device state.** Boot the emulator just before the take (SSH answers in about 75
   to 90 s), so `uptime` reads minutes, and delete `~/first-build` on the device first
   (`./pi-ssh 'rm -rf ~/first-build'`) so the `mkdir` is real.
8. **The output shown is that take's real output.** The cold open (S1) is cut from S8 of
   the same take. Re-take for a fumble, not for a nicer number.
9. **What may be cut:** model thinking time and waits, marked with a short "time skipped"
   caption. **What may not:** any command, any permission prompt in beats 6–8, any device
   output.
10. **Clean shell, no scrollback** from earlier sessions; `clear` before beat 2.
11. **Stop the emulator after the take** (`./stop-pi3.sh`); the laptop swaps while it runs.

## 5. What is emulated, and what that hides

The device in the take is not a Raspberry Pi. It is QEMU's `raspi3b` machine running the
real Raspberry Pi OS Lite image (Trixie, arm64, kernel `6.18.50+rpt-rpi-v8`), inside a
rootless podman container on the instructor's aarch64 Linux laptop. Its SSH port is
forwarded to the laptop's `127.0.0.1:5555`. It has 4 cores and shows 916 MiB of memory,
like a Pi 3B. It has no camera, no pins and no working `vcgencmd`, and its temperature
file is fixed; the build uses none of those, on purpose.

From the device's side, everything the video shows is real: the user is `pi`, the
hostname is `raspberrypi`, `python3` is 3.13.5, and the sentence comes from the guest
kernel's own `/proc/uptime` and `/proc/meminfo`. From step 3 on, the student's commands
and the shape of the output are the same on a real Pi.

What the emulator hides:

- **Writing the SD card** with Raspberry Pi Imager, and its customisation screens.
  MEASURE[imager-labels]: the guide's step 0 names settings, not exact labels.
- **The network.** The emulator is reached on loopback, not over Wi-Fi. Joining Wi-Fi,
  finding the Pi as `raspberrypi.local`, several Pis with the same name in one room, and
  campus Wi-Fi that may stop devices seeing each other were all untested.
  MEASURE[mdns-campus]: does `raspberrypi.local` resolve on the school network?
- **Password login.** The emulator's user was provisioned with a key and its SSH server
  has `PasswordAuthentication no`. The guide's first password prompt (step 1) and
  `ssh-copy-id` asking for that password (step 2c) were never seen.
  MEASURE[real-pi-first-login].
- **The student's laptop.** The host is Linux. macOS and Windows were not used.
  MEASURE[macos-ssh-copy-id]: is `ssh-copy-id` on current macOS, as the guide assumes?
  MEASURE[windows-key-copy]: the guide's PowerShell one-liner for Windows is untested.
- **Other Pis.** A Pi 4 or 5 has more memory, so its percentage will be lower; the
  sentence is still right. A Pi Zero or other older board may be slower to answer.
- **The clock.** The image's time zone is Europe/London, so plain `uptime` prints a time
  of day five hours ahead of New York in the take. A real Pi gets the zone Imager sets.
  The guide checks with `uptime -p`, which prints no clock; the agent may still run plain
  `uptime` on camera. Harmless, but a sharp viewer may ask.
- **Claude Code itself.** No Claude Code session was run (§6 says why). Whether the agent
  follows `CLAUDE.md`'s recipe, how many prompts appear and their wording, the folder
  trust dialog, and whether it checks its own output correctly are open:
  MEASURE[take-prompts], MEASURE[trust-dialog], MEASURE[agent-check].
- **GitHub.** The push went to a local bare repo. MEASURE[github-push]: a real first push
  to a new, empty GitHub repo, including the sign-in prompt.

## 6. Validation record, 2026-09-30/10-01

Run on the instructor's laptop against the emulator. A scratch folder stood in for the
student's laptop (shown below as `<laptop>`); the emulator's folder is `raspi-emu/`.
`~/.ssh/config` was not touched: every `ssh`/`scp` was given a scratch config with
`-F`, so that `ssh pi` resolved to the emulator the way a student's alias resolves to a
Pi. The `-F` flag is left out of the commands below. Output is verbatim except where
marked `<redacted>`.

### 6.1 The stand-in SSH config

```
Host pi
    HostName 127.0.0.1
    User pi
    Port 5555
    IdentityFile <laptop>/student_key
    IdentitiesOnly yes
    UserKnownHostsFile <laptop>/known_hosts
```

The first three lines are the guide's. `Port` and `HostName` are the emulator's
address. `IdentityFile` points at a throwaway "student" key made for this test (6.3), so
the emulator's own key was not what got tested. `UserKnownHostsFile` keeps the test out
of the real `known_hosts`.

### 6.2 Boot

`./run-pi3.sh` at 23:59:47 EDT; it printed the container ID and returned. `./pi-ssh true`
first succeeded **75 s** later.

### 6.3 Guide steps 1 and 2

**Step 1, first login by hand** (emulator form:
`ssh -i raspi-emu/id_pi -p 5555 pi@127.0.0.1`, fresh `known_hosts`, `yes` typed):

```
The authenticity of host '[127.0.0.1]:5555 ([127.0.0.1]:5555)' can't be established.
ED25519 key fingerprint is: SHA256:<redacted>
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
Warning: Permanently added '[127.0.0.1]:5555' (ED25519) to the list of known hosts.
Linux raspberrypi 6.18.50+rpt-rpi-v8 #1 SMP PREEMPT Debian 1:6.18.50-1+rpt1 (2026-09-11) aarch64

The programs included with the Debian GNU/Linux system are free software;
the exact distribution terms for each program are described in the
individual files in /usr/share/doc/*/copyright.

Debian GNU/Linux comes with ABSOLUTELY NO WARRANTY, to the extent
permitted by applicable law.
pi@raspberrypi:~$ hostname
raspberrypi
pi@raspberrypi:~$ exit
logout
Connection to 127.0.0.1 closed.
```

No password prompt, because the emulator logs in by key (§5). The prompt
`pi@raspberrypi:~$` matches the guide's "you know this worked when".

**Step 2, the alias:** `ssh pi hostname` → `raspberrypi`.

**Step 2a–c, the key.** `ssh-keygen -t ed25519 -N '' -f <laptop>/student_key` made a
throwaway key. Before copying it, the student config was refused, as expected:

```
pi@127.0.0.1: Permission denied (publickey).
```

`ssh-copy-id -i student_key.pub pi`, logging in with the emulator's key in place of a
password, first skipped the key: *"All keys were skipped because they already exist on
the remote system."* Its check logs in with whatever key the config offers, and the
emulator's key got in. With `-f` (force):

```
/usr/bin/ssh-copy-id: INFO: Source of key(s) to be installed: "./student_key.pub"

Number of key(s) added: 1
```

Then, with only the student key offered and `BatchMode=yes` (no prompts allowed, which
is how Claude Code runs `ssh`): `ssh pi hostname` → `raspberrypi`, exit code 0. A
student with one key and a password will not need `-f`.

### 6.4 Guide step 3

```
$ cp -r <class-repo>/examples/first-build-on-a-device <laptop>/first-build
$ cd <laptop>/first-build
$ ls -a
.  ..  CLAUDE.md  .gitignore  README.md
$ git init -b main
Initialized empty Git repository in <laptop>/first-build/.git/
$ git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.gitignore
	CLAUDE.md
	README.md

nothing added to commit but untracked files present (use "git add" to track)
```

`claude` was not run. A Claude Code session launched from inside the one doing this
validation was ruled out; the recorded take is the test of the prompt.

### 6.5 Guide steps 4–6, with the agent's part played by hand

Working only from the starter's `CLAUDE.md` and the step 4 prompt, this is the script
written as the agent, on the laptop:

```python
"""Make this device describe its own state in one plain sentence."""


def seconds_awake():
    # /proc/uptime holds two numbers; the first is seconds since boot.
    with open("/proc/uptime") as f:
        return float(f.read().split()[0])


def memory_used_percent():
    # /proc/meminfo lists memory in kB. "Available" is what programs can still use.
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            name, value = line.split(":")
            info[name] = int(value.split()[0])
    used = info["MemTotal"] - info["MemAvailable"]
    return round(100 * used / info["MemTotal"])


def plural(count, word):
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def how_long(seconds):
    minutes = int(seconds // 60)
    days, minutes = divmod(minutes, 24 * 60)
    hours, minutes = divmod(minutes, 60)
    parts = [plural(n, w) for n, w in ((days, "day"), (hours, "hour"), (minutes, "minute")) if n]
    if not parts:
        return "less than a minute"
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


print(f"I have been awake for {how_long(seconds_awake())} "
      f"and I am using {memory_used_percent()}% of my memory.")
```

The phrasing was checked on the laptop first: 59 s → *less than a minute*; 60 → *1
minute*; 240 → *4 minutes*; 3,660 → *1 hour and 1 minute*; 90,061 → *1 day, 1 hour and 1
minute*.

Then `CLAUDE.md`'s recipe, as the agent would run it:

```
$ ssh pi 'mkdir -p ~/first-build'
$ scp status.py pi:first-build/
$ ssh pi 'python3 ~/first-build/status.py'
I have been awake for 2 minutes and I am using 15% of my memory.
$ ssh pi 'uptime; free'
 05:02:28 up 2 min,  1 user,  load average: 1.07, 0.82, 0.34
               total        used        free      shared  buff/cache   available
Mem:          938980      137296      722612        3696      134700      801684
Swap:         937980           0      937980
```

Each `ssh`/`scp` round trip took about 0.6 s wall time, including the Python run. The
`mkdir` and `scp` print nothing on success. (`05:02:28` is the guest's Europe/London
clock; §5.)

**The check.** Straight from the device, a moment later:

```
157.82 430.61                       # /proc/uptime
MemTotal:         938980 kB
MemAvailable:     802200 kB
I have been awake for 2 minutes and I am using 15% of my memory.
```

- 157.82 s is 2 minutes 37 seconds; whole minutes, as the sentence says. `uptime` says
  `up 2 min`.
- (938,980 − 802,200) ÷ 938,980 = 14.6%, which rounds to 15%. `free`'s own used ÷ total,
  137,296 ÷ 938,980, is also 14.6%. (This `free`, procps on Trixie, computes *used* as
  total minus available, so the two agree by construction.)

**The sentence is correct.**

Step 6's own commands, about a minute later:

```
$ ssh pi 'free -h; uptime -p; python3 ~/first-build/status.py'
               total        used        free      shared  buff/cache   available
Mem:           916Mi       134Mi       705Mi       3.6Mi       131Mi       782Mi
Swap:          915Mi          0B       915Mi
up 3 minutes
I have been awake for 3 minutes and I am using 15% of my memory.
```

134 ÷ 916 = 14.6%. The guide's worked example uses these numbers.

On the device: `python3 --version` → `Python 3.13.5`; `ls -l ~/first-build` →
`-rw-r--r-- 1 pi pi 1235 Oct  1 05:02 status.py`. Nothing was installed on the device.

### 6.6 Guide step 7

```
$ git status          (four untracked files: .gitignore CLAUDE.md README.md status.py)
$ git add .
$ git status --short
A  .gitignore
A  CLAUDE.md
A  README.md
A  status.py
$ git commit -m "Make the device describe itself in one sentence" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
$ git log --oneline -1
beded98 Make the device describe itself in one sentence
```

The push went to a local bare repository standing in for an empty GitHub repo:

```
$ git remote add origin <laptop>/fake-github/first-build.git
$ git push -u origin main
To <laptop>/fake-github/first-build.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

`.gitignore` kept nothing out here, because nothing it names was present.

### 6.7 Troubleshooting texts, captured

| The guide's entry | What the emulator printed |
|---|---|
| scp into a missing folder | `scp: dest open "no-such-folder/": Failure` / `scp: failed to upload file status.py to no-such-folder/` |
| running a missing file | `python3: can't open file '/home/pi/no-such-folder/status.py': [Errno 2] No such file or directory` |
| device off (emulator stopped) | `ssh: connect to host 127.0.0.1 port 5555: Connection refused` |
| name not found (a made-up `.local` name, Linux laptop) | `ssh: Could not resolve hostname no-such-device.local: Name or service not known` |
| key not copied | `pi@127.0.0.1: Permission denied (publickey).` |

macOS words the name-not-found error differently after the colon; the guide quotes only
the part before it. The host-key-changed warning and the Windows notes were not
reproduced.

### 6.8 Clean-up

The throwaway key was removed from the guest's `~/.ssh/authorized_keys` (one key left,
the emulator's own) and `~/first-build` was deleted, so the take starts from a clean
device. `./stop-pi3.sh` returned 0; the serial log ended with the expected
`Kernel panic - not syncing: Attempted to kill init!` (see the script's comment), and
`podman ps -a` listed no `raspi-emu` container.

## 7. Where the guide's steps differ, emulator against a real Pi

| Guide step | On a real Pi | What was run here |
|---|---|---|
| 0 | Imager writes the card; Pi joins Wi-Fi | Not run. The image was pre-built for QEMU |
| 1 | `ssh pi@raspberrypi.local`, `yes`, password | `ssh -i raspi-emu/id_pi -p 5555 pi@127.0.0.1`, `yes`, no password |
| 2b | Three-line `Host pi` block | Same three lines plus `Port`, `IdentityFile`, `IdentitiesOnly`, `UserKnownHostsFile`, passed with `-F` |
| 2c | `ssh-copy-id pi`, asks for the password | `ssh-copy-id -f -i student_key.pub -F <config> pi`, logged in by the emulator's key; `-f` needed only because of that key |
| 3 | `claude` starts in the folder | `cp` and `git` run; `claude` not run |
| 4–5 | Claude Code writes, asks, runs | Played by hand; no permission prompts seen |
| 6 | Same commands | Same commands, against the emulator |
| 7 | Push to a new GitHub repo | Push to a local bare repo |

## 8. Still open

- MEASURE[take-prompts]: in the recorded take, how many permission prompts appear, their
  exact wording, whether the agent follows `CLAUDE.md`'s four-command recipe, and
  whether it names the file `status.py` as asked. **Answered, §9.3: four prompts; it
  followed the recipe and named the file as asked.**
- MEASURE[agent-check]: does the on-camera agent compare its sentence against `uptime`
  and `free` correctly, in one line a student can follow? **Answered, §9.3: correct, but
  five lines, not one.**
- MEASURE[trust-dialog]: does Claude Code ask to trust a new folder on first start?
  **Answered, §9.3: yes, and the highlight starts on "No, exit".**
- MEASURE[welcome-box]: what Claude Code's welcome box shows for the recording user.
  **Answered, §9.3: version, model and plan, folder. No name, no email.**
- MEASURE[take-length]: raw take length, and what was cut to reach 3:00. **Answered,
  §9.1: 169.5 s raw, nothing cut, nothing sped up; 2:57 with the cold open.**
- MEASURE[video-home]: where the video file lives so the guide can link to it.
  **Answered 2026-10-01, instructor: in the repo, `docs/videos/`.** Whether GitHub plays
  it in the page or offers a download is unchecked: MEASURE[video-plays].
- MEASURE[student-reads-video]: do students follow it? The captions carry all the
  narration; there is no audio. Ask after it has been shown.
- MEASURE[imager-labels]: the current Raspberry Pi Imager wording for hostname, user,
  Wi-Fi and SSH, and whether it offers to fill in the public key.
- MEASURE[real-pi-first-login]: steps 1 and 2 on a real Pi, with a password.
- MEASURE[mdns-campus]: does `raspberrypi.local` resolve on the school network?
- MEASURE[macos-ssh-copy-id]: is `ssh-copy-id` present on the students' macOS versions?
- MEASURE[windows-key-copy]: the PowerShell key-copy line in the guide's troubleshooting.
- MEASURE[github-push]: a first push to a new, empty GitHub repo, with sign-in.
- MEASURE[student-run]: one student with a real Pi follows the guide end to end. That is
  what moves the guide from **beta** to **validated**.

## 9. The recorded take, 2026-10-01

### 9.1 What was recorded

[`docs/videos/first-build-on-a-device.mp4`](../docs/videos/first-build-on-a-device.mp4):
1920 × 1080, H.264, 30 fps, **2:57**, 7.0 MB, no audio. The scripts that made it, the raw
terminal recordings and the repo the take produced are not in the repo; they sit on the
instructor's laptop in `raspi-emu/video-production/`.

- **A real session.** Claude Code 2.1.286, model `claude-sonnet-5-5`, default permission
  mode, on the instructor's laptop, acting on the emulated Pi of §5.
- **Typed by a script.** A small driver typed each line into a real terminal, waited for
  what was actually on screen, and pressed `Enter` on each prompt after a pause long
  enough to read it. The terminal output was recorded as an asciicast and rendered with
  agg 1.9.0 and ffmpeg.
- **Real time.** The raw take is 169.5 s. Nothing was cut and nothing was sped up; the
  cold open adds 8 s. Between sending the prompt and the final answer, 45.4 s passed, of
  which 25.5 s were the driver's own pauses on the four prompts, so the model and its
  commands took about 20 s.
- **One join.** The driver crashed just after `/exit` (a bug in the driver, not in the
  session). The commit was recorded a few minutes later in the same repo and joined at the
  shell prompt, where the next thing typed is `clear`. The first try at that second part
  made a commit and then failed a driver check; that commit was undone
  (`git update-ref -d HEAD`, files unstaged) and the part recorded again. The commit in
  the video is `ed80198`.
- **Captions, not narration.** The narration column of §2 became burned-in captions,
  shortened to be read rather than heard.

### 9.2 Where the take departs from the plan

| Plan | What was done, and why |
|---|---|
| §4 rule 2: record as a separate local user `student` | No second account (it needs an administrator password). The take ran in a private view of the filesystem (bubblewrap) in which the home directory appears as `/home/student`. SSH saw only a throwaway key and a one-host config; git used a throwaway identity. Nothing was copied; Claude Code was signed in as the instructor |
| §4 rule 3: fresh permissions | On camera `claude` is a shell function that adds `--setting-sources project,local --permission-mode default --model sonnet`. The instructor's own settings and hooks are not loaded, and the model is one most students have. The flags are not visible on screen |
| §2 beat 9: push to GitHub | Left out. No GitHub repo was made for a staged student; the closing caption points to step 7 of the guide. Closes nothing: MEASURE[github-push] stays open |
| §2 beat 1: cold open | A still of the final answer from the same take, enlarged, 8 s |
| §5, the clock | The guest's time zone was set to America/New_York before the take, as Imager would set it on a real Pi |
| §2 beats 6–8: about 65 s | 45 s. The session was quicker than planned and folded the run and the check into one command |

The emulator caption (beat 2) is in the video as drafted.

### 9.3 What Claude Code did

**The trust dialog** appeared on first start in the new folder: *"Accessing workspace:
/home/student/first-build. Quick safety check: Is this a project you created or one you
trust? …"* with two choices, **No, exit** and **Yes, I trust this folder**. The highlight
starts on **No, exit**; the take presses the down arrow, then `Enter`. The guide's step 3
now says so. It will not appear again for that folder on this laptop, so a re-take shows
no trust dialog.

**The welcome box** showed three lines: `Claude Code v2.1.286`, `Sonnet 5.5 · Claude
Max`, `~/first-build`. No account name, no email. The footer read `manual mode on`; later
in the take it also read `← 2 agents`, the instructor's other sessions.

**Four prompts**, each approved with plain **1. Yes**:

| # | It asked | The choices offered |
|---|---|---|
| 1 | *Do you want to create **status.py**?* (the whole file shown above it) | 1. Yes · 2. Yes, and switch to accept edits for this session · 3. No |
| 2 | `ssh pi 'mkdir -p ~/first-build'` · *This command requires approval. Do you want to proceed?* | 1. Yes · 2. Yes, and don't ask again for: `ssh pi *` · 3. Yes, and switch to auto mode · 4. No |
| 3 | `scp /home/student/first-build/status.py pi:first-build/` | as 2, with `scp *` |
| 4 | `ssh pi 'python3 ~/first-build/status.py; echo "--- uptime ---"; uptime; echo "--- free ---"; free'` | as 2 |

- It followed `CLAUDE.md`: the file is `status.py`, the folder is `~/first-build/`, and
  before each command it said in one sentence what the command does. It used the laptop
  file's full path in `scp`, and it folded the run and the check into one command.
- Every command prompt carries the line *"Tip: auto mode handles these prompts for you —
  choose 'switch to auto mode' below"*. The product nudges away from the habit the video
  teaches. The guide's step 5 now says to leave that choice alone.
- **The device's raw output is folded** to *Ran 1 shell command*. The sentence is on
  screen as the model's quotation of it: *"The Pi said: I have been awake for 7 minutes
  and I am using 14% of my memory."* The caption "that sentence came from the device" is
  true, but the viewer sees it through the model. MEASURE[unfold-output]: which key
  unfolds a command's output, so a re-take can show it raw.
- **The check was right:** `uptime` said `up 7 min`; `free` showed 938,980 total and
  803,300 available, so (938,980 − 803,300) ÷ 938,980 = 14.4%, which rounds to 14%. It
  took five lines to say so, not one. Run by hand a minute later, the script on the
  device printed *"I have been awake for 8 minutes and I am using 14% of my memory."*
- It did not commit, and said so.
- `status.py` as written: 34 lines, standard library only, reading `/proc/uptime` and
  `/proc/meminfo`; 1,073 bytes on the device.
- The hand-typed commit ends `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
  The name was read from the session's own transcript, not assumed.

### 9.4 Timeline of the video

| At | What |
|---|---|
| 0:00 | Cold open: the final answer, enlarged |
| 0:10 | `ssh pi hostname` → `raspberrypi`; the emulator caption |
| 0:24 | `cp -r` the starter, `cd`, `git init -b main` |
| 0:41 | `cat CLAUDE.md` |
| 0:59 | `claude`; the trust dialog at 1:01; the welcome box at 1:08 |
| 1:19 | The prompt is sent |
| 1:23, 1:32, 1:43, 1:52 | The four prompts |
| 2:05 | The answer and the check |
| 2:19 | `/exit`, then `clear` (the join, 2:23) |
| 2:25 | `git add .`, the commit with the trailer, `git log --oneline -1` |
| 2:45 | Closing caption, to 2:57 |

### 9.5 To record it again

In `raspi-emu/video-production/`: `stage.sh` is the private view, `take.py` and
`take2.py` type the session, `edit.py` and `captions.py` make the video. Start the
emulator, authorise the throwaway key on it, remove `~/first-build` on both sides, then
run the two takes and the edit. Stop the emulator afterwards.
