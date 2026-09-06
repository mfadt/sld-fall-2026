# Shot list — *Setting up a Free Oracle Cloud Node for arm64 Ampere*

Phase 2 capture plan for [`oracle-ampere-node.md`](oracle-ampere-node.md). One row per
frame. Frames land in `docs/images/` and the draft's matching
`<!-- TODO-SCREENSHOT: ... -->` comment is replaced by the image at capture time.

**43 frames total** — 34 captured, 7 pending, 1 optional, 1 dropped. 32 browser/console
frames, 10 terminal frames. Chapter 1 is complete; chapter 3's main path is captured end to end
(wizard open → Running instance) **and its open-a-port box is now fully illustrated**;
**chapter 4 is complete, create *and* attach, closing on the Instances list**; and
chapter 5's front door — the fingerprint question and the first login — is captured.

**Everything still pending is a terminal frame** (chapters 2, 3, 5, 6, 7), plus two
console frames that cannot be forced: frame 23 (the instance **Details** tab, now
non-blocking — see its row) and frame 24 (out-of-capacity, which cannot be staged at
all).

**Nothing pending blocks publication.** Every chapter's main path is illustrated end to
end; what remains would deepen chapters that already work.

Note: 8 `TODO-SCREENSHOT` markers cover these 7 pending frames — frame 23 is
referenced from two places (see its row). Frame 9 (Windows keygen) was dropped by
instructor ruling 2026-09-02 and its marker removed; see its row.

## Capture rules

1. **The instructor drives every screen involving an account, a password, a card, a
   CAPTCHA, or accepting terms.** Those frames are captured with the fields *empty* —
   the point is that the student recognizes the page, not that they see it filled in.
2. **Redact at capture time, never later.** A frame with an unredacted address or
   identifier must not be written to this repo at all, not even briefly. Crop first,
   blur second, save third.
3. **Blanket redaction list, every frame, whether or not the row repeats it:** account
   email, tenancy/compartment names, any OCID, any real public IP address, MAC addresses,
   fully qualified domain names, host-key fingerprints, key material, browser profile
   name/avatar, browser tabs and bookmarks, any local username visible in a filesystem
   path, and — on terminal frames — the **"Last login … from"** address, which is the
   *operator's own* location, not the node's.
   (Private `10.0.0.x` addresses inside the student's own VCN may stay: the guide already
   teaches that range as `10.0.0.0/24`, and they identify nothing.)
3a. **Read every blur back at 4× zoom before saving.** A hand-placed blur bar that misses
   its text by 30px is invisible at browser scale and perfectly legible in the committed
   PNG. This has happened once (frame 31, session 3) and it is the only redaction failure
   mode that survives a careful eye.
4. **Crop tight.** Frame the control being described plus enough surrounding chrome to
   locate it. Full-window screenshots carry identifiers into the corners.
5. **Terminal frames:** use a clean shell with a short, generic prompt and a legible
   font size. Nothing from prior sessions in scrollback.
6. **Verify labels while you are there.** Every console label in the draft is provisional
   until this session confirms it, and each ASK-OPERATOR item below has a frame nearby —
   answer it in the same pass.
7. **If a screen cannot be captured cleanly, leave the TODO marker in place.** A missing
   image is a known gap; an invented or unredacted one is a defect.

## Capture-tenancy note — chapter 1 is done

**Resolved 2026-09-01: chapter 1 was captured from a live fresh signup**, which is the
version that shows students the screens they will actually face. Frames 1–6 are filed and
redacted; the chapter 1 prose was rewritten to follow them in order, and the facts
harvested off those screens (the US$300-plus-Always-Free split, one account per person,
the tenancy-name and home-region permanence, and the virtual/prepaid card refusal) are now
console-verified rather than inherited.

Chapters 2–7 may be captured from the existing tenancy; nothing left on the list depends
on the account being new.

## Capture session 2 (2026-09-01) — chapter 1 closed, chapter 3 corrected

Twelve more frames landed: the console Home page (closing chapter 1) and eleven from the
create-instance wizard, which is now captured end to end — wizard open, image, shape,
security, networking, storage, review, provisioning, Running. Three things the live
console said that the draft had wrong, all now fixed in the guide:

