# Shot list — *Setting up a Free Oracle Cloud Node for arm64 Ampere*

Phase 2 capture plan for [`oracle-ampere-node.md`](oracle-ampere-node.md). One row per
frame. Frames land in `docs/images/` and the draft's matching
`<!-- TODO-SCREENSHOT: ... -->` comment is replaced by the image at capture time.

**37 frames total** — 21 captured, 16 pending. 26 browser/console frames, 11 terminal
frames. Chapter 1 is complete, chapter 3's main path is captured end to end (wizard open
→ Running instance), and chapter 4's create-first half is captured. Everything still
pending is a terminal frame, chapter 4's attach half, chapter 5–7, or one of chapter 3's
two side paths (out-of-capacity, opening a port).

Note: 17 `TODO-SCREENSHOT` markers cover these 16 pending frames — frame 22 is
referenced from two places (see its row).

## Capture rules

1. **The instructor drives every screen involving an account, a password, a card, a
   CAPTCHA, or accepting terms.** Those frames are captured with the fields *empty* —
   the point is that the student recognizes the page, not that they see it filled in.
2. **Redact at capture time, never later.** A frame with an unredacted address or
   identifier must not be written to this repo at all, not even briefly. Crop first,
   blur second, save third.
3. **Blanket redaction list, every frame, whether or not the row repeats it:** account
   email, tenancy/compartment names, any OCID, any real public or private IP address,
   host-key fingerprints, key material, browser profile name/avatar, browser tabs and
   bookmarks, and any local username visible in a filesystem path.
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

