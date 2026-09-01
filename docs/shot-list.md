# Shot list — *Setting up a Free Oracle Cloud Node for arm64 Ampere*

Phase 2 capture plan for [`oracle-ampere-node.md`](oracle-ampere-node.md). One row per
frame. Frames land in `docs/images/` and the draft's matching
`<!-- TODO-SCREENSHOT: ... -->` comment is replaced by the image at capture time.

**26 frames total.** 15 console frames, 11 terminal frames.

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

## Capture-tenancy note

A fresh free-tier signup shows the chapter 1 screens a student actually faces; an
existing tenancy skips them and shows post-setup state. If a fresh signup is not
practical before the deadline, capture chapters 2–7 from the existing tenancy and ship
chapter 1 prose-only with its four TODO markers intact.

---

## Frames

| # | Ch | Filename | What must be visible | What must be redacted |
|---|----|----------|----------------------|------------------------|
| 1 | 1 | `ch01-signup-form.png` | Top of the free-tier signup form, fields **empty**, enough branding that the page is recognizable | Nothing typed in frame; any pre-filled email or country from browser autofill |
| 2 | 1 | `ch01-card-verification.png` | The identity-verification step, all card fields **empty**, and any on-screen text stating this is verification not payment | All card fields must be blank — do not fill, do not blur-after; billing address |
| 3 | 1 | `ch01-console-home.png` | The console landing page after first sign-in, with the region indicator legible | Tenancy name, account email/avatar, any OCID, any resource names |
| 4 | 2 | `ch02-keygen-macos.png` | macOS Terminal running `ssh-keygen -t ed25519`: the file-location prompt, passphrase prompt, and the fingerprint block | Fingerprint string, randomart square, local username inside the key path |
| 5 | 2 | `ch02-keygen-windows.png` | The same command in Windows PowerShell — the point is that it is identical | Fingerprint, randomart, Windows username in the path |
| 6 | 2 | `ch02-public-key.png` | `cat ~/.ssh/id_ed25519.pub` output as one line, with the `ssh-ed25519` prefix legible | The key body; the trailing `user@host` comment; local username in the path |
| 7 | 3 | `ch03-create-wizard-top.png` | Top of the create-instance wizard: name field, compartment selector, availability-domain selector | Compartment/tenancy names, any OCID |
| 8 | 3 | `ch03-image-ubuntu-aarch64.png` | Image selection with **Ubuntu 24.04** chosen and the **aarch64/arm64** architecture label visible in the same frame | Tenancy/compartment names |
| 9 | 3 | `ch03-shape-a1flex.png` | Shape panel with **VM.Standard.A1.Flex** selected and the OCPU/memory controls reading **4** and **24 GB**; any "Always Free eligible" marking | Tenancy/compartment names |
| 10 | 3 | `ch03-networking-defaults.png` | The networking section in its **untouched default state**: create-new-VCN/subnet defaults and the public-IP option enabled | Any pre-existing VCN/subnet names from the capture tenancy, OCIDs |
| 11 | 3 | `ch03-ssh-key-paste.png` | The add-SSH-keys panel with the paste option selected, showing where the public key goes | All key material; the file name if it contains a username |
| 12 | 3 | `ch03-boot-volume-size.png` | The boot-volume section with the custom-size field filled in, plus any nearby text stating the free allowance | Tenancy/compartment names |
| 13 | 3 | `ch03-instance-running.png` | Instance detail page: state **RUNNING** and the public-IP field present in frame | The IP address itself, instance OCID, tenancy/compartment, availability-domain identifier if tenancy-specific |
| 14 | 3 | `ch03-out-of-capacity.png` | The out-of-capacity error exactly as the console presents it, so a student recognizes it instantly | Any request/trace identifiers in the message, tenancy names |
| 15 | 3 | `ch03-security-list-ingress.png` | The security-list ingress-rule form: source CIDR, protocol, destination-port fields | VCN/security-list names, compartment, OCIDs, any existing rules with real addresses |
| 16 | 3 | `ch03-iptables-open-port.png` | A terminal **on the node**: the `sudo iptables -I INPUT 5 -p tcp --dport <port> -j ACCEPT` command, then a listing of the INPUT chain with the new ACCEPT rule sitting **above** the REJECT rule — the whole point of the frame is that ordering | Hostname suffix after `ubuntu@`, any addresses in the rule listing or scrollback, anything in prior scrollback |
| 17 | 4 | `ch04-reserved-ip-create.png` | The create-reserved-public-IP form **and** the resulting entry in the reserved-IP list showing an available, unattached state | The address, compartment name, OCID |
| 18 | 4 | `ch04-vnic-ipv4-addresses.png` | The VNIC's IPv4 Addresses list **before** the change, with the ephemeral public IP entry visible, and enough breadcrumb to show the Instance → Attached VNICs → VNIC path | All addresses (public and private), VNIC OCID, instance name if tenancy-identifying |
| 19 | 4 | `ch04-assign-reserved.png` | The edit dialog with the reserved public IP being selected/assigned | All addresses, OCIDs, reservation name if it identifies the tenancy |
| 20 | 5 | `ch05-host-key-prompt.png` | The first-connection authenticity prompt with the `yes/no` question visible | The fingerprint string, the host address, local username in the prompt |
| 21 | 5 | `ch05-uname-aarch64.png` | The `ubuntu@` prompt, the typed `uname -m`, and `aarch64` on the next line — the payoff frame, keep it tight | Hostname suffix after `ubuntu@` if tenancy-identifying, any address in scrollback |
| 22 | 5 | `ch05-htop.png` | `htop` running with **4 CPU meters** and the **~24 GB** memory total clearly readable | Hostname in the header, any usernames beyond `ubuntu`/`root` in the process list |
| 23 | 5 | `ch05-df-h.png` | `df -h` output with the root filesystem's enlarged size visible | Hostname in prompt |
| 24 | 6 | `ch06-ssh-config.png` | The `~/.ssh/config` `Host` block open in an editor, showing `Host` / `HostName` / `User` lines | The `HostName` address, local username in the file path and title bar |
| 25 | 6 | `ch06-instance-actions.png` | The instance action menu showing **Stop / Reboot / Terminate** together in one frame | Instance name, OCID, tenancy/compartment, IP |
| 26 | 7 | `ch07-node-at-work.png` | A terminal on the node doing real work — a build or install running, ideally with all 4 cores busy — as the closing payoff | Hostname suffix, address, any project paths that identify a real repo |

---

## ASK-OPERATOR items to resolve during this same session

| Ch | Question | Nearest frame |
|----|----------|---------------|
| 1 | Exact live free-tier signup URL to print in the guide | 1 |
| 3 | Exact console menu path and button label to reach the create-instance wizard | 7 |
| 3 | Exact Always Free block-storage total to quote as the boot-volume ceiling | 12 |
| 4 | Exact console path and labels for **creating** a Reserved Public IP (the attach-side path is already confirmed) | 17 |
| 6 | Does Oracle publish a specific idle threshold for reclamation that can be quoted, or does the guide stay qualitative? | — |