1. **The wizard is a four-step stepped flow** — 1 Basic information, 2 Security,
   3 Networking, 4 Storage — with **Previous**/**Next** and a *Tasks Completed N of 4*
   progress bar, not the single scrolling page the draft assumed. Chapter 3 is now
   structured as those four steps.
2. **The Networking step has no usable default.** It opens on *Select existing virtual
   cloud network* + *Select existing subnet*, which on a fresh tenancy is a dead end: an
   empty, **required** Subnet dropdown. The student must select **Create new virtual
   cloud network** and **Create new public subnet**. That correction added a frame
   (the stuck state) — recognizing it is the lesson.
3. **The four steps are followed by a fifth pane, Review, and the Create button is
   there** — not at the bottom of Storage. The progress bar still counts to 4 of 4.
4. **The networking detour can silently cost you the public IP.** This run's Review pane
   read `Public IPv4 address: No`, after a mid-state console note saying *"You must
   select a public subnet to assign a public IPv4 address."* The guide now makes students
   check the assignment on step 3, and gives a calm box at Review saying the fix is
   chapter 4, not a restart.

Two screens were not on the original list at all and needed frames of their own: the
**Security** step, and the **Review** pane.

**Resolved from the uncropped originals:** the **Add SSH keys** panel is at the **bottom
of step 3 Networking**, below the IPv6 section and that step's Advanced options, with the
collapsed *Storage 4* and *Review* rows beneath it. The guide's SSH-key section now sits
inside step 3.6 with an explicit "keep scrolling" beat, and that ASK-OPERATOR is struck.

Still open in chapter 3 at the end of session 2: the Always Free block-storage total —
the Storage step does *not* state it. **Resolved in session 4** from Oracle's public
free-tier page (frame 19).

---

## Frames

| # | Ch | Filename | Status | What must be visible | What must be redacted |
|---|----|----------|--------|----------------------|------------------------|
| 1 | 1 | `ch01-free-tier-page.png` | captured | The `oracle.com/cloud/free` page: the **Start for free** button and the three-step explanation (US$300 / 30 days, Pay As You Go, Always Free continues) | Browser tab strip, bookmarks, profile avatar, any signed-in account chrome |
| 2 | 1 | `ch01-signup-form.png` | captured | **Account Information**: billing country, first/last name, email, the *I am human* check, **Verify my email**, Terms of Use, and the left sidebar's one-account-per-person eligibility notice | First and last name, email address; any autofilled values |
| 3 | 1 | `ch01-account-details.png` | captured | Password rules with their green ticks, *Passwords Matched*, the **Corporate / Individual** customer-type choice with Individual selected, and the **Cloud Account/Tenancy Name** field with Oracle's cannot-be-changed / visible-in-login-URL warning legible | Password and confirm-password fields, the tenancy name itself, name and email above them |
| 4 | 1 | `ch01-address-region.png` | captured | The **Address Information** step and — the reason for the frame — the left sidebar summary showing **Home Region** | Street address, city, ZIP, phone number, username/email, tenancy name (region and state may stay) |
| 5 | 1 | `ch01-card-verification.png` | captured | **Payment/Identity Verification — You will not be charged**: the verification-hold note, the virtual/prepaid/single-use refusal, the logo-debit-card acceptance, *Thank you for verifying your details* with the green check, the **Agreement** box and **Start my free trial** | All card digits, expiry, cardholder name; username and tenancy name in the sidebar. Instructor drives this screen |
| 6 | 1 | `ch01-provisioning.png` | captured | The full-bleed *Please wait while we finish setting up your account…* screen — chapter 1's closing image | Nothing account-identifying should be in frame; check the browser chrome |
| 7 | 1 | `ch01-console-home.png` | **captured** | Console **Home** after first sign-in: the amber *Free Tier account / You are in a Free Trial* banner, the region name in the top bar, and the **Build** panel's **Create a VM instance** link | Tenancy name, account email/avatar, any OCID, any resource names |
| 8 | 2 | `ch02-keygen-macos.png` | **captured** | macOS Terminal running `ssh-keygen -t ed25519`: the file-location prompt, passphrase prompt, and the fingerprint block | Fingerprint string, randomart square, local username inside the key path. **Redacted by cropping (title bar off) + solid black blocks, not blur:** the whole SHA256 fingerprint line (its `dave@…local` comment included), the entire randomart square, and `dave` in each `/Users/dave/…` path. Read back at 4× before commit. Verified 2026-09-02 |
| 9 | 2 | `ch02-keygen-windows.png` | **dropped** (instructor ruling 2026-09-02) | Was: the same command in Windows PowerShell. Not worth a frame — most students in the course are on Macs, and the guide's step 2.2 already gives the command once for both platforms; the prose carries the Windows path in text (steps 2.1–2.4). Its TODO marker is removed from the guide | — |
| 10 | 2 | `ch02-public-key.png` | **captured** | `cat ~/.ssh/id_ed25519.pub` output as one line, with the `ssh-ed25519` prefix legible | The key body; the trailing `user@host` comment; local username in the path. **Cropped to the `cat` command plus its output lines; solid black blocks, not blur:** the key body (leaving `ssh-ed25519` legible) and the `dave@…local` comment. The command path uses `~`, so no username in it. Read back at 4× before commit. Verified 2026-09-02 |
| 11 | 3 | `ch03-create-wizard-top.png` | **captured** | Wizard **step 1 Basic information**: Name and compartment fields, **Placement** with its *Ampere A1 in any availability domain* warning and the three AD cards, the default image (Oracle Linux 9), and the *Tasks Completed 0 of 4* bar | Instance name, compartment/tenancy names, any OCID |
| 12 | 3 | `ch03-image-ubuntu.png` | **captured** | **Select an image**: the OS tiles with **Ubuntu** chosen, and the image rows — including the decoy **Canonical Ubuntu 22.04 Minimal aarch64** — with **Canonical Ubuntu 24.04** selected | Compartment/tenancy names |
| 13 | 3 | `ch03-shape-a1flex.png` | **captured** | **Browse all shapes**: the **Ampere** series tile, **VM.Standard.A1.Flex** with its **Always Free-eligible** badge, the OCPU/memory columns, and the expanded **4** / **24** fields | Compartment/tenancy names |
| 14 | 3 | `ch03-security-defaults.png` | **captured** | Wizard **step 2 Security**: **Shielded instance** on by default, the Secure Boot / Measured Boot / TPM toggles, and the amber confidential-computing notice that looks alarming and is not | Nothing account-identifying should be in frame |
| 15 | 3 | `ch03-networking-stuck.png` | **captured** | Wizard **step 3 Networking** untouched: *Select existing virtual cloud network* + *Select existing subnet*, empty dropdowns, **Subnet** marked **Required**. The dead end students must recognize | Compartment names in the two compartment dropdowns, any pre-existing VCN/subnet names, OCIDs |
| 16 | 3 | `ch03-networking-resolved.png` | **captured** | The same step after selecting **Create new virtual cloud network** + **Create new public subnet**: auto-filled `vcn-`/`subnet-` names, **CIDR block 10.0.0.0/24**, empty VNIC name | Compartment names, OCIDs |
| 17 | 3 | `ch03-ssh-keys.png` | **captured** | The **Add SSH keys** panel — **at the bottom of step 3 Networking** — with all four options (generate for me / upload `.pub` / paste / no keys), upload chosen and a 99-byte `.pub` listed | The uploaded file's name, all key material |
| 18 | 3 | `ch03-boot-volume.png` | **captured** | Wizard **step 4 Storage**: the custom-size toggle on, **Boot volume size 145 GB**, VPU **10** / *Balanced*, the stated **46.6 GB** default, and the *Tasks Completed 3 of 4* bar | Account avatar; compartment names |
| 19 | 3 | `ch03-free-tier-storage.png` | **captured** | Oracle's public **Services available on Oracle Cloud Free Tier** page, filtered to **Storage**: the **Block Volume Storage** card reading *"Always Free — Up to 2 block volumes, 200 GB total. Plus 5 volume backups"* — the ceiling behind the guide's 145 GB recommendation. Adjacent cards (Object Storage 20 GB, Archive 20 GB) are in frame and optional to cite | Nothing tenancy-specific — this is a public marketing page, signed out. Crop the browser chrome |
| 20 | 3 | `ch03-review.png` | **captured** | The **Review** pane: Basic information / Placement / Image / Shape / Management read back, with **Canonical Ubuntu 24.04**, **VM.Standard.A1.Flex**, *4 core OCPU, 24 GB memory*, the *Tasks Completed 4 of 4* bar and the **Create** button | Instance name, compartment name, account avatar |
| 21 | 3 | `ch03-provisioning-work-request.png` | **captured** | The instance page mid-build: the amber **Provisioning** badge beside the name, and the **Work requests** tab showing *Create instance* **In progress**, 15% | Instance name if tenancy-identifying, OCIDs, account avatar |
| 22 | 3 | `ch03-instance-running.png` | **captured** | The same page after the build: the green **Running** badge and *Create instance* **Succeeded**, 100% — the pair with frame 20 is the whole beat | As above. Note this frame is the **Work requests** tab, so it carries no IP address |
| 23 | 3+4 | `ch03-instance-details-ip.png` | **pending — NON-BLOCKING** | The instance page's **Details** tab with the **Public IP address** field populated. **Cross-wired: one frame, two homes** — chapter 3 step 3.9 (find your address) and chapter 4 step 4.4. **No longer blocks anything:** frame 34 (Instances list) now carries the populated-address proof, and chapter 4 closes on it. Keep this row for the *generous* version — the same tab also carries the full image name (`Canonical-Ubuntu-24.04-aarch64-…`, cited in step 3.9) and the **Instance access** section's `Username: ubuntu` (cited in step 5.1), so **one frame would picture all three citations at once**. Shoot it if there is time; ship without it if there isn't | The address itself, instance OCID, tenancy/compartment, AD identifier |
| 24 | 3 | `ch03-out-of-capacity.png` | pending (opportunistic — cannot be staged) | The out-of-capacity error exactly as the console presents it, so a student recognizes it instantly | Any request/trace identifiers in the message, tenancy names |
| 25 | 3 | `ch03-security-list-rules.png` | **captured** | The VCN's **Default Security List**, **Security rules** tab: the **Ingress Rules** table with the three defaults — **TCP, source `0.0.0.0/0`, destination port 22, *SSH Remote Login Protocol*** plus two ICMP rules — and the **Add Ingress Rules** button. Also carries the page's own two-door sentence: *"Instance traffic is controlled by firewall rules on each Instance in addition to this Security List"* | Compartment/tenancy names, OCIDs. The date-stamped `vcn-`/security-list name may stay — the guide already teaches that auto-naming pattern |
| 26 | 3 | `ch03-security-list-ingress.png` | **captured** | The **Add Ingress Rules** form, **empty and never submitted**: **Stateless** toggle off, **Source Type CIDR**, empty **Source CIDR** marked *Required*, **IP Protocol TCP**, empty **Source Port Range** / **Destination Port Range**, **Description**, and the **+ Another Ingress Rule** / **Add Ingress Rules** buttons | Nothing filled in, by design — the frame is for recognition, and the guide tells students to supply their own values |
| 27 | 3 | `ch03-iptables-open-port.png` | **captured** | A terminal **on the node**, showing the full list-change-list cycle: `sudo iptables -L INPUT -n --line-numbers` **before** (five rules, **REJECT at 5**), the insert `sudo iptables -I INPUT 5 -p tcp --dport 8080 -j ACCEPT` **printing nothing**, then the same listing **after** (six rules, `ACCEPT … tcp dpt:8080` at **5**, REJECT pushed to **6**). The ordering *and* the silent success are both the point | **Redacted by cropping — no blurring needed or applied.** The crop starts at the first command, so no prior scrollback is in view; the prompt carries only the generic date-stamped instance name; and every address in the listing is the `0.0.0.0/0` wildcard. Verified 2026-09-01 |
| 28 | 4 | `ch04-reserved-ip-list-empty.png` | **captured** | The **Reserved public IPv4 addresses** page reached via Networking → IP management → Reserved public IPs, **empty** (*No items to display*), with the **Reserve public IP address** button — the student's before-state | Compartment name in the applied-filters chip, account avatar |
| 29 | 4 | `ch04-reserved-ip-create.png` | **captured** | The **Reserve public IP address** form: name field, both compartment selectors, **IP address source: Oracle**, collapsed Tags, and the submit button | The name typed in, both compartment names, account avatar |
| 30 | 4 | `ch04-reserved-ip-available.png` | **captured** | The list after reserving: one row, state **Available** in green, and **dashes in the VNIC and IP pool columns** — the create-first checkpoint the chapter leans on | The reservation name, the address itself, compartment chip |
| 31 | 4 | `ch04-networking-tab.png` | **captured** | The instance's **Networking** tab: the **Primary VNIC** panel with **Public IPv4 address** `–` beside a real **Private IPv4 address**, and — at the bottom — the **Attached VNICs** table with its single row, the **Primary VNIC** chip, and the row's **⋮**. Wrong floor #1 | Internal FQDN, the row's **MAC address** and truncated **FQDN** cell, compartment names, account avatar |
| 32 | 4 | `ch04-vnic-details.png` | **captured** | The VNIC's **Details** tab: **VNIC Information** left, **Primary IP Information** right with **Public IP address** and **Public IP OCID** both `–`, and the tab row **Details / IP administration / Monitoring / Security / Tags**. Wrong floor #2 — read-only | MAC address, compartment, VNIC OCID, private-IP OCID, FQDN |
| 33 | 4 | `ch04-attach-edit-dialog.png` | **captured** | The **Edit Private IP Address** panel: **Public IP type** radios (**No public IP / Ephemeral public IP / Reserved public IP**) with Reserved selected, **Select Existing Reserved IP Address** vs **Create new Reserved IP Address**, the compartment + reservation dropdowns, the **Route Table** radios, and **Update** | FQDN, both dropdown values (compartment and reservation name) |
| 34 | 4 | `ch04-ip-administration-attached.png` | **captured** | The **IP administration** tab after the attach: the **IPv4 addresses** row showing the private address **(Primary IP)** *and* a public address marked **(Reserved)** — plus the open **⋮** menu (Copy ×3, **Edit**, Manage tags, Reserve IPv4 address) showing where Edit lives | The public address itself, FQDN |
| 35 | 4 | `ch04-instance-list-with-ip.png` | **captured** | The **Instances** list after the attach: the row's **Public IP** column **populated** beside the **Private IP**, state **Running**, **VM.Standard.A1.Flex**, **4** OCPUs / **24** GB — and the Always Free allowance **Warning** banner across the top. Chapter 4's closing verification, and the page students will actually use to re-find their address | The public address itself, the applied-filters compartment chip, account avatar |
| 36 | 5 | `ch05-ssh-fingerprint-prompt.png` | **captured** | The first connection: *"The authenticity of host … can't be established"*, the **ED25519 key fingerprint** line, *"This key is not known by any other names"*, and the **(yes/no/[fingerprint])** question | The fingerprint string, the host address, the key path and local username in the typed command |
| 37 | 5 | `ch05-ssh-first-login.png` | **captured** | The whole first login: *"Warning: Permanently added … to the list of known hosts"*, the banner **"Welcome to Ubuntu 24.04.4 LTS (GNU/Linux 6.17.0-1020-oracle aarch64)"**, the system-information block (**Usage of /: 1.4% of 139.41GB**, **IPv4 address for enp0s6**), and the new **`ubuntu@…:~$`** prompt | The host address, the **"Last login … from"** source address (it is the *student's* location), the key path in the typed command |
| 38 | 5 | `ch05-uname-aarch64.png` | **optional — covered by frame 37** | Was the architecture payoff frame. Frame 37's welcome banner already prints `aarch64`, so this is no longer needed to make the point; `uname -m` stays in the prose as a reinforcement command. Shoot only if a spare tight frame is wanted | Hostname suffix after `ubuntu@`, any address in scrollback |
| 39 | 5 | `ch05-htop.png` | pending | `htop` running with **4 CPU meters** and the **~24 GB** memory total clearly readable | Hostname in the header, any usernames beyond `ubuntu`/`root` in the process list |
| 40 | 5 | `ch05-df-h.png` | pending | `df -h` output with the root filesystem's enlarged size visible | Hostname in prompt |
| 41 | 6 | `ch06-ssh-config.png` | pending | The `~/.ssh/config` `Host` block open in an editor, showing `Host` / `HostName` / `User` lines | The `HostName` address, local username in the file path and title bar |
| 42 | 6 | `ch06-instance-actions.png` | pending | The instance action menu showing **Stop / Reboot / Terminate** together in one frame | Instance name, OCID, tenancy/compartment, IP |
| 43 | 7 | `ch07-node-at-work.png` | pending | A terminal on the node doing real work — a build or install running, ideally with all 4 cores busy — as the closing payoff | Hostname suffix, address, any project paths that identify a real repo |

## Week 11 frames — *Self-hosted AI kit* runbook

Captured during the runbook's demo run ([`self-hosted-ai-kit-runbook.md`](self-hosted-ai-kit-runbook.md)),
2026-09-02 and 2026-09-03, on the 4 OCPU / 24 GB node (`nproc` = 4 in every frame). Same
capture rules as above. These are the Phase 1 frames for the Week 11 guide; only W1 is
embedded in the runbook itself, at step 0.1.

| # | Step | Filename | Status | What must be visible | What must be redacted |
|---|------|----------|--------|----------------------|-----------------------|
| W1 | 0.1 | `ch-w11-limits-a1.png` | **captured** 2026-09-02 | **Limits, quotas and usage** filtered to Compute, search box reading `standard-A1`: the `standard-a1-core-count` row **Dynamic / 4 / Dynamic** and the `standard-a1-memory-count` row **Dynamic / 24 / Dynamic**, with Service Limit, Usage and Available columns legible | Tenancy name in the **Compartment** row — solid black block, read back at 4×. Browser chrome, sidebar and the Scope row (tenancy-prefixed AD name) cropped away |
| W2 | 7 | `ch-w11-verbose-stats.png` | **captured** 2026-09-02 | `ollama run qwen3.5:0.8b --verbose` statistics **twice** in one frame: thinking on (2766 tokens in 1m17s, eval rate 35.55 tokens/s) then `/set nothink` and the same question (44 tokens in 1.5 s, 38.30 tokens/s) — the thinking-costs-time lesson in one screen | Konsole title bar (node address) cropped. No hostname, prompt suffix or *Last login* line in frame — only Ollama's `>>>` prompt |
| W3 | 8 | `ch-w11-htop-pull.png` | **captured** 2026-09-03 | `htop -d 5` on the node during `ollama pull qwen3.5:4b`: four core bars at 0–15 %, `ollama serve` threads at single-digit CPU, **422M / 23.4G** memory — the *network-bound* half of the pair | Title bar and tab strip (address) cropped; htop shows no hostname. Cropped to the header plus the top process rows |
| W4 | 8 | `ch-w11-htop-run.png` | **captured** 2026-09-03 | Same `htop` while the 4B model answers a 600-word prompt: **all four cores 100 %**, `llama-server` threads at 17.3 % MEM, **4.49G / 23.4G** — the *CPU-bound* half. Also satisfies frame 43's brief (`ch07-node-at-work.png`) if chapter 7 wants a ready-made frame | As W3 |
| W5 | 20 | `ch-w11-webui-welcome.png` | planned | Open WebUI's welcome screen at `localhost:3000` through the tunnel, before the first account exists; the address bar in frame, because `localhost` is the lesson | Nothing personal is on screen yet |
| W6 | 20 | `ch-w11-webui-signup-off.png` | planned | Admin Panel → Settings → Admin → Authentication with **New Sign ups** toggled off, Save visible | Admin account name and avatar |
| W7 | 21 | `ch-w11-webui-chat.png` | planned | One chat with `qwen3.5:4b` in the model picker and a short answer on screen | Account name and avatar; no chat text that names a student |

## Per-frame notes, capture session 2

- **7 · `ch01-console-home.png`** — closes chapter 1. Also answered the wizard menu-path
  question: the primary route is **Home → Build → Create a VM instance**; the hamburger
  menu → **Compute → Instances** is the alternate, and is now a `<details>` box rather
  than the main path. The amber Free-Tier banner in this frame is the one that appears on
  every console page; the guide explains it here, once.
- **11 · `ch03-create-wizard-top.png`** — established the stepped flow (numbered
  **1 Basic information**, footer *Tasks Completed 0 of 4*, Previous/Next). Placement
  offers **three** AD cards, and Oracle's own warning above them says Ampere A1 instances
  can be created in **any** availability domain — cited twice in the guide: in step 3.2
  and in the out-of-capacity box, where it demotes AD-hopping in favour of retry timing.
- **12 · `ch03-image-ubuntu.png`** — filename changed from the planned
  `ch03-image-ubuntu-aarch64.png`, because **there is no aarch64 label on the 24.04 row**.
  The default OS is Oracle Linux 9; the student clicks **Change image** → **Ubuntu** tile
  → the **Canonical Ubuntu 24.04** row. The list also offers **Canonical Ubuntu 22.04
  Minimal aarch64**, which is a decoy: architecture follows the *shape*, not the image
  row. The guide now carries that as an explicit warning.
- **13 · `ch03-shape-a1flex.png`** — reached via **Change shape → Browse all shapes →
  Ampere**. The **Always Free-eligible** badge is the student's receipt; OCPU and memory
  read `4 (80 max)` and `24 (512 max)`, and the expanded fields are already 4 and 24.
- **14 · `ch03-security-defaults.png`** — a frame the original list did not have. Step 2
  needs about two sentences in the guide: the defaults are already right (Shielded
  instance on), the confidential-computing warning is normal, click Next.
- **15 · `ch03-networking-stuck.png`** — the frame that carries the correction. Nothing
  in the console tells the student what is wrong; the empty **Required** Subnet field is
  the only signal. Shoot the pair together or neither reads.
- **16 · `ch03-networking-resolved.png`** — replaces the planned
  `ch03-networking-defaults.png`, which was named for an assumption that turned out to be
  false. Auto-filled names are date-stamped (`vcn-YYYYMMDD-HHMM`); the guide tells
  students to keep them. **Gap:** the **Public IPv4 address assignment** section sits
  below the fold in this frame, so the state of its control is not captured. The guide
  therefore tells students to scroll down and check it, without describing the control.
  Fold it into this frame on a re-shoot if the wizard is opened again.
- **17 · `ch03-ssh-keys.png`** — the panel is headed **Add SSH keys** and offers four
  options: *Generate a key pair for me*, *Upload public key file (.pub)*, *Paste public
  key*, *No SSH keys*. The captured state is **upload**, with a 99-byte `.pub` listed.
  **Placement confirmed from the uncropped original: bottom of step 3 Networking.** The
  guide teaches upload as primary (with the hidden-dotfolder tip — Ctrl+H on Linux,
  Cmd+Shift+. on macOS), paste as an equal alternative, and warns off the other two:
  *Generate a key pair for me* hands the student a second key to manage, *No SSH keys*
  locks them out. If this frame is ever re-shot, include the step header so the placement
  is visible in the published frame too.
- **18 · `ch03-boot-volume.png`** — replaces the planned `ch03-boot-volume-size.png`.
  Step 4 states the default boot volume as **46.6 GB**, which gives the guide a real
  before/after (46.6 → 145). It does **not** state the Always Free block-storage total,
  so that ASK-OPERATOR stays open and needs a different source.
- **19 · `ch03-review.png`** — a whole pane the draft did not know existed: after step 4
  comes **Review**, and the **Create** button lives there, not on Storage. It reads every
  choice back with per-section **Edit** buttons, which makes it the guide's last cheap
  moment to catch a wrong image or shape. *Shape build* spells out "4 core OCPU, 24 GB
  memory" — the cleanest verification line in the chapter.
- **19 · `ch03-review.png`**, continued — this run's Review pane also read
  **`Public IPv4 address: No`**, the downstream cost of the networking detour. That is now
  a teaching beat rather than an embarrassment: check the assignment on step 3, and if the
  review says No, chapter 4 attaches a permanent address to the running instance, which is
  both the plan and the repair.
- **20 + 21 · `ch03-provisioning-work-request.png` / `ch03-instance-running.png`** — a
  before/after pair on the instance page: amber **Provisioning** badge with the work
  request *In progress* at 15%, then green **Running** with *Succeeded* at 100%. The work
  request ran **01:25:20 → 01:25:55 UTC, 35 seconds**, so the guide says "typically under
  a minute" rather than "a few minutes." Both frames are the **Work requests** tab, so
  **neither shows a public IP** — hence new frame 23 on the **Details** tab, which is
  where students actually get their address.

### Chapter 4, create-first half (same session)

- **26 · `ch04-reserved-ip-list-empty.png`** — resolves the chapter-4 ASK-OPERATOR by
  proving the navigation: **Networking → IP management → Reserved public IPs**, page
  titled **Reserved public IPv4 addresses**, button **Reserve public IP address**. The
  empty *No items to display* table is now the chapter's opening beat: the student's own
  before-state.
- **27 · `ch04-reserved-ip-create.png`** — the form is almost empty of decisions: a name,
  two prefilled compartments, **IP address source: Oracle**, and Tags. The guide says the
  name is cosmetic (`my-node-ip`) and that the address is what matters.
- **28 · `ch04-reserved-ip-available.png`** — the checkpoint the chapter's whole design
  rests on: state **Available**, **dash** in VNIC, **dash** in IP pool. The guide teaches
  those dashes as proof that the replacement exists before anything is removed, and
  generalises it once: make the replacement before you remove the original.

Chapter 4's **attach** half was shot in session 3, below. The shared frame 23 is still
outstanding.

---

## Capture session 3 (2026-09-01) — chapter 4's attach half, chapter 5's front door

Six frames landed (29–34), and chapter 4 is now complete end to end. Two of the six carry
corrections; one carried a redaction defect that was caught and fixed before commit.

### The attach path is six levels deep, and two of them are decoys

The single most important thing this session established. The path is:

**Instance → Networking tab → Attached VNICs → your VNIC → IP administration tab →
the row's ⋮ menu → Edit**

The operator got lost **twice**, in the two places students will: once on the instance's
**Networking** tab, once on the **VNIC's Details** tab. Both pages display **Public IP
address** prominently and neither can change it. That is not a footnote — it is the
pedagogy of the section, and step 4.4 is now built around it: each floor is a named
"door" with its own verification, and the two decoys are labelled *wrong floor* in the
prose before the student can waste time hunting for a control that isn't there.

Frames 31 and 32 exist **to be recognized, not admired**. If either is ever re-shot, the
requirement is that the read-only `–` in the Public IP row stays legible; that dash is
the whole point of the frame.

### Label correction — "IPv4 addresses section" → **IP administration** tab

The draft told students to look for an *"IPv4 addresses section"* on the VNIC. **The
console prints no such label.** The **tab** is named **IP administration**; **IPv4
addresses** is the heading of the *table inside it*. Corrected everywhere in chapter 4
(the one-line path map, door 4, and the ephemeral-swap fallback box), and the guide now
carries a short note naming the old wording, because students will meet it in other
guides.

### Two more things the live console said

- **The `IP lifetime` column lies, or at least lags.** Frame 34 was taken *after* a
  successful attach and the column still read **Ephemeral**, while the **Public IP
  address** cell correctly read the address followed by **(Reserved)**. The guide's
  verification is therefore pinned to the `(Reserved)` marker, with an explicit
  "ignore the IP lifetime column" caution. Without that caution this frame would read as
  a failed attach.
- **The Edit dialog can create the reservation inline.** It offers **Create new Reserved
  IP Address** beside **Select Existing Reserved IP Address**. The chapter's create-first
  order still stands, and the reason is now written down in a `<details>` aside: step
  4.3's checkpoint (state **Available**, dash in **VNIC**) proves the replacement exists
  *before* anything on the machine is touched. Inline creation collapses those two moments
  into one click.

### Redaction defect found and fixed — frame 31

`ch04-networking-tab.png` arrived with its two blur bars on the Attached VNICs row
**misaligned by roughly 30px**, sitting above the text they were meant to cover. The
row's **MAC address** and a truncated **FQDN** fragment were fully legible. Both cells
were re-redacted with solid blocks before the frame was committed; the rest of that
frame's redactions (Internal FQDN, avatar) were correct, as were all of frames 32–37.

**Rule this reinforces:** a blur that is *present* is not a blur that *lands*. Zoom into
every redacted cell at capture time and read it back. Blur bars applied by hand drift,
and a screenshot at browser scale hides a 30px offset completely.

### Chapter 5's front door — frames 36 and 37

Frame 37 turned out to be unusually productive: five separate teaching facts, all
console-verified, from one screenshot.

- **`aarch64` is in the welcome banner**: *"Welcome to Ubuntu 24.04.4 LTS (GNU/Linux
  6.17.0-1020-oracle aarch64)"*. Students verify the architecture **before running any
  command**, which makes frame 38 (`uname -m`) redundant as proof — it is now marked
  optional, and `uname -m` survives in the prose as a reinforcement command.
- **`Usage of /: 1.4% of 139.41GB`** — the 145 GB boot volume reads as ~139 GB. The guide
  now heads off "where did my disk go?" with the units/overhead explanation, and gives the
  discriminating test: a few percent low is correct, 40-something GB means the custom size
  never took.
- **`IPv4 address for enp0s6: 10.0.0.122` is the PRIVATE address.** The public address the
  student just connected to **does not appear in the banner at all**. This reliably
  confuses people, so the guide says plainly: don't look for your address here.
- **The prompt becomes `ubuntu@<instance-name>:~$`** — chapter 5's "you are now ON the
  node" verification, and now sourced from a real frame rather than described.
- **Privacy, and the reason for one of this frame's redactions:** the **"Last login … from
  …"** line shows the address the student last connected *from* — their home or studio,
  not the node. It is redacted here for that reason, and the guide now tells students to
  redact it in their own screenshots before posting one in the class repo. This belongs on
  the blanket redaction list for every future terminal frame.

Frame 36 carries one cosmetic wrinkle worth knowing before a re-shoot: the captured
command includes `-i ~/.ssh/…`, which the guide's own instructions do not use. The prose
now notes the difference in one sentence rather than pretending it isn't there. A re-shoot
should use the plain `ssh ubuntu@<address>` form.

### Three console-verified facts harvested without frames

All three are quoted as text in the guide. None needs a screenshot, and none should get a
TODO marker.

1. **The allowance banner on the Instances list page**, quoted verbatim in chapter 3: the
   first **3,000 OCPU hours and 18,000 GB hours per month** free for `VM.Standard.A1.Flex`
   — *"equivalent to 4 OCPUs and 24 GB of memory"* — plus two `E2.1.Micro` instances. This
   is now the citation behind the full-4/24 recommendation, and the guide does the
   arithmetic in front of the student: 3,000 ÷ 4 ≈ 750 hours ≈ one full month. **The
   allowance is sized for exactly one always-on 4-OCPU node.** That reframes "take the
   whole allowance" from advice into arithmetic, and kills the intuition that a smaller
   machine is thriftier.
2. **The instance Details page prints the image's full name**,
   `Canonical-Ubuntu-24.04-aarch64-2026.08.25-0`. Wired into step 3.9 as the after-the-fact
   payoff for step 3.3's decoy warning: the plain **Canonical Ubuntu 24.04** row *was* the
   arm64 image all along — the console just doesn't say so until the machine exists.
3. **The Details page's Instance access section prints `Username: ubuntu`.** Cited in step
   5.1 so students see that the console told them the login name, rather than taking the
   guide's word for it.

If frame 23 is ever shot, facts 2 and 3 are on that same Details tab — capture enough of
it to show the image name and the Instance access section, and all three of chapter 3's
and 5's text citations gain a picture for free.

---

## Capture session 4 (2026-09-01) — the arc closes, and the port box gets its pictures

Four frames (19, 25, 26, 35). **This is the session that took the guide from "publishable
with gaps" to "no gap that blocks publication" — and it empties the ASK-OPERATOR list.**

### 35 · `ch04-instance-list-with-ip.png` — chapter 4's closing verification

The **Instances** list after the attach, with the **Public IP** column **populated**. This
is the after-state that closes the arc, and it is better than the frame it substitutes
for (23): a student re-finding their address in Week 6 goes to the *list*, not to a
VNIC's IP administration tab. Chapter 4 now ends there, on a single row that reads back
**Running**, the public address, the private address, **VM.Standard.A1.Flex**, **4**, and
**24** — three chapters of decisions in one line.

It also quietly re-cites the allowance banner from chapter 3: the same **Warning** banner
is across the top of this page, which is where that quotation came from. The guide points
at that on the way past.

**Consequence for frame 23:** downgraded to **non-blocking**. It stays on the list because
one generous Details-tab frame would picture the image name *and* `Username: ubuntu` *and*
the address together — but nothing waits on it now.

### 25 + 26 · the security-list pair — chapter 3's open-a-port box

Both frames were shot on this path, which is worth recording because it is a walk:
**hamburger → Networking → Virtual cloud networks → your VCN → the default security list
→ Security rules tab → Add Ingress Rules.** The guide now prints that path rather than
waving at "the console's networking section."

**Frame 25 does double duty, and the second job is the better one.**

1. *The obvious job:* it shows the three default ingress rules, so the student sees what
   they are adding to.
2. *The better job:* **the first default rule is why chapter 5 worked.** TCP, source
   `0.0.0.0/0`, destination port **22**, described by Oracle as *SSH Remote Login
   Protocol*. Nobody configured that — the wizard's default network shipped with SSH
   already open. Chapter 5 now gets one sentence pointing at it ("you opened no firewall
   to get here"), which turns an invisible convenience into a thing the student knows
   about before they need to change it.

**And the page states the two-door lesson in Oracle's own words**, in a single line under
the heading: *"Instance traffic is controlled by firewall rules on each Instance in
addition to this Security List."* The open-a-port box has always taught that the console
rule and the on-node `iptables` rule are both required; it now quotes the console saying
so. **"In addition to" is the whole lesson**, and having it in Oracle's voice rather than
ours is worth more than another paragraph of explanation.

**Frame 26 — the empty form.** Captured deliberately **blank and never submitted**. That
was the right call and should be preserved on any re-shoot: the frame's job is
recognition, and a form with someone else's port and CIDR in it invites copying. The
guide now walks the fields with concrete guidance (`0.0.0.0/0` for from-anywhere;
**Destination** Port Range is the port on the *node*, which is the one people reverse;
Stateless stays off; Source Port Range stays empty) and says plainly that the pictured
form was not submitted and the student submits their own.

One field earned an extra sentence: **Description**. It is optional and everyone skips it.
The guide argues for thirty seconds spent there, because in eight weeks it is the
difference between confidently deleting a rule and leaving a door open out of uncertainty.

### What is left, and why none of it blocks

| Frame | Why it is still open |
|---|---|
| 23 (instance Details) | Non-blocking — frame 35 covers the proof |
| 24 (out-of-capacity) | **Cannot be staged.** Opportunistic only |
| 38 (uname) | **Optional** — frame 37's banner already prints `aarch64` |
| 39, 40 (htop, df -h) | Terminal frames, "look at your computer" |
| 41, 42 (ssh config, instance actions) | One editor frame, one console menu |
| 43 (node at work) | The closing payoff image; wants a real build running |

### Redaction concern closed

The availability-domain identifiers in frame 11 carry the demo tenancy's four-letter AD
prefix. **Instructor ruling (2026-09-01): leave the frames as they are.** The prefix is
scoped to a tenancy that is deliberately course-linked and it spells nothing sensitive.
The rule that stands: **no prose repeats it**, and the guide's text refers only to
*AD 1 / AD 2 / AD 3*.

---

## ASK-OPERATOR items — **one re-opened 2026-09-02**

| Ch | Question | Nearest frame |
|----|----------|---------------|
| 3, 6 | **OPEN (re-opened 2026-09-02; evidence gathered 2026-09-03 in `docs/self-hosted-ai-kit-runbook.md` step 0.1, which also walks to the Limits page):** Is the Always Free A1 allowance still 4 OCPU / 24 GB after the 30-day trial, or 2 OCPU / 12 GB as reported halved on 2026-06-15 (enforced from 2026-08-18)? Frame 35's banner still says 4/24 on a trial tenancy. Settle via the *Always Free Resources* doc page, the tenancy's **Limits, Quotas and Usage → Compute** A1 rows, or what happens to the demo node about 10/2. If 2/12: revise step 3.4's shape numbers, the 3,000-OCPU-hour arithmetic, chapter 0's Week 11 promise, and add a day-25 resize-or-pay decision to chapter 6. See `docs/self-hosted-ai-kit-plan-b.md` §7 | 35 |
| 3 | ~~Exact console menu path and button label to reach the create-instance wizard~~ **RESOLVED 2026-09-01 (frame 7):** Home → **Build** → **Create a VM instance**; alternate route hamburger menu → **Compute** → **Instances** | 7 |
| 3 | ~~Which wizard step contains the *Add SSH keys* panel?~~ **RESOLVED 2026-09-01 (uncropped original of frame 17):** the bottom of **step 3 Networking**, below the IPv6 section and that step's Advanced options | 17 |
| 3 | ~~Exact Always Free block-storage total to quote as the boot-volume ceiling~~ **RESOLVED 2026-09-01 (frame 19):** Oracle's free-tier page, Block Volume Storage card — *"Up to 2 block volumes, 200 GB total. Plus 5 volume backups."* Step 3.7 now teaches both limits (the 200 GB total that the boot volume counts against, and the 2-volume cap that is another argument for one big node); chapter 6 points at the backups | 19 |
| 4 | ~~Exact console path and labels for **creating** a Reserved Public IP~~ **RESOLVED 2026-09-01 (frame 28):** menu → **Networking** → **IP management** → **Reserved public IPs**, then the **Reserve public IP address** button | 28 |
| 6 | ~~Does Oracle publish a specific idle threshold for reclamation that can be quoted?~~ **RESOLVED 2026-09-01 — stays qualitative.** No publishable threshold exists to plan against, and forum numbers are guesswork. Step 6.3 now says so explicitly ("don't go looking for the exact rule") and teaches the weekly-login habit instead. No frame needed | — |