Still open in chapter 3: the Always Free block-storage total — the Storage step does *not*
state it, so it needs another source.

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
| 8 | 2 | `ch02-keygen-macos.png` | pending | macOS Terminal running `ssh-keygen -t ed25519`: the file-location prompt, passphrase prompt, and the fingerprint block | Fingerprint string, randomart square, local username inside the key path |
| 9 | 2 | `ch02-keygen-windows.png` | pending | The same command in Windows PowerShell — the point is that it is identical | Fingerprint, randomart, Windows username in the path |
| 10 | 2 | `ch02-public-key.png` | pending | `cat ~/.ssh/id_ed25519.pub` output as one line, with the `ssh-ed25519` prefix legible | The key body; the trailing `user@host` comment; local username in the path |
| 11 | 3 | `ch03-create-wizard-top.png` | **captured** | Wizard **step 1 Basic information**: Name and compartment fields, **Placement** with its *Ampere A1 in any availability domain* warning and the three AD cards, the default image (Oracle Linux 9), and the *Tasks Completed 0 of 4* bar | Instance name, compartment/tenancy names, any OCID |
| 12 | 3 | `ch03-image-ubuntu.png` | **captured** | **Select an image**: the OS tiles with **Ubuntu** chosen, and the image rows — including the decoy **Canonical Ubuntu 22.04 Minimal aarch64** — with **Canonical Ubuntu 24.04** selected | Compartment/tenancy names |
| 13 | 3 | `ch03-shape-a1flex.png` | **captured** | **Browse all shapes**: the **Ampere** series tile, **VM.Standard.A1.Flex** with its **Always Free-eligible** badge, the OCPU/memory columns, and the expanded **4** / **24** fields | Compartment/tenancy names |
| 14 | 3 | `ch03-security-defaults.png` | **captured** | Wizard **step 2 Security**: **Shielded instance** on by default, the Secure Boot / Measured Boot / TPM toggles, and the amber confidential-computing notice that looks alarming and is not | Nothing account-identifying should be in frame |
| 15 | 3 | `ch03-networking-stuck.png` | **captured** | Wizard **step 3 Networking** untouched: *Select existing virtual cloud network* + *Select existing subnet*, empty dropdowns, **Subnet** marked **Required**. The dead end students must recognize | Compartment names in the two compartment dropdowns, any pre-existing VCN/subnet names, OCIDs |
| 16 | 3 | `ch03-networking-resolved.png` | **captured** | The same step after selecting **Create new virtual cloud network** + **Create new public subnet**: auto-filled `vcn-`/`subnet-` names, **CIDR block 10.0.0.0/24**, empty VNIC name | Compartment names, OCIDs |
| 17 | 3 | `ch03-ssh-keys.png` | **captured** | The **Add SSH keys** panel — **at the bottom of step 3 Networking** — with all four options (generate for me / upload `.pub` / paste / no keys), upload chosen and a 99-byte `.pub` listed | The uploaded file's name, all key material |
| 18 | 3 | `ch03-boot-volume.png` | **captured** | Wizard **step 4 Storage**: the custom-size toggle on, **Boot volume size 145 GB**, VPU **10** / *Balanced*, the stated **46.6 GB** default, and the *Tasks Completed 3 of 4* bar | Account avatar; compartment names |
| 19 | 3 | `ch03-review.png` | **captured** | The **Review** pane: Basic information / Placement / Image / Shape / Management read back, with **Canonical Ubuntu 24.04**, **VM.Standard.A1.Flex**, *4 core OCPU, 24 GB memory*, the *Tasks Completed 4 of 4* bar and the **Create** button | Instance name, compartment name, account avatar |
| 20 | 3 | `ch03-provisioning-work-request.png` | **captured** | The instance page mid-build: the amber **Provisioning** badge beside the name, and the **Work requests** tab showing *Create instance* **In progress**, 15% | Instance name if tenancy-identifying, OCIDs, account avatar |
| 21 | 3 | `ch03-instance-running.png` | **captured** | The same page after the build: the green **Running** badge and *Create instance* **Succeeded**, 100% — the pair with frame 20 is the whole beat | As above. Note this frame is the **Work requests** tab, so it carries no IP address |
| 22 | 3+4 | `ch03-instance-details-ip.png` | pending | The instance page's **Details** tab with the **Public IP address** field populated. **Cross-wired: one frame, two homes** — chapter 3 step 3.9 (find your address) and chapter 4 step 4.4 (the reserved address is attached). Shoot it *after* chapter 4's attach, when the field actually holds the reserved address | The address itself, instance OCID, tenancy/compartment, AD identifier |
| 23 | 3 | `ch03-out-of-capacity.png` | pending (opportunistic — cannot be staged) | The out-of-capacity error exactly as the console presents it, so a student recognizes it instantly | Any request/trace identifiers in the message, tenancy names |
| 24 | 3 | `ch03-security-list-ingress.png` | pending | The security-list ingress-rule form: source CIDR, protocol, destination-port fields | VCN/security-list names, compartment, OCIDs, any existing rules with real addresses |
| 25 | 3 | `ch03-iptables-open-port.png` | pending | A terminal **on the node**: the `sudo iptables -I INPUT 5 -p tcp --dport <port> -j ACCEPT` command, then a listing of the INPUT chain with the new ACCEPT rule sitting **above** the REJECT rule — the whole point of the frame is that ordering | Hostname suffix after `ubuntu@`, any addresses in the rule listing or scrollback, anything in prior scrollback |
| 26 | 4 | `ch04-reserved-ip-list-empty.png` | **captured** | The **Reserved public IPv4 addresses** page reached via Networking → IP management → Reserved public IPs, **empty** (*No items to display*), with the **Reserve public IP address** button — the student's before-state | Compartment name in the applied-filters chip, account avatar |
| 27 | 4 | `ch04-reserved-ip-create.png` | **captured** | The **Reserve public IP address** form: name field, both compartment selectors, **IP address source: Oracle**, collapsed Tags, and the submit button | The name typed in, both compartment names, account avatar |
| 28 | 4 | `ch04-reserved-ip-available.png` | **captured** | The list after reserving: one row, state **Available** in green, and **dashes in the VNIC and IP pool columns** — the create-first checkpoint the chapter leans on | The reservation name, the address itself, compartment chip |
| 29 | 4 | `ch04-vnic-ipv4-addresses.png` | pending | The VNIC's IPv4 Addresses list **before** the change, and enough breadcrumb to show the Instance → Attached VNICs → VNIC path | All addresses (public and private), VNIC OCID, instance name if tenancy-identifying |
| 30 | 4 | `ch04-assign-reserved.png` | pending | The edit dialog with the reserved public IP being selected/assigned | All addresses, OCIDs, reservation name if it identifies the tenancy |
| 31 | 5 | `ch05-host-key-prompt.png` | pending | The first-connection authenticity prompt with the `yes/no` question visible | The fingerprint string, the host address, local username in the prompt |
| 32 | 5 | `ch05-uname-aarch64.png` | pending | The `ubuntu@` prompt, the typed `uname -m`, and `aarch64` on the next line — the payoff frame, keep it tight | Hostname suffix after `ubuntu@` if tenancy-identifying, any address in scrollback |
| 33 | 5 | `ch05-htop.png` | pending | `htop` running with **4 CPU meters** and the **~24 GB** memory total clearly readable | Hostname in the header, any usernames beyond `ubuntu`/`root` in the process list |
| 34 | 5 | `ch05-df-h.png` | pending | `df -h` output with the root filesystem's enlarged size visible | Hostname in prompt |
| 35 | 6 | `ch06-ssh-config.png` | pending | The `~/.ssh/config` `Host` block open in an editor, showing `Host` / `HostName` / `User` lines | The `HostName` address, local username in the file path and title bar |
| 36 | 6 | `ch06-instance-actions.png` | pending | The instance action menu showing **Stop / Reboot / Terminate** together in one frame | Instance name, OCID, tenancy/compartment, IP |
| 37 | 7 | `ch07-node-at-work.png` | pending | A terminal on the node doing real work — a build or install running, ideally with all 4 cores busy — as the closing payoff | Hostname suffix, address, any project paths that identify a real repo |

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
  **neither shows a public IP** — hence new frame 22 on the **Details** tab, which is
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

