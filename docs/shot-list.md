# Shot list — *Setting up a Free Oracle Cloud Node for arm64 Ampere*

Phase 2 capture plan for [`oracle-ampere-node.md`](oracle-ampere-node.md). One row per
frame. Frames land in `docs/images/` and the draft's matching
`<!-- TODO-SCREENSHOT: ... -->` comment is replaced by the image at capture time.

**30 frames total** — 6 captured, 24 pending. 19 browser/console frames, 11 terminal
frames. Chapter 1 was captured 2026-09-01 from a live fresh signup; every other frame
is still to shoot.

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

One chapter 1 frame remains: **frame 7, the console landing page after first sign-in**,
which the fresh signup did not reach. It can be shot from either tenancy — it is a
post-signup screen — so it does not need a second fresh account.

Chapters 2–7 may be captured from the existing tenancy; nothing left on the list depends
on the account being new.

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
| 7 | 1 | `ch01-console-home.png` | **pending** | The console landing page after first sign-in, with the region indicator legible | Tenancy name, account email/avatar, any OCID, any resource names |
| 8 | 2 | `ch02-keygen-macos.png` | pending | macOS Terminal running `ssh-keygen -t ed25519`: the file-location prompt, passphrase prompt, and the fingerprint block | Fingerprint string, randomart square, local username inside the key path |
| 9 | 2 | `ch02-keygen-windows.png` | pending | The same command in Windows PowerShell — the point is that it is identical | Fingerprint, randomart, Windows username in the path |
| 10 | 2 | `ch02-public-key.png` | pending | `cat ~/.ssh/id_ed25519.pub` output as one line, with the `ssh-ed25519` prefix legible | The key body; the trailing `user@host` comment; local username in the path |
| 11 | 3 | `ch03-create-wizard-top.png` | pending | Top of the create-instance wizard: name field, compartment selector, availability-domain selector | Compartment/tenancy names, any OCID |
| 12 | 3 | `ch03-image-ubuntu-aarch64.png` | pending | Image selection with **Ubuntu 24.04** chosen and the **aarch64/arm64** architecture label visible in the same frame | Tenancy/compartment names |
| 13 | 3 | `ch03-shape-a1flex.png` | pending | Shape panel with **VM.Standard.A1.Flex** selected and the OCPU/memory controls reading **4** and **24 GB**; any "Always Free eligible" marking | Tenancy/compartment names |
| 14 | 3 | `ch03-networking-defaults.png` | pending | The networking section in its **untouched default state**: create-new-VCN/subnet defaults and the public-IP option enabled | Any pre-existing VCN/subnet names from the capture tenancy, OCIDs |
| 15 | 3 | `ch03-ssh-key-paste.png` | pending | The add-SSH-keys panel with the paste option selected, showing where the public key goes | All key material; the file name if it contains a username |
| 16 | 3 | `ch03-boot-volume-size.png` | pending | The boot-volume section with the custom-size field filled in, plus any nearby text stating the free allowance | Tenancy/compartment names |
| 17 | 3 | `ch03-instance-running.png` | pending | Instance detail page: state **RUNNING** and the public-IP field present in frame | The IP address itself, instance OCID, tenancy/compartment, availability-domain identifier if tenancy-specific |
| 18 | 3 | `ch03-out-of-capacity.png` | pending | The out-of-capacity error exactly as the console presents it, so a student recognizes it instantly | Any request/trace identifiers in the message, tenancy names |
| 19 | 3 | `ch03-security-list-ingress.png` | pending | The security-list ingress-rule form: source CIDR, protocol, destination-port fields | VCN/security-list names, compartment, OCIDs, any existing rules with real addresses |
| 20 | 3 | `ch03-iptables-open-port.png` | pending | A terminal **on the node**: the `sudo iptables -I INPUT 5 -p tcp --dport <port> -j ACCEPT` command, then a listing of the INPUT chain with the new ACCEPT rule sitting **above** the REJECT rule — the whole point of the frame is that ordering | Hostname suffix after `ubuntu@`, any addresses in the rule listing or scrollback, anything in prior scrollback |
| 21 | 4 | `ch04-reserved-ip-create.png` | pending | The create-reserved-public-IP form **and** the resulting entry in the reserved-IP list showing an available, unattached state | The address, compartment name, OCID |
| 22 | 4 | `ch04-vnic-ipv4-addresses.png` | pending | The VNIC's IPv4 Addresses list **before** the change, with the ephemeral public IP entry visible, and enough breadcrumb to show the Instance → Attached VNICs → VNIC path | All addresses (public and private), VNIC OCID, instance name if tenancy-identifying |
| 23 | 4 | `ch04-assign-reserved.png` | pending | The edit dialog with the reserved public IP being selected/assigned | All addresses, OCIDs, reservation name if it identifies the tenancy |
| 24 | 5 | `ch05-host-key-prompt.png` | pending | The first-connection authenticity prompt with the `yes/no` question visible | The fingerprint string, the host address, local username in the prompt |
| 25 | 5 | `ch05-uname-aarch64.png` | pending | The `ubuntu@` prompt, the typed `uname -m`, and `aarch64` on the next line — the payoff frame, keep it tight | Hostname suffix after `ubuntu@` if tenancy-identifying, any address in scrollback |
| 26 | 5 | `ch05-htop.png` | pending | `htop` running with **4 CPU meters** and the **~24 GB** memory total clearly readable | Hostname in the header, any usernames beyond `ubuntu`/`root` in the process list |
| 27 | 5 | `ch05-df-h.png` | pending | `df -h` output with the root filesystem's enlarged size visible | Hostname in prompt |
| 28 | 6 | `ch06-ssh-config.png` | pending | The `~/.ssh/config` `Host` block open in an editor, showing `Host` / `HostName` / `User` lines | The `HostName` address, local username in the file path and title bar |
| 29 | 6 | `ch06-instance-actions.png` | pending | The instance action menu showing **Stop / Reboot / Terminate** together in one frame | Instance name, OCID, tenancy/compartment, IP |
| 30 | 7 | `ch07-node-at-work.png` | pending | A terminal on the node doing real work — a build or install running, ideally with all 4 cores busy — as the closing payoff | Hostname suffix, address, any project paths that identify a real repo |

---

## ASK-OPERATOR items to resolve during this same session

| Ch | Question | Nearest frame |
|----|----------|---------------|
| 3 | Exact console menu path and button label to reach the create-instance wizard | 11 |
| 3 | Exact Always Free block-storage total to quote as the boot-volume ceiling | 16 |
| 4 | Exact console path and labels for **creating** a Reserved Public IP (the attach-side path is already confirmed) | 21 |
| 6 | Does Oracle publish a specific idle threshold for reclamation that can be quoted, or does the guide stay qualitative? | — |