Chapter 4's **attach** half (frames 29, 30 and the shared frame 22) is still to shoot.
The guide keeps its TODO markers there and never describes those dialogs.

### Redaction concern closed

The availability-domain identifiers in frame 11 carry the demo tenancy's four-letter AD
prefix. **Instructor ruling (2026-09-01): leave the frames as they are.** The prefix is
scoped to a tenancy that is deliberately course-linked and it spells nothing sensitive.
The rule that stands: **no prose repeats it**, and the guide's text refers only to
*AD 1 / AD 2 / AD 3*.

---

## ASK-OPERATOR items to resolve during this same session

| Ch | Question | Nearest frame |
|----|----------|---------------|
| 3 | ~~Exact console menu path and button label to reach the create-instance wizard~~ **RESOLVED 2026-09-01 (frame 7):** Home → **Build** → **Create a VM instance**; alternate route hamburger menu → **Compute** → **Instances** | 7 |
| 3 | ~~Which wizard step contains the *Add SSH keys* panel?~~ **RESOLVED 2026-09-01 (uncropped original of frame 17):** the bottom of **step 3 Networking**, below the IPv6 section and that step's Advanced options | 17 |
| 3 | Exact Always Free block-storage total to quote as the boot-volume ceiling. **Not on the Storage step** (it states only the 46.6 GB default and "service limits apply") — needs another source | 18 |
| 4 | ~~Exact console path and labels for **creating** a Reserved Public IP~~ **RESOLVED 2026-09-01 (frame 26):** menu → **Networking** → **IP management** → **Reserved public IPs**, then the **Reserve public IP address** button | 26 |
| 6 | Does Oracle publish a specific idle threshold for reclamation that can be quoted, or does the guide stay qualitative? | — |
