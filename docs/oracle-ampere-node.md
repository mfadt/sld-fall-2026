# Setting up a Free Oracle Cloud Node for arm64 Ampere

**Week 3 homework support · PSAM 5600 B, Fall 2026**

<!--
DRAFT — Phase 2 (capture) well advanced. Screenshots live in docs/images/ and are
tracked, one row per frame, in docs/shot-list.md.

Frames still to shoot are marked inline as:
  <!-- TODO-SCREENSHOT: images/chNN-slug.png — what the frame must show -- >
Every remaining one is a nice-to-have: each chapter's main path is illustrated end
to end, and nothing outstanding blocks publication.

ASK-OPERATOR[...] markers are facts to confirm before publishing. As of 2026-09-01
there were NONE LEFT — the block-storage ceiling and the idle-reclamation threshold
were the last two, and both are closed (see the shot list's ASK-OPERATOR table).
Re-introduce a marker rather than guessing if a new unknown appears.

ASK-OPERATOR[a1-allowance] — RE-OPENED 2026-09-02. Multiple reports (InfoQ, Linuxiac,
July–Aug 2026) say the Always Free A1 allowance was halved to 2 OCPU / 12 GB on
2026-06-15, with over-limit Always Free instances shut down from 2026-08-18. The console
on this tenancy still printed the 4 OCPU / 24 GB banner on 2026-09-02 (frame 35), so the
likeliest reading is that trial tenancies see the old figure for 30 days and the cut
lands at trial end. If true, chapter 3's arithmetic, "take the whole allowance", the
24 GB-is-Week-11 argument, and chapter 6 all need revision, and every student needs a
day-25 decision (see docs/self-hosted-ai-kit-plan-b.md §7 for how to settle it).
Do not publish chapter 3 as-is until this is closed.
-->

By the end of this guide you will "own" a real computer that lives in a data center,
runs Linux, costs nothing, and answers when you type its name. You will reach it from
your own laptop, from anywhere.

The idea is older than the cloud. Vannevar Bush imagined a desk that held every
document you might ever want; the 1960s answered with time-sharing — one expensive
computer, many people typing into it at once from terminals down the hall. "A computer
elsewhere that many people share" is the oldest idea in the lecture, and what you are
about to set up is the same idea with a newer bill: your terminal is your laptop, the
hallway is the internet, and the machine at the other end is yours to keep, if you manage it correctly.

---

## The whole guide on one screen

Seven things, in order. Each links to the chapter that walks you through it, and each
ends the way every step in this guide ends: with the thing you must be able to see
before you move on. Print this, or keep it in a second tab, and tick as you go. If you
stall, the chapter has the detail; if the chapter has the detail and you are still
stalled, open a **Help request** issue with the exact text on your screen.

- [ ] **Account.** Create the Oracle Cloud Free Tier account, choosing your home region on
  purpose, and save the sign-in details somewhere real.
  *Done when* you can sign out and sign back in to the console.
  → [Chapter 1](#chapter-1--create-the-oracle-account-start-this-today)
- [ ] **Your key.** Make an `ed25519` key pair on your laptop and know which file is the
  public one.
  *Done when* `cat ~/.ssh/id_ed25519.pub` prints one line starting `ssh-ed25519`.
  → [Chapter 2](#chapter-2--what-ssh-is-then-your-keys) ·
  [SSH keys and pairing](https://github.com/mfadt/sld-fall-2026/wiki/SSH-Keys-and-Pairing)
- [ ] **Instance.** Run the four-step wizard: Ampere `A1.Flex` shape at the full Always
  Free allowance, **Canonical Ubuntu 24.04**, a **new** virtual cloud network and a
  **new public subnet**, the boot volume grown, your public key pasted in.
  *Done when* the instance shows **RUNNING**.
  → [Chapter 3](#chapter-3--request-the-free-instance)
- [ ] **Address.** Create a reserved public IP and attach it, in that order, before you
  build anything.
  *Done when* the Instances list shows your reserved address, and you have written it
  down.
  → [Chapter 4](#chapter-4--give-it-an-address-that-never-changes)
- [ ] **First login.** `ssh ubuntu@<your-reserved-ip>`, answer `yes` to the fingerprint
  question, read the greeting.
  *Done when* your prompt reads `ubuntu@…:~$`.
  → [Chapter 5](#chapter-5--your-first-login-and-looking-around)
- [ ] **A name.** Add a `Host` block to `~/.ssh/config`.
  *Done when* `ssh mynode` lands on the node with no address typed.
  → [Chapter 6](#chapter-6--make-it-durable)
- [ ] **A habit.** Put a weekly "log in to my node" reminder in your calendar.
  *Done when* the reminder exists. Idle free machines get reclaimed.
  → [Step 6.3](#step-63--log-in-once-a-week-this-is-not-optional)

That is the Week 3 homework. Chapter 7 is what comes next: telling your AI what the
machine is and asking it for a toolchain.

---

## Table of contents

- [Chapter 0 — What you're getting, and the two rules](#chapter-0--what-youre-getting-and-the-two-rules)
- [Chapter 1 — Create the Oracle account (start this today)](#chapter-1--create-the-oracle-account-start-this-today)
- [Chapter 2 — What SSH is, then your keys](#chapter-2--what-ssh-is-then-your-keys)
- [Chapter 3 — Request the free instance](#chapter-3--request-the-free-instance)
- [Chapter 4 — Give it an address that never changes](#chapter-4--give-it-an-address-that-never-changes)
- [Chapter 5 — Your first login, and looking around](#chapter-5--your-first-login-and-looking-around)
- [Chapter 6 — Make it durable](#chapter-6--make-it-durable)
- [Chapter 7 — Now bring your AI](#chapter-7--now-bring-your-ai)

---

<a id="chapter-0--what-youre-getting-and-the-two-rules"></a>
## Chapter 0 — What you're getting, and the two rules

### What "Always Free" means

Oracle Cloud gives every account a set of resources that are free forever, not free for
a trial month. They call this tier **Always Free**. Part of that allowance is compute:
a certain amount of processor and memory you can run continuously without paying.

We are going to spend that whole allowance on **one machine**, because one real
computer is more useful to you than four toy ones, and because there is nothing to
manage but a single node.

### What "arm64 / Ampere" means, and why it matters to you

Processors come in families. The chip in your laptop is probably `x86_64` (Intel or
AMD) or Apple Silicon. The chip in a Raspberry Pi is **arm64** — also written
**aarch64**. It is the same architecture family used by nearly every small Linux device
in this course.

Oracle's free machines run on **Ampere** processors, which are arm64. That is the whole
reason we chose this provider:

> **Software you build on this node runs on your device, because they speak the same
> machine language.** Your node is a big, fast, always-on version of your small device.

You get to compile, test, and break things on a machine with real memory and real
speed, then move the result to a device that fits in your hand.

### The two rules

**Rule 1 — You do the typing that matters.**
Your AI assistant is welcome at every step of this guide. But *you* type your name,
your email, your password, your card details, and you click "I accept." Never paste a
password or a card number into a chat assistant, and never let an assistant fill those
fields for you. A good assistant will refuse anyway; that refusal is correct, not a
malfunction. Ask your assistant to *explain the screen* — you operate it.

**Rule 2 — No step ends in faith.**
Every step below finishes with a line that starts **"You know this worked when…"**. If
you cannot see that thing with your own eyes, the step is not done. Do not continue and
hope. This is the single most useful habit in this entire course: after every action,
check the result before you take the next action.

### What can actually cost money

Almost nothing here can charge you, but be honest about the exceptions. Read this once
and stop worrying:

| Thing | Why it could cost money |
|---|---|
| Upgrading your account to **Pay-As-You-Go** | This arms real billing. Your free resources stay free, but a mistake beyond them now has a price. **Ask your instructor before doing this.** |
| A **reserved IP address you keep but don't use** | An address that is not attached to a running machine can bill. Chapter 4 tells you when to release it. |
| Going beyond the free limits | Extra machines, extra storage, extra addresses. If you follow this guide and stop there, you stay inside the free allowance. |

You will not be charged for reading a screen or clicking around. Nothing in chapters
1–7 exceeds the free allowance.

### One more thing: this node comes back

In **Week 11** you will host your own AI model on this same machine — a model that runs
on your hardware, answers to nobody, and costs nothing to use. That is why chapter 3
insists you take the full allowance instead of a smaller machine. You are not building
a throwaway. Keep this node alive all semester.

<details>
<summary><strong>Already comfortable with Linux and cloud consoles?</strong> The 90-second version.</summary>

Sign up for Oracle Cloud Free Tier (home region is permanent — choose deliberately).
Generate `ed25519` keys locally *before* the instance wizard. Launch one
`VM.Standard.A1.Flex` at 4 OCPU / 24 GB on the **Canonical Ubuntu 24.04** image — the
architecture comes from the Ampere shape, not from an image row, and the tempting
`22.04 Minimal aarch64` row is a decoy — with the boot volume grown toward the free
block-storage allowance. The wizard is a four-step flow (Basic information → Security →
Networking → Storage), and its **Networking step has no usable default**: it opens on
*Select existing* VCN and subnet, which on a fresh tenancy means an empty, required
Subnet field. Choose **Create new virtual cloud network** and **Create new public
subnet**, and take the auto-filled names. Create a **Reserved Public
IP and attach it immediately** — do not plan to convert an ephemeral one later
(chapter 4 explains why). Then `ssh ubuntu@<ip>`, add a `Host` block to `~/.ssh/config`,
and read chapters 3 and 6 anyway for the capacity and idle-reclamation realities, which
are the two things that actually bite.
</details>

**With your AI assistant**

> I'm a design student setting up my first cloud computer. It's a free Oracle Cloud
> machine with an Ampere arm64 processor, running Ubuntu Linux. My own device for this
> course is a [Raspberry Pi 5 / other device]. In plain language, explain: what "arm64"
> means, why it matters that my cloud machine and my device use the same architecture,
> and what I will be able to do with the cloud machine that I can't easily do on the
> device. Keep it short and skip the jargon.

---

<a id="chapter-1--create-the-oracle-account-start-this-today"></a>
## Chapter 1 — Create the Oracle account (start this today)

**Do this step the day you read it, not the night before it's due.** Account
verification can take hours, and chapter 3 has a waiting problem of its own that is
completely normal and completely outside your control. The homework window is a week
wide for exactly this reason.

Signing up is a handful of screens, and none of them is difficult. Two of them ask you
for something **permanent**. Those two are marked below — read them slowly.

### Step 1.1 — Decide your home region *before* you sign up

During signup your account is assigned a **home region** — which physical part of the
world your account lives in.

> **Permanent thing #1. This choice cannot be undone.** It outlives every other decision
> in this guide.

Choose a region near where you are. Two reasons: your connection to the machine feels
faster, and the free Ampere machines are in genuinely short supply, so which region you
land in affects how quickly you can get one (chapter 3).

**You know this worked when…** you have decided on a region and written it down
somewhere before you touch the signup form. That's the whole step. It sounds trivial;
it is one of only two irreversible decisions in this chapter.

### Step 1.2 — Open the free tier page and start

In your browser, go to:

```
oracle.com/cloud/free
```

Click **Start for free**. (The button next to it, *Sign in to Oracle Cloud*, is for
people who already have an account — that will be you, tomorrow.)

![The Oracle Cloud Free Tier page, with the Start for free button under the heading and the three-step explanation of how the free tier works below it](images/ch01-free-tier-page.png)

**What "free" means here is two different things**, and the page explains both. You get
**US$300 in cloud credit to spend on anything for 30 days**, *and*, separately, you get
the **Always Free** services. Those are not the same offer. The credit is a trial; the
Always Free services simply continue.

> **Day 30 is a non-event.** When the trial credit expires, your Always Free node keeps
> running and your card is not charged. The page says it plainly: if you do nothing after
> 30 days, you keep the Always Free services. The only way to start paying is to choose
> to upgrade to Pay As You Go — which is the "ask your instructor first" move from
> chapter 0, not something that happens to you.

**You know this worked when…** you are on Oracle's signup site, looking at a form headed
**Account Information** — not on the marketing page any more.

### Step 1.3 — Account information, and verify your email

This is a **Rule 1** screen. You type: billing country, first name, last name, email.

Use a **personal email you will still have after this course ends**. This account is
yours, not the school's, and your node outlives the semester.

Then tick the **I am human** box yourself — with your own hands, never an assistant —
and click **Verify my email**.

![The Account Information form: billing country, first and last name, email, the I am human check, and the Verify my email button, with the eligibility notice in the left sidebar](images/ch01-signup-form.png)

Read the green panel on the left while you're here. Oracle allows **one free account per
person**, and says that creating or attempting to create multiple free accounts is
prohibited, and that your contact information must be accurate and truthful.

> Sign up **once**, as yourself, with real information. If something goes wrong, fix
> *that* account — do not open a second one. A second account is how students lose the
> first one.

**You know this worked when…** Oracle sends a verification email, and clicking the link
in it brings you back to the signup with the next section open.

### Step 1.4 — Password, customer type, and the name you can never change

Three things on this screen.

**1. Your password.** The rules are printed right there: at least 8 characters, with a
lowercase letter, an uppercase letter, a number, and a special character; no longer than
40; and it may not contain your own name or email address. Green ticks appear as you
satisfy each rule. Save it into a password manager *as you type it*, not afterwards.

**2. Customer type.** Choose **Individual**. Corporate is for companies with a billing
department.

**3. Cloud Account / Tenancy Name.** Slow down here.

> **Permanent thing #2.** Your tenancy name **cannot be changed later**, and it becomes
> part of the web address you sign in at — Oracle's own note on this screen warns you to
> avoid personal or confidential information for exactly that reason.
>
> Pick something neutral and memorable that you would not mind a stranger seeing: not
> your full name, not your student ID, not anything private. You will type this at every
> login for the rest of the semester.

![The account details screen: password rules with green ticks, Passwords Matched, the Corporate/Individual customer type choice, and the Cloud Account/Tenancy Name field with Oracle's warning that it cannot be changed later and appears in the login URL](images/ch01-account-details.png)

**You know this worked when…** every password rule shows a green tick, the screen says
your passwords matched, **Individual** is selected, and the tenancy name field holds
something you are happy to see in a web address forever.

### Step 1.5 — Address, phone, and a last look at your home region

Fill in your address and a working phone number. Oracle says it may need to actually
call you about the account, so give a real number — not a text-only one.

Now look at the **summary panel on the left**. It lists your billing country, your
username, your tenancy name, and your **Home Region**. That is step 1.1 becoming real.

![The Address Information step, with the left sidebar summary showing billing country, username, tenancy name, and Home Region](images/ch01-address-region.png)

> **Check the home region now**, before you continue. It is permanent. If it is not the
> region you chose in step 1.1, stop and ask your instructor before going further — this
> is much easier to sort out before the account exists than after.

**You know this worked when…** the sidebar shows the home region you intended, and
continuing takes you to the section headed **Payment/Identity Verification — You will not
be charged**.

### Step 1.6 — Card verification (your hands, nobody else's)

Oracle asks for a credit or debit card. This is **identity verification, not payment**,
and the screen says so in its own heading.

You type the card number. Not your assistant. If any assistant asks you for it,
something is wrong — close that conversation.

Four things this screen tells you, and all four matter:

- **You will not be charged for using the free tier.** If you never upgrade, you keep
  the Always Free services.
- You may see a **small temporary charge**. That is a verification hold, removed
  automatically — Oracle says banks typically clear it within three to five days. It is
  not a purchase.
- **Virtual, prepaid, and single-use cards are not accepted.** This is the one that
  catches students out: the disposable card number your banking app generates will be
  refused here.
- A **debit card carrying a logo** (Visa, Mastercard, Discover, American Express) that
  does not require a PIN is accepted.

Below the card, tick the **Agreement** box and click **Start my free trial**. Reading and
accepting Oracle's terms is your decision, made with your own hands.

![The Payment/Identity Verification step stating you will not be charged, the notes about verification holds and unaccepted card types, a verified card row with a green check, and the Agreement checkbox above the Start my free trial button](images/ch01-card-verification.png)

**You know this worked when…** the page thanks you for verifying your details and shows
your card row with a green check beside it.

> **If your card is rejected:** first check it is not virtual, prepaid, or single-use —
> that is the most common cause by far. Otherwise try a different physical card if you
> have one. If you have none that works, talk to your instructor early in the week —
> there is a path, but it takes time.

### Step 1.7 — Wait while the account is built

![The provisioning screen reading "Please wait while we finish setting up your account…"](images/ch01-provisioning.png)

Oracle now builds your account. This usually takes minutes and occasionally longer.
Leave the tab open, but you do not have to watch it — Oracle emails you when the account
is ready.

**You know this worked when…** the account-ready email arrives from Oracle. That email is
the end of chapter 1, and the thing you were really waiting for.

### Step 1.8 — Sign in, and save your details somewhere real

Sign in for the first time. You will be signing in to this console for the rest of the
semester, so save three things now: your **username**, your **password** (in a password
manager, not a text file), and your **tenancy name** — the sign-in page asks for the
tenancy name and it is the one people forget.

What you land on is the console **Home** page. Three things on it are worth knowing
before you go any further.

![The Oracle Cloud console Home page after signing in: the amber Free Tier account banner across the top, the region name at the top right of the dark toolbar, and the Build panel on the right listing Create a VM instance under Compute](images/ch01-console-home.png)

**The amber banner at the top.** Every page of this console carries a **Free Tier
account** banner saying you are in a Free Trial and that when the trial is over your
account is limited to Always Free resources. **That is the good news written in a scary
color.** It is the day-30 story from step 1.2, exactly as you already read it: the trial
credit ends, the Always Free machine keeps running, nothing is charged. The banner never
goes away. Stop reading it as a warning.

**The region, top right.** Next to the search box, the dark bar names the region your
account lives in — the permanent choice from step 1.1, now printed on every page.

**The Build panel, right-hand side.** It lists things you can make. The first entry,
under **Compute**, is **Create a VM instance**. That link is the front door to chapter 3.
You do not need it yet.

**You know this worked when…** you sign out and sign back in successfully using only what
you saved, and land back on this Home page. Do this now, once. It takes a minute and
saves you an evening.

**With your AI assistant**

> I'm signing up for an Oracle Cloud Free Tier account. Explain the signup screens to
> me one at a time and tell me what each field is asking for — I'll do the typing.
> Don't ask me for my card number, my password, or any verification code; if I paste
> one by accident, tell me to remove it. Also explain what a "home region" and a
> "tenancy name" are, and why Oracle says both of those choices are permanent.

<details>
<summary>If signup fails or stalls</summary>

Paste the problem to your assistant in this shape — verbatim text beats a description
every single time:

> Here is the exact error text: `<paste the whole message, including any code>`.
> Here is what I was doing: `<one sentence>`. I'm signing up for an Oracle Cloud free
> tier account. What does this mean and what should I try next?

If the account is stuck on the "please wait" screen for more than a few hours, that is
Oracle's side, not yours. Wait, then contact Oracle support from the signup emails. Do
not open a second account to get around it — that risks both. Tell your instructor
you're blocked; don't sit on it silently for a week.
</details>

---

<a id="chapter-2--what-ssh-is-then-your-keys"></a>
## Chapter 2 — What SSH is, then your keys

Do this chapter **before** you create your machine. The machine-creation screen will
ask you for something you make here, and generating it mid-wizard, in a hurry, is how
people lose it.

### What SSH actually is

You have a keyboard and a screen. The computer is somewhere else.

**SSH** ("Secure Shell") is the arrangement that connects the two: you type on your
laptop, the letters travel encrypted across the internet, and they arrive at a program
on the far computer that reads them as commands. What that far computer prints comes
back to your screen. That's it. There is no video, no desktop, no mouse — just text
going out and text coming back.

The window where this happens is called a **terminal**. On macOS it is the app called
**Terminal**. On Windows it is **PowerShell** or **Windows Terminal**. Both operating
systems already include SSH; you do not install anything.

### What a key pair is

The far computer has to know it's you, and passwords typed across the internet are a
poor way to prove that. So instead you make a **key pair**: two matching files.

- The **private key** stays on your laptop, forever. It is you. Never send it, never
  paste it, never upload it, never show it in a screenshot. If someone gets it they are
  you.
- The **public key** is the half you hand out. You paste it into the cloud console when
  you make your machine. Anyone may see it; it is useless without its partner.

The far computer keeps a copy of the public half. When you connect, the two halves
check each other, and you're in — no password typed, nothing to steal in transit.

> A useful mental picture: the public key is a padlock you hand out freely, and the
> private key is the only key that opens it. Handing out padlocks is safe. Handing out
> the key is not.

### Step 2.1 — Open a terminal

**macOS:** press `Cmd` + `Space`, type `Terminal`, press Return.
**Windows:** press the Start key, type `PowerShell`, press Return.

**You know this worked when…** a window opens showing a line of text ending in a
blinking cursor, waiting for you to type. That line is called a **prompt**. It is
waiting for a command; it will wait forever, patiently.

### Step 2.2 — Make your key pair

Type this exactly, then press Return:

```bash
ssh-keygen -t ed25519
```

It will ask where to save the key — **press Return** to accept the default. It will
then ask for a passphrase.

- A **passphrase** is an extra lock on the private key file itself. If you set one, you
  type it when you use the key. It is more secure and slightly more work. On macOS your
  keychain can remember it for you.
- Pressing Return twice means no passphrase. Acceptable for this course on a laptop
  only you use.

Either choice is fine. Pick one and move on.

![macOS Terminal running ssh-keygen -t ed25519: the file-location and passphrase prompts, the confirmation that the identification and public key were saved, and the fingerprint and randomart block — with the fingerprint string, the randomart square, and the username inside each key path solid-blocked](images/ch02-keygen-macos.png)

**You know this worked when…** the terminal prints a block of text mentioning a
**fingerprint** and draws a small square picture made of characters (it is called
"randomart", it is harmless, and yes, it is strange). That block means two files now
exist.

### Step 2.3 — Find the public half and read it

The two files live in a hidden folder called `.ssh` inside your home folder. The public
one ends in `.pub`. That suffix is the entire difference and it matters enormously.

- `id_ed25519` — **private.** Never leaves your laptop.
- `id_ed25519.pub` — **public.** This is the one you copy.

Print the public one:

```bash
cat ~/.ssh/id_ed25519.pub
```

![Terminal output of cat ~/.ssh/id_ed25519.pub: a single line beginning with a legible ssh-ed25519 prefix, with the key body and the trailing user@host comment solid-blocked](images/ch02-public-key.png)

**You know this worked when…** you see a single long line that begins with
`ssh-ed25519` and ends with something like your username and computer name. One line.
If what printed does **not** start with `ssh-ed25519`, you printed the wrong file —
check that you typed `.pub` at the end.

### Step 2.4 — Get that line onto your clipboard

Select the whole line with the mouse and copy it, or use the shortcut:

**macOS:**
```bash
pbcopy < ~/.ssh/id_ed25519.pub
```

**Windows (PowerShell):**
```bash
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub | Set-Clipboard
```

**You know this worked when…** you can paste it into an empty text editor and see the
same single line starting with `ssh-ed25519`. Leave it on the clipboard; chapter 3
wants it. If you lose it, just run the copy command again — nothing is consumed.

<details>
<summary><strong>Expert shortcut</strong> — you already have keys</summary>

An existing `ed25519` key is fine; reuse it. If all you have is RSA, generate an
`ed25519` anyway and use `-f ~/.ssh/id_ed25519_oracle` to keep it separate, then point
at it with `IdentityFile` in the `Host` block from chapter 6. A per-service key means
one revocation never cascades. Note that OCI's instance wizard takes the public key by
paste or file upload at creation time — there is no `ssh-copy-id` moment here, because
the key is baked into the image's `~ubuntu/.ssh/authorized_keys` at first boot.
</details>

**With your AI assistant**

> I'm on [Windows 11 / macOS]. Walk me through generating an ed25519 SSH key pair in my
> terminal, one command at a time, and after each one tell me how to check it worked.
> Then show me exactly which file is the public key and which is the private key, and
> explain why I must never share the private one. Don't ask me to paste either file to
> you.

---

<a id="chapter-3--request-the-free-instance"></a>
## Chapter 3 — Request the free instance

An **instance** is one virtual computer. This is the chapter where you get yours.

### The spec you are asking for, and why

| Setting | Value |
|---|---|
| Shape | `VM.Standard.A1.Flex` (the Ampere arm64 shape) |
| Processors | **4 OCPU** |
| Memory | **24 GB** |
| Image (operating system) | **Canonical Ubuntu 24.04** |
| Boot volume | grown well beyond the default — around **145 GB** |
| Networking | a **new** virtual cloud network and a **new public subnet** — the wizard builds both for you, but only after you ask it to (step 3.6) |

Four things to understand before you click:

**Take the whole allowance.** 4 OCPU and 24 GB is the entire Always Free compute
allowance, spent on one machine. You could split it into four small machines instead.
Don't. One machine is one thing to remember, one address, one login.

This is not a guess about what "the whole allowance" means — the console states it. On
the **Instances** list page, Oracle prints a banner reading:

> Each tenancy gets the first 3,000 OCPU hours and 18,000 GB hours per month for free to
> create Ampere A1 Compute instances using the VM.Standard.A1.Flex shape (equivalent to
> 4 OCPUs and 24 GB of memory). Each tenancy also gets two VM.Standard.E2.1.Micro
> instances for free.

Do the arithmetic, because it is the whole argument in one line. A month is about 730
hours. **3,000 OCPU-hours ÷ 4 OCPUs ≈ 750 hours** — just over a full month. The free
allowance is not "some processor time you should ration." **It is sized to run exactly
one 4-OCPU machine, continuously, all month, forever.** Oracle even does the conversion
for you in that same sentence: the allowance *is* 4 OCPUs and 24 GB.

So a smaller machine does not save you anything. There is no credit for restraint, and
nothing to spend the remainder on. Ask for the whole thing.

**24 GB is not extravagance — it's Week 11.** In Week 11 you will run your own AI model
on this node. A model that gives useful answers needs room to think. A 1 GB machine
cannot host one; this machine can. If you take a smaller shape now to save trouble, you
will rebuild it later. Take the full allowance today.

**Choose Ubuntu, not Oracle Linux.** The wizard starts you on Oracle's own Linux, and it
works, but your login name there is `opc` and roughly every tutorial and every AI answer
on the internet assumes Ubuntu and the login name `ubuntu`. Choosing Ubuntu means the
help you find matches the machine you have. That is worth more than any technical
difference at this stage.

**The architecture comes from the shape, not the image.** You will not see "arm64" or
"aarch64" printed beside the Ubuntu version you choose. Your machine is arm64 because you
pick the **Ampere** shape in step 3.4. There is a trap hiding in this — step 3.3 spells
it out, so read that step before you click anything on the image screen.

> A machine this size is not a demo. On this exact specification, a full compiler
> toolchain builds itself from source overnight, unattended. It is a real computer.

### How this wizard works

Creating an instance is not one long page. It is a **four-step flow**, and the steps are
numbered on screen:

**1 Basic information → 2 Security → 3 Networking → 4 Storage**

After the fourth step comes a **Review** pane that shows every choice on one page, and
**that** is where the **Create** button lives.

At the bottom of every step there is a progress bar reading **Tasks Completed 0 of 4**
(then 1 of 4, and so on), with **Cancel**, **View estimated cost**, **Previous** and
**Next** beside it. **Nothing is created until you press Create on the Review pane.**
Until then you can press **Previous** as often as you like, change your mind, and nothing
has happened. Knowing that makes the whole wizard much less frightening.

Steps 3 and 4 are marked **Required**, which is the console telling you it will not let
you finish until you have visited them.

### Step 3.1 — Open the wizard

From the console **Home** page, look at the **Build** panel on the right. Under
**Compute**, click **Create a VM instance**.

<details>
<summary>Another way in, if the Home page looks different</summary>

Open the **menu** (the three stacked lines at the top left of the console), then choose
**Compute**, then **Instances**, and start creating an instance from there. Both routes
land on the same wizard.
</details>

**You know this worked when…** you are on a page headed **Create compute instance**, the
first section reads **1 Basic information**, and the bar at the bottom says **Tasks
Completed 0 of 4**.

### Step 3.2 — Step 1 of 4: Basic information

![Step 1 of the Create compute instance wizard: the Name and compartment fields, the Placement section with its Ampere A1 warning and three availability-domain cards, the Image and shape section showing Oracle Linux 9 as the default image, and the Tasks Completed 0 of 4 bar at the bottom](images/ch03-create-wizard-top.png)

**Name.** The console has already filled this in with a date stamp, something like
`instance-20260901-2104`. Replace it with something you'll recognize — `sldllm-node` is
fine. The name is for you; it is not the address, and nothing depends on it.

**Create in compartment.** Leave this alone. A compartment is a folder for resources;
your account already has one and it is already selected.

**Placement.** Below that sits a row of **availability domain** cards — **AD 1**, **AD 2**,
**AD 3**. An availability domain is a separate chunk of the data center. One is selected
for you.

Read the amber **Warning** box just above those cards. It says, in Oracle's own words,
that you can create Ampere A1 instances in **any** availability domain. That single
sentence is worth remembering: whichever card is highlighted, it is not the wrong one.
(Come back to this when you read the out-of-capacity box in step 3.8.)

Leave **Advanced options** closed. You do not need anything in there.

**You know this worked when…** the Name field holds your name for the machine and exactly
one availability-domain card is highlighted.

### Step 3.3 — Still step 1: change the image to Ubuntu

Scroll down to **Image and shape**. The **image** is the operating system; the **shape**
is the hardware. They are two separate choices on the same step, and you are changing
both.

The image the wizard starts with is **Oracle Linux 9**. Change it: click **Change image**.

A panel called **Select an image** opens with a grid of operating-system tiles — Oracle
Linux, **Ubuntu**, Red Hat, CentOS, Windows and others. Click the **Ubuntu** tile
(published by Canonical). A list of Ubuntu images appears underneath.

Click the row named exactly:

```
Canonical Ubuntu 24.04
```

Then click **Select image**.

![The Select an image panel: the operating-system tiles with Ubuntu selected, and the image list below it showing several Canonical Ubuntu rows including 22.04 Minimal aarch64, with Canonical Ubuntu 24.04 selected](images/ch03-image-ubuntu.png)

> **The trap, and it catches good students.** One of the other rows in that list is called
> **Canonical Ubuntu 22.04 Minimal aarch64**. It is the only row with `aarch64` in its
> name, and you have just spent two chapters learning that `aarch64` is the thing you
> want — so it looks like the right answer. **It is not.** It is an older Ubuntu, and
> "Minimal" means pieces you will want have been left out. Your machine becomes arm64 in
> step 3.4, when you choose the Ampere shape, not here. Take the plain
> **Canonical Ubuntu 24.04** row and ignore the word `aarch64` entirely on this screen.

**You know this worked when…** the Image section reads **Canonical Ubuntu 24.04** where it
used to say Oracle Linux 9.

### Step 3.4 — Still step 1: change the shape to Ampere

Just below the image, find **Change shape**.

A panel called **Browse all shapes** opens.

1. Leave the machine type on **Virtual machine** (not Bare metal machine).
2. Under **Shape series**, click the **Ampere** tile — the one described as an Arm-based
   processor. This is the choice that makes your machine arm64.
3. In the list underneath, select **VM.Standard.A1.Flex**. It carries a badge reading
   **Always Free-eligible** — that badge is your receipt that this costs nothing.
4. The row expands into two boxes: **Number of OCPUs** and **Amount of memory (GB)**. Set
   them to **4** and **24**. They may already read 4 and 24; if so, leave them.
5. Click **Select shape**.

![The Browse all shapes panel: the Ampere shape series selected, VM.Standard.A1.Flex with its Always Free-eligible badge, the OCPU and memory columns reading 4 (80 max) and 24 (512 max), and the expanded Number of OCPUs and Amount of memory fields set to 4 and 24](images/ch03-shape-a1flex.png)

The panel also tells you what you are getting: a **3.0 GHz Ampere Altra** processor. The
numbers in the OCPU and memory columns are written like `4 (80 max)` and `24 (512 max)` —
the first number is what you are taking, the number in brackets is the largest the shape
can ever be. You are not being limited to a scrap; 4 and 24 is simply the whole free
allowance.

**You know this worked when…** the Shape section reads **VM.Standard.A1.Flex** with 4
OCPUs and 24 GB of memory, and the Image section still reads **Canonical Ubuntu 24.04**.
Read both back to yourself. Then click **Next**.

### Step 3.5 — Step 2 of 4: Security (read it, change nothing)

This step is about firmware protections, and **its defaults are already what you want**.
**Shielded instance** is switched on; leave it on.

You will also see an amber warning saying the current instance settings prevent you from
enabling **confidential computing**. That is normal and it is not about you: the step
explains at the top that you can have shielded instances *or* confidential computing, not
both, and you have the first one. Nothing is broken and nothing needs fixing.

![Step 2 of the wizard, Security: the Shielded instance toggle switched on, the Secure Boot, Measured Boot and Trusted Platform Module toggles beneath it, and the amber notice saying the current instance settings prevent enabling confidential computing](images/ch03-security-defaults.png)

**You know this worked when…** the **Shielded instance** toggle is on, you have changed
nothing, and the bottom bar reads **Tasks Completed 1 of 4**. Click **Next**.

### Step 3.6 — Step 3 of 4: Networking (the step that strands people)

This is the step to slow down on. Every other step in this wizard has a sensible default.
**This one does not**, and its default leads to a dead end that looks like your mistake.

Here is the dead end, so you recognize it instantly:

![Step 3 of the wizard, Networking, in its default state: Primary network set to Select existing virtual cloud network with an empty, grayed-out virtual cloud network dropdown, and Subnet set to Select existing subnet with an empty Subnet dropdown marked Required](images/ch03-networking-stuck.png)

The wizard arrives with **Select existing virtual cloud network** and **Select existing
subnet** already chosen. That is asking you to pick a network you already have — and on a
brand-new account you have none. So the dropdowns are empty, the **Subnet** field says
**Required** underneath it, and there is nothing on Earth you can choose to fill it. You
cannot go forward and nothing tells you why.

**You have not done anything wrong. You just have to ask for a network to be made.** Two
radio buttons, and this step becomes easy:

1. Under **Primary network**, click **Create new virtual cloud network**.
2. Under **Subnet**, click **Create new public subnet**.

The moment you do, the wizard fills the blanks in for you:

![Step 3 of the wizard, Networking, after choosing both create-new options: New virtual cloud network name and New subnet name auto-filled with date-stamped names, a CIDR block of 10.0.0.0/24, and a warning that more options are available on the console's Networking pages](images/ch03-networking-resolved.png)

- **New virtual cloud network name** — auto-filled, in the form `vcn-20260901-2115`. That
  is just today's date and the time. **Keep it.** It is a name, not a setting, and you
  will rarely type it again.
- **New subnet name** — auto-filled the same way, `subnet-20260901-2115`. Keep that too.
- **CIDR block** — filled in as `10.0.0.0/24`. That is the range of private addresses
  inside your own network. Leave it exactly as it is.

**Leave the VNIC name box empty.** A **VNIC** is a virtual network card — the part of the
machine that holds addresses. Your instance gets one whether or not you name it.

A **Warning** box may appear telling you that more networking options exist on the
console's own Networking pages. That is information, not an error, and you can ignore it.
Building the network by hand first is the classic way beginners end up with a machine they
cannot reach — let the wizard do it.

#### Then keep scrolling. This step is long.

**Public IPv4 address assignment.** Further down the same step, find this section and
make sure your instance **will** be given a public IPv4 address. Without one it has no
address on the internet and you cannot reach it from your laptop.

> Watch this one. While you were stuck on the empty-subnet dead end, the console may have
> shown a note reading *"You must select a public subnet to assign a public IPv4
> address"* — and the setting can stay switched off afterwards even though you have now
> made a public subnet. Check it with your own eyes rather than assuming. If it did get
> left off, step 3.8 tells you what to do, and the answer is not "start again."

**Add SSH keys.** Keep going down — **the SSH key panel is at the bottom of this same
step**, below the address settings and the step's own Advanced options. This is the moment
chapter 2 was for. The panel offers four choices:

- **Upload public key file (.pub)** — the one to use. Click the drop area and choose your
  `id_ed25519.pub` file.
- **Paste public key** — just as good. Paste the single line beginning `ssh-ed25519` that
  you put on your clipboard in step 2.4. Use this one if the file picker fights you.
- **Generate a key pair for me** — no. You already made a key. Taking this option hands
  you a *second* key to keep track of, and losing track of keys is how people lose
  machines.
- **No SSH keys** — never. This is a locked door with no key, and you cannot add one
  later from your laptop.

> **If the file picker can't see your `.ssh` folder:** it is hidden on purpose, because
> its name starts with a dot. In the picker, press **Ctrl + H** on Linux or
> **Cmd + Shift + .** on macOS to show hidden files. (On Windows the folder is not hidden
> — look in `C:\Users\<you>\.ssh`.) If it still won't cooperate, use **Paste public
> key** instead; the result is identical.

![The Add SSH keys panel: the four options — generate a pair, upload a .pub file, paste a public key, or no SSH keys — with upload chosen and an uploaded file listed underneath](images/ch03-ssh-keys.png)

Your public key is a small file — under a hundred bytes. If what you uploaded is far
bigger, you grabbed the wrong file.

If you upload or paste the **private** key by mistake, stop. Delete both key files,
generate a new pair, and use the new one. A private key that has been handed to anything
is no longer private.

**You know this worked when…** four things are true on this one step: both **Create new**
options are selected; a virtual cloud network name and a subnet name are filled in for
you; the CIDR block reads `10.0.0.0/24`; and the **Add SSH keys** panel lists your
uploaded file or shows a pasted key beginning `ssh-ed25519`. If it refused your paste, you
almost certainly copied a line break into the middle of it — copy the file again and paste
it as one unbroken line. Then click **Next**.

<details>
<summary><strong>Later:</strong> opening another port (for a web page or a device sending data)</summary>

Your machine starts with only SSH (port 22) reachable from outside. When your project
needs more — a web interface you open in a browser, or your Pi posting sensor readings
to the node — you have to open that door.

> **There are two doors, not one.** Oracle has a firewall out at the network, and this
> Ubuntu image has a *second* firewall running inside the machine itself. Open only one
> and nothing happens: your page just never loads, with no error to read. This is the
> most predictable "but I did everything right" in the whole guide, and now you know
> why.
>
> You do not have to take this from us. Oracle prints it on the page you are about to
> visit, in one line under the heading: *"Instance traffic is controlled by firewall
> rules on each Instance in addition to this Security List."* **"In addition to"** is the
> whole lesson.

**Door 1 — the network, in the console.**

Getting to this page is a walk. From the **menu** (three stacked lines, top left):
**Networking → Virtual cloud networks →** your VCN (the `vcn-`-and-a-date one the wizard
made) **→** its **default security list → Security rules** tab.

What you land on is worth reading before you change anything, because it explains
something you already experienced:

![The Default Security List page, Security rules tab: an Ingress Rules table with three default rules — TCP from 0.0.0.0/0 to destination port 22 described as SSH Remote Login Protocol, and two ICMP rules — above them the Add Ingress Rules button](images/ch03-security-list-rules.png)

Three rules are already there, and the first one is the reason chapter 5 worked at all:
**source `0.0.0.0/0`, protocol TCP, destination port `22`**, described as *SSH Remote
Login Protocol*. Source `0.0.0.0/0` means "from anywhere on the internet." Nobody set
that up — the wizard's default network came with SSH already open, which is why you
logged in without ever touching a firewall. (The other two rules are ICMP, the protocol
behind `ping` and some necessary network plumbing. Leave them alone.)

Now add yours. Click **Add Ingress Rules**.

![The Add Ingress Rules form, empty: a Stateless toggle switched off, Source Type set to CIDR, an empty Source CIDR field marked Required, IP Protocol set to TCP, empty Source Port Range and Destination Port Range fields, a Description field, and the Another Ingress Rule and Add Ingress Rules buttons](images/ch03-security-list-ingress.png)

The form starts out almost right. Only two fields need you:

- **Stateless** — leave it **off**. Off means the firewall remembers the conversation and
  lets the replies back out on its own, which is what you want. On means you would have
  to write a second rule going the other way.
- **Source Type** — leave on **CIDR**.
- **Source CIDR** — the one required field, and it starts empty. Type `0.0.0.0/0` for
  "reachable from anywhere," which is what you need if you want to open the page on your
  phone or show it in class. If you only ever want to reach it from one place, put that
  place's address here instead — narrower is safer.
- **IP Protocol** — already **TCP**. Correct for a web page or an API.
- **Source Port Range** — leave it empty. That means "any", and it refers to the port on
  *your laptop's* end, which you neither know nor care about.
- **Destination Port Range** — **your port**. This is the one people get backwards: the
  destination is the port on the *node*, the one your service is listening on.
- **Description** — optional, and worth thirty seconds. Write what it is for. In eight
  weeks, `sensor API for final project` will be the difference between confidently
  deleting a rule and leaving a door open because you can't remember.

Then click **Add Ingress Rules** at the bottom.

> The form in the frame above is deliberately blank and was never submitted — it is there
> so you recognize the screen, not so you copy values off it. Fill in your own **Source
> CIDR** and **Destination Port Range**, and submit yours.

*You know this worked when…* you are back on the **Ingress Rules** table and there are
now **four** rows instead of three, with your port number in the **Destination Port
Range** column.

**Door 2 — the machine, over SSH.** The image arrives with firewall rules already
loaded: it accepts SSH on port 22, replies to pings, keeps conversations you started —
and refuses everything else. Your port is in "everything else". So log into the node and
add your port ahead of that refusal.

**Look before you leap.** The firewall is an ordered list, and you are about to insert
into it by number — so first ask what the list currently looks like:

```bash
sudo iptables -L INPUT -n --line-numbers
```

That prints the rules with a number beside each one. On a fresh node there are **five**,
and the shape of them is the whole story: rules 1–4 accept things (replies to
conversations you started, some network plumbing, and `tcp dpt:22`, which is your SSH),
and then **rule 5 is `REJECT`** — the catch-all that turns away everything the first four
didn't allow.

**Find the number of your `REJECT` line. That is the number you insert at.** Here it is
5; on your node it should be too, but read it rather than trusting us. Inserting *at* 5
pushes REJECT down to 6 and slots your rule in just above it.

```bash
sudo iptables -I INPUT 5 -p tcp --dport <port> -j ACCEPT
```

Replace `<port>` with your number, no angle brackets — the worked example below uses
**8080**, a common choice for a web app. The `5` is a position, not a setting: order is
everything in a firewall, and **a rule placed after the refusal never gets read**.

**This command prints nothing at all.** That is not a failure and not a hang — on this
family of tools, silence means it worked. Which is exactly why you list the rules again
rather than assuming:

```bash
sudo iptables -L INPUT -n --line-numbers
```

![A terminal on the node: listing the INPUT chain with line numbers shows five rules ending in REJECT at position 5; the insert command for port 8080 at position 5 prints no output; listing again shows six rules, with the new ACCEPT for tcp dpt:8080 at position 5 and REJECT pushed down to position 6](images/ch03-iptables-open-port.png)

Read the before and after against each other. The list grew from five rules to six, your
`ACCEPT … tcp dpt:8080` is sitting at position **5**, and `REJECT` — which was 5 — has
been pushed down to **6**. Your rule is above the refusal. That is the entire job.

> **The habit here is worth more than the command:** list, change, list again. It works
> for anything ordered and invisible, and it is how you catch a change that silently
> landed in the wrong place — which, with a firewall, is indistinguishable from not
> landing at all until something mysteriously refuses to connect.

*You know this worked when…* the rule is listed above the refusal rule, and — the real
test — **the port answers from your laptop**. In a browser, visit
`http://<your-reserved-ip>:<port>`, or from your laptop's terminal run
`curl http://<your-reserved-ip>:<port>`. Something must be listening on the node
for this to answer; if nothing is running there yet, start your web service first.
**Both doors must be open before this works.** If it still doesn't answer, the usual
cause is that you opened one door and not the other.

**One catch:** this second rule is forgotten when the machine reboots. Making it stick
is a small extra step, and the AI prompt below asks for it.

Open one port, for one purpose, and close it when the project moves on. Every open port
is a door.

**With your AI assistant**

> On my Ubuntu 24.04 arm64 cloud node I added this firewall rule:
> `sudo iptables -I INPUT 5 -p tcp --dport <port> -j ACCEPT`. Explain in beginner
> language what that command did and why the position number matters. Then show me how
> to make the rule survive a reboot using `netfilter-persistent`, one command at a time,
> with a way to check it worked after each one — including how to confirm it really
> survived by rebooting.
</details>

### Step 3.7 — Step 4 of 4: Storage — grow the boot volume

The **boot volume** is your machine's disk — the one the operating system lives on.

The console tells you the default straight away: **46.6 GB**. That is enough to boot and
not much else. To ask for more, switch on **Specify a custom boot volume size and
performance setting**, then set **Boot volume size (GB)** to **145**.

Leave **Boot volume performance (VPU)** at **10**, which the panel calls **Balanced**.
Leave in-transit encryption on. Ignore **Block volumes** below — you are not adding a
second disk.

![The wizard's step 4 Storage: the custom boot volume toggle switched on, Boot volume size set to 145 GB, performance VPU 10 with its Balanced rating, and the Tasks Completed 3 of 4 bar](images/ch03-boot-volume.png)

The space costs nothing and it is another Week 11 decision: model files are large, and so
are the toolchains you will build. Filling a disk later is tedious to fix; asking for the
space now is one number in one field.

#### Where 145 comes from, and the ceiling you are working under

The wizard never tells you how much disk you are allowed, which makes "145" look like a
number we invented. It isn't. Oracle's free-tier page lists the storage allowance, and
the **Block Volume Storage** card is the one that governs your disk:

![The Services available on Oracle Cloud Free Tier page filtered to Storage, showing the Always Free cards including Block Volume Storage with an allowance of up to 2 block volumes, 200 GB total, plus 5 volume backups](images/ch03-free-tier-storage.png)

> **Always Free — Up to 2 block volumes, 200 GB total. Plus 5 volume backups.**

Two limits, and **both** of them apply to you:

- **200 GB in total.** Your boot volume counts toward this. At **145 GB** you have taken
  most of it and left yourself about 55 GB of headroom — room to add a second disk later,
  or to grow, without hitting the wall.
- **At most 2 block volumes.** This is the limit people don't see coming, and it is
  another reason **one generous machine beats several small ones**. Every instance needs
  a boot volume, so two volumes means *at most two machines*, ever — before you have
  added a single extra disk to either of them. Four small nodes were never actually
  available to you.

You could ask for the full 200 GB here. We suggest 145 because it leaves you a second
volume's worth of room for a decision you haven't made yet, and because you can grow a
boot volume later but cannot shrink one.

**You know this worked when…** the boot volume size field reads **145** instead of 46.6,
and the bar at the bottom says **Tasks Completed 3 of 4**. Click **Next**.

### Step 3.8 — Review, then create

The last pane is **Review**. It lists back every choice you made, each section with an
**Edit** button beside it, and the bar reads **Tasks Completed 4 of 4**.

**Read it. This is the last cheap moment.** Check four lines in particular:

| Section | It should say |
|---|---|
| Image → Operating system | **Canonical Ubuntu 24.04** |
| Shape → Shape | **VM.Standard.A1.Flex** |
| Shape → Shape build | Virtual machine, **4 core OCPU, 24 GB memory** |
| Placement → Availability domain | one of AD-1, AD-2, AD-3 — any of them is fine |

![The wizard's Review pane listing Basic information, Placement, Image, Shape and Management, with Canonical Ubuntu 24.04 and VM.Standard.A1.Flex at 4 core OCPU and 24 GB, the Tasks Completed 4 of 4 bar, and the Create button](images/ch03-review.png)

If any line is wrong, click the **Edit** button on that section, fix it, and come back.
Nothing has been built yet.

> **If the review says `Public IPv4 address: No`** — this happens, and it happened on the
> run these screenshots came from. The detour through the empty-subnet dead end leaves the
> address assignment switched off, and the review pane is where you find out.
>
> **Do not cancel and do not start again.** You have two good options. Either press
> **Edit** on the networking section, switch the public address on, and come back — or
> simply carry on and press **Create**. Chapter 4 is about giving this machine a permanent
> address of its own, and attaching one to a running instance is exactly the repair for
> this. A machine with no public address is not a broken machine; it is a machine that
> hasn't been given its address yet.

Then press **Create**. (Ignore **Save as stack** — that is for people automating this,
and you are doing it once.)

**You know this worked when…** the review page's four lines above match what you asked
for, and pressing **Create** takes you to a page for your new instance.

<details>
<summary><strong>"Out of capacity" — read this, it is normal</strong></summary>

You will very likely see an error saying there is no capacity for the shape you asked
for. **This is expected.** Free Ampere machines are in constant demand and the supply
moves hour to hour. It is not your account, your card, or a mistake you made.

<!-- TODO-SCREENSHOT: images/ch03-out-of-capacity.png — the capacity error as the console presents it, so students recognize it instantly; tenancy/compartment identifiers blurred -->

What actually works, in order:

1. **Retry, and retry at odd hours.** This is the one that gets students their machine.
   Early morning and late night in your region are genuinely better. Retrying is free and
   costs you nothing but a click.
2. **Don't burn your week hopping availability domains.** Step 3.2's warning said it: you
   can create Ampere A1 instances in *any* availability domain, so the card you picked is
   not what's blocking you. Trying another one is a reasonable thing to do once — it is
   not a fix, and *when* you retry matters far more than *where*.
3. **Take a smaller machine to get a foothold.** 2 OCPU / 12 GB often succeeds when
   4 / 24 doesn't. You can change the shape's size later, once you're in. A running
   small machine beats a perfect machine you don't have.
4. **Ask your instructor before considering Pay-As-You-Go.** Upgrading the account
   gets you capacity priority and keeps free resources free — but it arms real billing
   on mistakes. **Do not do this on your own.** Ask first, in class or by issue.

This is exactly why the homework window is a week wide. Request the instance the day
you read this. Retrying for three days is a normal experience; discovering the problem
the night before it's due is not.

Paste-the-error pattern, for your assistant:

> Here is the exact error text: `<paste>`. Here is what I was doing: I tried to create
> a VM.Standard.A1.Flex instance with 4 OCPUs and 24 GB in my Oracle Cloud free tier
> account. What does this mean and what are my options?
</details>

### Step 3.9 — Watch it being built

You land on your instance's own page. Beside its name is a **status badge**, and it says
**Provisioning** in amber. Oracle is building the machine — **typically in under a
minute**; the build these screenshots came from took 35 seconds.

The honest progress meter is the **Work requests** tab on that page. It lists one
operation, **Create instance**, with a state and a percentage that climbs. Watch it go
from **In progress** to **Succeeded**.

![The instance page during provisioning: the amber Provisioning badge beside the instance name, and the Work requests tab showing the Create instance operation In progress at 15 percent](images/ch03-provisioning-work-request.png)

Wait. Reload if you like. The badge turns green.

![The same instance page once building has finished: a green Running badge beside the instance name, and the Create instance work request showing Succeeded at 100 percent](images/ch03-instance-running.png)

**You know this worked when…** the badge beside your instance's name reads **Running** in
green, and the **Work requests** tab shows **Create instance** as **Succeeded**, 100%.
That is your computer. It exists.

Now find its address: open the **Details** tab on that same page and look for the
**public IP address** — four numbers separated by dots. Write it down. Chapter 4 will
replace it with a permanent one, and chapter 5 will use it to log in.

<!-- TODO-SCREENSHOT: images/ch03-instance-details-ip.png — the instance page's Details tab with the Public IP address field in frame; the address itself, OCIDs, and tenancy/compartment names blurred -->

**And while you are on that tab — the `aarch64` you were looking for shows up HERE.**

Back in step 3.3 you were told to ignore the word `aarch64` on the image screen and trust
the shape instead. This is where that promise gets paid. The Details tab prints the full,
real name of the image your machine was built from, and it looks like this:

```
Canonical-Ubuntu-24.04-aarch64-2026.08.25-0
```

Read it left to right: Canonical (who made it), Ubuntu 24.04 (which system), **aarch64**
(which architecture), then the date the image was published. The plain
**Canonical Ubuntu 24.04** row you clicked in the wizard *was* the arm64 image all along
— the console simply doesn't say so until the machine exists. The decoy row with
`aarch64` in its wizard name was never the only arm64 option; it was just the only one
advertising it.

**You know this worked when…** the image name on the Details tab contains **`aarch64`**
and **`24.04`**. If it says something else, you built a different machine than you meant
to, and rebuilding now — before you have put anything on it — costs you ten minutes
instead of a weekend.

**With your AI assistant**

> I'm creating a free-tier Oracle Cloud instance: the shape is VM.Standard.A1.Flex with
> 4 OCPU and 24 GB of RAM, the image is Canonical Ubuntu 24.04, and I enlarged the boot
> volume. The shape is an Ampere arm64 processor. Explain what each
> of those five things is, in plain language, as if I've never made a virtual machine
> before. Then tell me what an "availability domain" is and why an out-of-capacity error
> is common on this free tier. Save this conversation — your coursework in this class is
> attributed as co-authored with your model, and this is part of the record.

---

<a id="chapter-4--give-it-an-address-that-never-changes"></a>
## Chapter 4 — Give it an address that never changes

Your machine probably has a public address right now, but by default it is **ephemeral** —
it belongs to the machine only while the machine is running. Stop the instance, and the
address can be gone when it comes back.

> **If your review pane said `Public IPv4 address: No`, this chapter is your repair.**
> You are about to create an address that belongs to *you* and attach it to the running
> instance. That works whether the machine has an ephemeral address already or none at
> all. Read straight on; nothing extra is required of you.

That matters more than it sounds. The address goes into your SSH config, into your
notes, into your project's settings, and eventually into whatever your device is
talking to. You want to write it down once.

A **reserved** public IP is an address your account owns. It stays yours until you
release it.

### Do this now, before you build anything

> **Important, and the opposite of what some guides say:** Oracle does **not** convert
> an ephemeral address into a reserved one in place. Making the change means removing
> the old address and attaching a new one — **and the address changes.** Done in the
> wrong order, on a machine you've already configured, you cut off your own access.
>
> So we do it in the safe order: create the reserved address **first**, while
> everything still works, then attach it. If anything goes wrong, it goes wrong before
> it can hurt you — you are still connected, nothing is built yet, and the address isn't
> written down anywhere.

### Step 4.1 — Find the page where addresses live

This part of the console is not where you would guess, so here is the path exactly:

**Menu** (the three stacked lines, top left) → **Networking** → **IP management** →
**Reserved public IPs**.

You land on a page headed **Reserved public IPv4 addresses**. On a new account it is
empty, and it says so: **No items to display**.

![The Reserved public IPv4 addresses page reached through Networking and IP management, empty, with the Reserve public IP address button above an empty table](images/ch04-reserved-ip-list-empty.png)

That empty table is a good thing to look at for a second. It is the "before" picture.
Everything in this chapter is about putting one row in it, and then pointing that row at
your machine.

**You know this worked when…** the page title reads **Reserved public IPv4 addresses**,
and the table says **No items to display**. If your table already has a row in it, you
have done this before — skip to step 4.4.

### Step 4.2 — Reserve the address

Click **Reserve public IP address**. A short form opens.

![The Reserve public IP address form: a name field, the compartment selectors, IP address source set to Oracle, a collapsed Tags section, and the Reserve public IP address button](images/ch04-reserved-ip-create.png)

There is almost nothing to do here:

- **Reserved public IP address name** — type something plain: `my-node-ip` is fine. This
  name is cosmetic. It is a label so you can tell your own addresses apart in a list; the
  address itself is what your laptop will actually use, and Oracle picks that.
- **Create in Compartment** and **IP address source compartment** — already filled in.
  Leave them.
- **IP address source** — it reads **Oracle**. Leave it. That means "give me one of
  Oracle's addresses," which is what you want. The alternative is for people who brought
  their own block of addresses, which you did not.
- **Tags** — skip it entirely.

Click **Reserve public IP address** at the bottom.

**You know this worked when…** the form closes and returns you to the list.

### Step 4.3 — Check that it exists, and that it is attached to nothing

Look at your new row.

![The Reserved public IPv4 addresses list with one row: a green Available state badge, an address, and dashes in the VNIC and IP pool columns](images/ch04-reserved-ip-available.png)

- **State** reads **Available**, in green.
- The **VNIC** column shows a dash — `—`.
- The **IP pool** column shows a dash too.

Read those dashes carefully, because they are the entire point of doing this step first.
A dash under **VNIC** means *this address is not attached to any machine yet*. The address
exists, it belongs to you, and it is not yet load-bearing. Nothing you do next can cut you
off from anything, because nothing is standing on it.

This is the habit worth stealing from this chapter, and it applies far beyond Oracle:
**make the replacement before you remove the original.**

**You know this worked when…** your row says **Available** with a dash in the **VNIC**
column. Copy the address in the **Reserved public IP** column into your notes now — this
is the address you will use for the rest of the semester. Throughout the rest of this
guide it is written as `<your-reserved-ip>`; wherever you see that, type your own address
without the angle brackets.

### Step 4.4 — Attach it to your instance

Now point the address at the machine.

This is the longest walk in the guide, and it is where people get lost — including the
person who captured these screenshots, who got lost twice. So read this paragraph before
you click anything. **The setting you want is six doors deep**, and two of the pages you
pass through on the way look exactly like the destination and are not. Knowing that in
advance is most of the battle: when a page looks right but has nothing on it to change,
you have not gone wrong, you are just not there yet.

Here is the whole path in one line. Come back to it whenever you lose your place:

> **Instance → Networking tab → Attached VNICs → your VNIC → IP administration tab →
> the row's ⋮ menu → Edit**

A **VNIC** is a "virtual network interface card" — your machine's network adapter, the
part that actually holds addresses. Your instance has exactly one. Everything below is
you walking from the machine, to its network card, to the single address sitting on that
card, and finally to the setting that changes it. Six doors, one after another.

#### Door 1 — the instance's Networking tab

Open your instance's page (**Compute → Instances**, then click your instance's name).
Along the top is a row of tabs — **Details**, **Networking**, **Storage**, **Security**
and several more. Click **Networking**.

![The instance's Networking tab: a Primary VNIC panel listing Public IPv4 address with a dash, the private IPv4 address, route table, subnet and hostname, and below it the Attached VNICs table with a single row](images/ch04-networking-tab.png)

**This page looks like the destination. It isn't.** It is headed **Primary VNIC**, it
lists **Public IPv4 address** right at the top, and that is the exact thing you came here
to set — but nothing on this panel will let you set it. There *is* an **Edit** button on
the page, and it belongs to **Network security groups**, not to the address. Read the
panel, then keep going. This is wrong floor number one, and recognizing it costs you
nothing; hunting for a control that isn't there costs you twenty minutes.

While you are here, read the top two rows together, because as a pair they are a
diagnosis:

- **Public IPv4 address** — a dash, `–`. No public address at all.
- **Private IPv4 address** — a real address, something like `10.0.0.122`.

Your machine *does* have an address. It just has the private one — the one that exists
only inside your own network from step 3.6, and that your laptop cannot reach. If
chapter 3's Review pane told you **`Public IPv4 address: No`**, this screen is that same
fact shown a second way, and it is where you confirm with your own eyes that this chapter
is the repair you need. If instead you see a real address on the **Public IPv4** row, you
have an *ephemeral* one, and this chapter replaces it with an address you own.

The way onward is at the **bottom** of this page. Scroll down to the section headed
**Attached VNICs**. There is one row in that table: your machine's one network card.

**You know this worked when…** you can see the heading **Attached VNICs** with exactly
one row in the table beneath it.

#### Door 2 — open the VNIC itself

In that table, click the VNIC's **name** — the blue link in the leftmost **Name**
column, the one with a small grey **Primary VNIC** chip beside it.

> **Not the other link in that row.** The same row also carries a link under
> **Subnet/VLAN link**. That one takes you to the subnet — a different object with its
> own pages — and it is by far the easiest wrong click on this screen. If you land
> somewhere talking about CIDR blocks and security lists, you took the subnet link. Press
> your browser's Back button and click the name instead.

**You know this worked when…** the page title changes to the VNIC's own name, with the
word **VNIC** written underneath it and a green **Available** chip beside it.

#### Door 3 — the VNIC's Details tab, which is the second wrong floor

Opening the VNIC lands you on its **Details** tab. Look at it, because it is the more
convincing of the two decoys.

![The VNIC's Details tab: a VNIC Information panel on the left and a Primary IP Information panel on the right, whose Public IP address and Public IP OCID rows both show a dash](images/ch04-vnic-details.png)

The right-hand panel is headed **Primary IP Information**, and it lists **Public IP
address** — dash — and **Public IP OCID** — dash. You are now looking at the very field
you want to change, on the page that owns it, and **you still cannot change it here**.
This whole tab is read-only: it reports, it does not edit.

The door out is in the **tab row**, just under the VNIC's name: **Details**,
**IP administration**, **Monitoring**, **Security**, **Tags**. Everything so far has been
reading. The editing lives one tab across.

**You know this worked when…** you can see **Public IP address** with a dash next to it,
and you have stopped looking for a button beside it.

#### Door 4 — the IP administration tab

Click **IP administration**, the second tab in that row.

> **If you have read another guide — or an earlier version of this one —** you may have
> seen this called an "IPv4 addresses section." That is not what the console prints. The
> **tab** is named **IP administration**; **IPv4 addresses** is the heading of the
> *table* inside it. Look for the tab by the name **IP administration**.

Under the heading **IPv4 addresses** is a table with one row in it, and columns reading
**Private IP address**, **Public IP address**, **IP lifetime**, **Fully qualified domain
name**, **Route Table** and **Assigned**. That single row is your machine's address —
right now, only the private one, marked **(Primary IP)**.

**You know this worked when…** you are looking at a table headed **IPv4 addresses** with
exactly one row in it, and that row's **Private IP address** cell reads your private
address followed by **(Primary IP)**.

#### Door 5 — the row's ⋮ menu, then Edit

At the far right of that row is a small **⋮** button — three stacked dots. That button is
the whole reason the last three pages had nothing to click: on this console, the things
you can *do* to a row live behind its ⋮, not out on the page.

Click it. A short menu opens: **Copy Private IP OCID**, **Copy Public IP OCID**, **Copy
Fully Qualified Domain Name**, **Edit**, **Manage tags**, **Reserve IPv4 address**.

Choose **Edit**. (Not **Reserve IPv4 address** — despite the name, that is not this job.)

**You know this worked when…** a panel opens headed **Edit Private IP Address**.

#### Door 6 — the dialog, and the four choices that matter

![The Edit Private IP Address panel: private address, CIDR prefix length and hostname fields at the top, then Public IP type radio buttons with Reserved public IP selected, Select Existing Reserved IP Address chosen with a compartment dropdown and a reservation dropdown beneath it, a Route Table section set to Use VCN subnet or VNIC route table, and Cancel and Update buttons at the bottom](images/ch04-attach-edit-dialog.png)

The top of the panel repeats what you already know — **Private IP address**, **CIDR
prefix length** (`32`), **Hostname**, **FQDN**. Change none of them. Everything that
matters is below.

1. Under **Public IP type** there are three radio buttons: **No public IP**, **Ephemeral
   public IP**, and **Reserved public IP**. Click **Reserved public IP**. Two more
   choices appear underneath the moment you do.
2. Choose **Select Existing Reserved IP Address**. That is the one you want, because you
   already made the address back in step 4.2 and it is sitting there waiting.
3. Two dropdowns appear below. The left one names a compartment and is already filled in
   — leave it. Open the right one and pick the reservation you created. If you named it
   `my-node-ip` in step 4.2, that is the name you are looking for.
4. Leave the **Route Table** section on **Use VCN, subnet or VNIC route table**. The
   other option — a custom route table for this one address — is for network setups far
   past anything in this course.

Then click **Update**, at the bottom right of the panel.

<details>
<summary>The dialog also offers to create the address right here — why we didn't</summary>

The other radio button, **Create new Reserved IP Address**, makes a brand-new reservation
inside this dialog, without ever visiting the Reserved public IPs page. It works, and it
is one step shorter.

We still did it the long way round, and the reason is step 4.3. Creating the address
first gave you a screen that *proved* the address existed and was attached to nothing —
state **Available**, dash in the **VNIC** column — before you touched the machine's
networking at all. If something is going to fail, that is where you want it to fail: with
your machine untouched and nothing standing on the new address.

Creating it inline collapses "make the replacement" and "install the replacement" into a
single click, so a failure lands in the middle of a change instead of before it. That is
a bad trade on a machine you will depend on for a semester. Same habit as before: **make
the replacement before you remove the original**, and look at it once with your own eyes.
</details>

**You know this worked when…** the panel closes and you are back on the **IPv4
addresses** table.

#### The after-state — the check that actually counts

Look at the row again.

![The IP administration tab after the change: the IPv4 addresses row now shows the private address marked Primary IP alongside a public address marked Reserved, with the row's three-dot menu open showing the Copy options, Edit, Manage tags and Reserve IPv4 address](images/ch04-ip-administration-attached.png)

**You know this worked when…** the row's **Public IP address** column shows an address
with **(Reserved)** after it. That one cell is this entire chapter. (The frame above also
has the ⋮ menu open, so you can see exactly where **Edit** sits if you ever need to come
back here.)

> **Ignore the IP lifetime column.** It may still say **Ephemeral** even after a
> successful attach — as it does in the frame above, which was taken *after* the change
> worked. That is the console being slow to catch up with itself, not a failed change.
> **Trust the `(Reserved)` marker beside the address**, which is the console telling you
> what the address actually is.

A second check, worth the ten seconds it takes: go back to **Networking → IP management →
Reserved public IPs**. Your row's **VNIC** column no longer shows a dash — it now names
your machine's network card. That dash disappearing is the same event seen from the
address's side, and step 4.3 is what made it meaningful.

#### The view from outside — and where you'll look from now on

One last look, and it is the one you will actually use for the rest of the semester. Go
to **Compute → Instances**, the plain list of your machines.

![The Instances list page: the Always Free allowance warning banner across the top, and one instance row showing the name, a green Running state, a populated Public IP column, the private IP beside it, the VM.Standard.A1.Flex shape, and 4 OCPUs and 24 GB](images/ch04-instance-list-with-ip.png)

This is the same page whose amber banner gave you the free-allowance arithmetic back in
chapter 3. Now read the row itself: **Running**, a **Public IP** — your reserved address,
in its own column — the **Private IP** beside it, then **VM.Standard.A1.Flex**, **4**
OCPUs, **24** GB. Everything you asked for across three chapters, read back to you in a
single line.

That **Public IP** column is where this chapter lands. When you come back in Week 6 having
forgotten your address, this is the page to open: one click from the console home, no tabs
to dig through, no VNIC to find. The six-door walk was a one-time trip.

**You know this worked when…** the **Public IP** column on the Instances list holds an
address instead of a dash, and it matches the address in your notes.

Your instance's own **Details** tab shows the same address, alongside the
`Username: ubuntu` you will need in chapter 5.

<!-- TODO-SCREENSHOT: images/ch03-instance-details-ip.png — the instance page's Details tab with the Public IP address field populated; the address itself, OCIDs, and tenancy/compartment names blurred. CROSS-WIRED: this is the same frame chapter 3 step 3.9 needs — capture once, insert in both places. -->

If the machine had an ephemeral address before, it is gone now and **the address has
changed**. That is expected, and it is why we did this before you built anything.

### Step 4.5 — Use the new address

From here on, everywhere you would have typed an address, type this one. In chapter 5 the
command to log in will be:

```bash
ssh ubuntu@<your-reserved-ip>
```

Cross out any older address in your notes. Keeping two addresses written down, one of
which no longer works, is a reliable way to lose an evening to a connection that "just
stopped working."

**You know this worked when…** there is exactly one address in your notes, it is the
reserved one, and you would not have to look in the console to find it again.

### Step 4.6 — Know the one billing rule

A reserved address that is **not attached to anything** can bill you. Attached and in
use, it costs nothing.

So: if you ever terminate this instance for good — at the end of the semester, say —
**release the reserved IP too**. Don't leave a stranded address behind you.

**You know this worked when…** you can state the rule from memory: attached is free,
orphaned is not.

<details>
<summary><strong>Fallback:</strong> you already built things on an ephemeral address</summary>

If you found this guide after setting your machine up, you can still swap — carefully,
in this order, and never the other way round:

1. **Create the reserved public IP first**, while your working connection is still up.
   If creation fails, you have lost nothing.
2. Only then change the address on the VNIC, using exactly the six-door path in step 4.4
   — the **IP administration** tab, the row's **⋮** menu, **Edit** — and switch
   **Public IP type** from **Ephemeral public IP** to **Reserved public IP**.
3. **Your address changes.** Your SSH will refuse to connect until you update it
   everywhere you wrote it down.
4. Your machine will now introduce itself at a new address. Chapter 5 explains how to
   confirm it's still *your* machine and not a stranger's: the fingerprints match.

The rule underneath: never release the thing you're standing on before the replacement
exists.
</details>

**With your AI assistant**

> On Oracle Cloud, what is the difference between an "ephemeral" public IP and a
> "reserved" public IP? Explain in plain language why I would want a reserved one for a
> machine I'll use all semester, and what happens to a reserved IP that isn't attached
> to any machine. I'm a beginner — no jargon unless you define it.

---

<a id="chapter-5--your-first-login-and-looking-around"></a>
## Chapter 5 — Your first login, and looking around

### Step 5.1 — Connect

Back in your terminal. Replace `<your-reserved-ip>` with the reserved address you
wrote down in chapter 4 — no angle brackets:

```bash
ssh ubuntu@<your-reserved-ip>
```

Read that command: connect **as the user `ubuntu`**, **at** that address. The login name
is `ubuntu` because you chose the Ubuntu image; that was step 3.3 paying off.

You do not have to take that on trust either. Back in the console, on your instance's
**Details** tab, there is a section headed **Instance access** which prints, in as many
words:

```
Username: ubuntu
```

The console is telling you the login name. This is worth noticing as a habit, not just a
fact: a surprising amount of what you need is printed somewhere on the screen you are
already looking at. Had you taken the Oracle Linux image instead, that same line would
have read `opc`, and every Ubuntu tutorial you found would have quietly failed to work.

### Step 5.2 — The machine introduces itself

The first time — and *only* the first time — SSH stops before connecting and asks you a
question.

![A terminal on the first connection: the message that the authenticity of the host can't be established, an ED25519 key fingerprint line, a note that the key is not known by any other names, and the prompt asking whether you are sure you want to continue connecting, yes, no, or the fingerprint](images/ch05-ssh-fingerprint-prompt.png)

What it says, line by line:

- **"The authenticity of host … can't be established."** Your laptop has never talked to
  this computer before.
- **"ED25519 key fingerprint is: …"** Here is the far computer's identity, as a short
  string of characters. This is *its* key — not yours, and nothing to do with the key
  pair you made in chapter 2.
- **"This key is not known by any other names."** Your laptop checked its records and
  found nothing.
- **"Are you sure you want to continue connecting (yes/no/[fingerprint])?"**

**This is not an error, and nothing is broken.** Nothing has failed; you are being
introduced. Type the full word `yes` and press Return. (Not `y` — it wants the whole
word.)

> The captured frame above shows the command with an extra `-i ~/.ssh/…` option, which
> points SSH at one specific key file. You do not need it: plain
> `ssh ubuntu@<your-reserved-ip>` finds your key on its own. The question SSH asks is
> identical either way.

That fingerprint is your machine's identity, and it is genuinely useful later: **if the
address ever changes and the fingerprints still match, it is the same machine.** That is
how you prove you reached your own computer and not a recycled address belonging to
somebody else. Your laptop remembers the fingerprint from now on, and will warn you
loudly if it ever changes unexpectedly. That warning is a feature. Listen to it.

Answer `yes`, and SSH tells you it has written that identity down —
**"Warning: Permanently added … to the list of known hosts"** — and then the far computer
greets you.

![The same terminal after answering yes: the warning that the host was permanently added to the list of known hosts, the Ubuntu welcome banner naming the release and the aarch64 architecture, a system information block with load, disk usage, memory and the private IPv4 address, update notices, and a new prompt reading ubuntu at the instance name](images/ch05-ssh-first-login.png)

The word **"Warning"** there is a poor choice on SSH's part. Nothing is wrong. It means
"I have remembered this machine," which is exactly what you asked for by typing `yes`.
You will not be asked again.

**You know this worked when…** the prompt at the bottom of your terminal changes to
`ubuntu@` followed by your instance's name and ending in `:~$`. That prompt is the
verification: **you are typing on the far computer now.** Everything you type goes there
until you type `exit`.

> Worth noticing: **you opened no firewall and configured no ports to get here.** The
> network the wizard built for you in step 3.6 came with one door already open — SSH on
> port 22, from anywhere — which you can go and look at any time. Chapter 3's
> "opening another port" box shows you that rule sitting in the security list, and it is
> where you will go when your project needs a second door.

<details>
<summary>Typed <code>yes</code> before you read it? Here's how to see it again</summary>

Easily done, and nothing is lost. Your laptop simply has the machine's identity written
down now, so it stops asking. To make it forget and ask you once more:

```bash
ssh-keygen -R <your-reserved-ip>
```

That removes just that one machine from your laptop's list of known hosts (the file
`~/.ssh/known_hosts`). Connect again and you will get the whole introduction from the
top, fingerprint and all.

*You know this worked when…* your next `ssh ubuntu@<your-reserved-ip>` shows you the
"authenticity of host … can't be established" question a second time.

This is also the command to reach for if you ever *do* rebuild the machine at the same
address. A new machine has a new identity, your laptop notices the mismatch, and it
refuses to connect with a loud warning — correctly, because that is exactly what an
impostor would look like. Clear the old record only when *you* are the reason it changed.
</details>

<details>
<summary>If the connection is refused, times out, or asks for a password</summary>

- **Times out / no response:** almost always the address. Check it against the instance
  page. Also confirm the instance state is RUNNING.
- **"Permission denied (publickey)":** the far machine doesn't recognize your key.
  Confirm it was the **public** key you gave the wizard in step 3.6, and that you're
  connecting as
  `ubuntu`, not as your laptop username.
- **It asks for a password:** it should not, and no password will work. Same cause as
  above — the key isn't matching.
- **Truly locked out with no SSH at all:** the console has a **serial console** that
  works without SSH, which is the emergency door. Ask your instructor before going
  through it.

For your assistant:

> Here is the exact error text: `<paste the whole thing>`. Here is what I was doing: I
> ran `ssh ubuntu@<address>` to connect to my Ubuntu cloud machine for the first time,
> using an ed25519 key I generated and pasted into the cloud console when I created the
> machine. What is wrong and how do I check?
</details>

### Step 5.3 — The payoff: read the greeting

Do not type anything yet. Scroll up and read what the machine just told you, because
that greeting answers three questions students usually go hunting for.

**1. The architecture — the payoff of this entire guide.** The first line of the welcome
reads:

```
Welcome to Ubuntu 24.04.4 LTS (GNU/Linux 6.17.0-1020-oracle aarch64)
```

There it is: **`aarch64`**, printed in the greeting, before you have run a single
command. This machine speaks the same machine language as your Raspberry Pi or your
handheld. Software you build here can run there. That is the whole reason this guide
exists, and the computer volunteered the proof the moment you walked in.

**You know this worked when…** the word `aarch64` appears in that first welcome line.

**2. Your disk — and why the number looks wrong.** In the system-information block:

```
Usage of /:   1.4% of 139.41GB
```

You asked for **145 GB** in step 3.7 and Linux reports **139.41 GB**. Nothing is missing
and nobody shortchanged you. Two ordinary things happened: storage is sold in one size of
"gigabyte" and reported by the operating system in a slightly larger one, and a
filesystem always keeps a little space for its own bookkeeping. **A number a few percent
below what you asked for is correct.** A number *wildly* below it — 40-something GB, say
— would mean the custom boot volume size never took, and that is worth going back to
step 3.7 for.

**3. The address in the greeting is not the one you connected to.** Also in that block:

```
IPv4 address for enp0s6: 10.0.0.122
```

This confuses almost everyone, so read it slowly. That is the machine's **private**
address — the `10.0.0.x` one from inside your own network, the same one you saw on the
Networking tab in chapter 4. The **reserved public address you actually typed to get
here does not appear in this banner at all.** The machine genuinely does not know its own
public address; Oracle's network translates it on the way in. (`enp0s6` is just the name
Linux gave the network card.)

So if you ever forget your address, **do not look for it here**. It is in your notes, and
in the console on the instance's Details tab.

The rest of the greeting is routine housekeeping: how many updates are waiting, a note
about Expanded Security Maintenance you can ignore, and a reminder that administrator
commands start with `sudo`.

> **One privacy note, worth knowing before you screenshot this for anybody.** The line
> reading **"Last login: … from …"** ends with the address you last connected *from* —
> your home, your studio, the campus wifi. It is about you, not about the node. That is
> why it is blurred in the frame above, and it is worth blurring in yours before you post
> a terminal screenshot in the class repo or hand one to an assistant.

#### The same fact, on demand

The greeting only appears at login. When you want the architecture again mid-session,
ask for it directly:

```bash
uname -m
```

**You know this worked when…** the answer is exactly:

```
aarch64
```

Same word, same meaning, printed on request instead of in a greeting. Worth running once
now, simply so you have typed a command on your own computer in a data center and watched
it answer.

### Step 5.4 — Look at your computer

Three commands, purely to see what you have. Nothing here changes anything.

```bash
htop
```

A live picture of the processor cores and memory. You should count **4 processors** and
see roughly **24 GB** of memory. Press `q` to quit.

<!-- TODO-SCREENSHOT: images/ch05-htop.png — htop running, with 4 CPU meters and the ~24 GB memory total visible; hostname and any address blurred -->

```bash
df -h
```

How much disk you have. Look for the large number matching the boot volume you asked for
in step 3.7 — remembering from step 5.3 that a figure a few percent under your 145 GB is
the correct answer, not a shortfall.

<!-- TODO-SCREENSHOT: images/ch05-df-h.png — df -h output with the root filesystem's size visible -->

```bash
free -h
```

Memory, in plain numbers.

**You know this worked when…** the numbers match what you asked for in chapter 3: 4
processors, about 24 GB of memory, and a disk far larger than the default. If any number
is wrong, you built a different machine than you meant to — better to find out now than
in Week 11.

> If `htop` isn't installed, Ubuntu will tell you the command isn't found and suggest
> how to install it. Reading what a computer suggests, and doing it, is most of Linux.

**With your AI assistant**

> I just connected to my Ubuntu 24.04 cloud machine over SSH for the first time. Explain
> what these outputs are telling me, one at a time, in beginner language: `uname -m`
> printed `aarch64`; then explain what `htop`, `df -h`, and `free -h` show. Also explain
> what the "host key fingerprint" message was when I first connected, and why it isn't
> an error.

---

<a id="chapter-6--make-it-durable"></a>
## Chapter 6 — Make it durable

You have a working machine. This chapter makes it *stay* working and *stay* easy to
reach.

### Step 6.1 — Stop typing the address

Right now, connecting means remembering an address. Let's make it a name.

Log out of the node first (type `exit`, or press `Ctrl` + `D`) so you are back on your
own laptop. Then open the file `~/.ssh/config` in a text editor — it may not exist yet,
which is fine; create it.

Add this block, replacing the address with yours:

```
Host mynode
    HostName <your-reserved-ip>
    User ubuntu
```

Save it.

<!-- TODO-SCREENSHOT: images/ch06-ssh-config.png — the ~/.ssh/config Host block open in an editor; the HostName address blurred -->

Now connect with:

```bash
ssh mynode
```

**You know this worked when…** you land on the node's prompt without typing an address
or a username. That is the command you'll use for the rest of the semester. Name it
something you like; `mynode` is only a suggestion.

<details>
<summary><strong>Expert shortcut</strong> — a fuller Host block</summary>

```
Host mynode
    HostName <your-reserved-ip>
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
```

`IdentityFile` matters once you have more than one key. `ServerAliveInterval` keeps a
long build from dying silently on a sleepy home router — worth it the first time a
30-minute compile survives.
</details>

### Step 6.2 — Know what survives and what doesn't

Three different words that sound similar and mean very different things:

| Action | What happens |
|---|---|
| **Stop** / **Start** | The machine powers off and on. Your **disk** and your **reserved IP** survive. Everything you installed is still there. Safe. |
| **Reboot** | Same machine, restarted. Everything survives. |
| **Terminate** | The machine is **destroyed**, and the boot volume with it by default. Everything you built is gone and cannot be recovered. |

There is no undo for terminate. Read the confirmation dialog before you click it — it
is the only truly dangerous button in the console.

> **There is a safety net, if you set it up.** The same free allowance that gave you your
> disk (step 3.7) also includes **5 volume backups** — snapshots of your disk that survive
> the machine. This guide does not teach them, but they exist, they are free, and they are
> worth asking your assistant about once your project has something in it you would hate
> to lose.

<!-- TODO-SCREENSHOT: images/ch06-instance-actions.png — the instance action menu showing Stop / Reboot / Terminate options; instance name and OCID blurred -->

**You know this worked when…** you can say out loud which of those three you would use
to save power over winter break (stop), and which you would never click by accident
(terminate).

### Step 6.3 — Log in once a week (this is not optional)

Oracle reclaims **idle** Always Free machines. This is a real published policy, not a
rumor. A student who sets this node up in Week 3 and ignores it until Week 11 may find it
stopped — or gone.

Don't go looking for the exact rule. Oracle does not publish a number you can plan
against — no "below X% processor use for Y days" you could satisfy with a clever trick —
and any specific threshold you find on a forum is somebody's guess. **Treat it as: a
machine nobody uses is a machine at risk.** That is both the honest version and, as it
happens, the useful one.

The fix is a habit, not a setting:

> **Once a week, log in and do something.** Anything. Run `htop`. Update the system with
> `sudo apt update && sudo apt upgrade`. Poke at your project.

This costs you two minutes, protects your machine, and — genuinely — is how you get
comfortable in a terminal. Nobody learns a shell by reading about it. Put it in your
calendar for the same day each week, right now, before you close this page.

**You know this worked when…** there is a weekly repeating reminder in your calendar
that says to log into your node.

**With your AI assistant**

> I have an Ubuntu 24.04 machine on Oracle Cloud free tier that I need to keep alive all
> semester. Explain the difference between stopping, rebooting, and terminating an
> instance, and what I lose in each case. Then explain why a cloud provider might
> reclaim an idle free machine, and suggest a simple weekly habit that keeps mine
> active. I'm a beginner.

---

<a id="chapter-7--now-bring-your-ai"></a>
## Chapter 7 — Now bring your AI

You now have infrastructure. This chapter is about *using* it for the thing you actually
came here to make.

Here is the shape of the idea. Your device — the Pi, the handheld, the board on your
desk — is small, slow to compile on, easy to fill up, and annoying to work on directly.
Your node is large, fast, always on, and **the same architecture**. So:

> **Build and test on the node. Run on the device.**

Write the code on the node, install the big libraries there, let a long build run
overnight there, and move the finished thing to the device. Nothing has to be
cross-compiled or translated, because the two machines speak the same language. This is
not systems administration for its own sake — it is a workshop with a big bench, so the
delicate object in your hands stays uncluttered.

<!-- TODO-SCREENSHOT: images/ch07-node-at-work.png — a terminal on the node doing real work (a build or install running across all 4 cores), as the closing payoff image; hostname suffix and address blurred -->


### How to ask your assistant for a toolchain

A **toolchain** is the collection of tools your project needs: a language, its
libraries, the things that build and test your code. You don't have to know which ones.
Describe your project, and let your assistant propose the toolchain — then read what it
proposes before you run it.

Fill in the blanks and paste this into whatever assistant you use:

> My cloud node is Ubuntu 24.04 on arm64 (aarch64), with 4 CPUs and 24 GB of RAM. I
> connect to it over SSH. My device is a [Raspberry Pi 5 / other device] running
> [Raspberry Pi OS / other OS]. My project is: [one sentence — for example, a bedside
> device that plays a breathing exercise when a heart-rate sensor spikes]. Help me set
> up the node so I can build and test the software there and then get it onto the
> device. Give me one command at a time, tell me what each one does before I run it,
> and after each one tell me how to check it worked. I'm new to Linux.

That last sentence is doing a lot of work. Keep it.

### Three worked starting points

Pick the one nearest your project and adapt the blanks.

**A camera or sensor project, in Python:**

> On my Ubuntu 24.04 arm64 cloud node, help me set up Python with a virtual environment
> and OpenCV so I can develop an image-processing script. The script will eventually run
> on a Raspberry Pi 5 with a camera module. Explain what a virtual environment is and
> why I want one. One command at a time, with a check after each.

**A small tool for a handheld device:**

> I want to build a small command-line tool on my Ubuntu 24.04 arm64 cloud node and then
> copy the finished binary to my handheld Linux device, which is also arm64. Explain why
> I can build it on the node and run it on the handheld without cross-compiling. Then
> help me set up the build tools and show me how to copy the file to the device.

**A web service your device talks to:**

> On my Ubuntu 24.04 arm64 cloud node I want to run a small web service that my
> Raspberry Pi sends sensor readings to, and that shows a simple web page of those
> readings. Start me with the simplest thing that works, and tell me which network port
> I need to open in my cloud provider's firewall and how to test it from my laptop.

(That last one is when you'll want the "opening another port" box back in chapter 3.)

### What this looks like at full scale — the Week 5 case study

The handheld prompt above is not hypothetical. The course's case study,
[**ETK — the Emulation Tuning Kit**](https://github.com/mercurious/etk), is a patched
Linux distribution, a custom kernel, a GPU driver and a PlayStation 3 emulator for an
arm64 handheld (the Retroid Pocket Flip 2), and since its 0.8.4 release every binary in
it has been built on a node exactly like the one you just made. Its changelog says so:
*"every binary in this release was built on a machine that is not the maintainer's
laptop."*

Two scripts carry the whole workflow, and you will read both in Week 5 and write your
own versions of them in Week 8:

- **`forge.sh`** runs on the laptop and drives the **node**: it starts the kernel, driver
  and emulator builds over SSH, inside containers, detached so a dropped connection does
  not kill a two-hour compile, and it skips any build whose inputs have not changed. Out
  the other end comes a flashable SD-card image. This is the "compiler toolchain builds
  itself overnight" line from chapter 3, cashed — and it is why chapter 3 had you take
  24 GB and a 145 GB disk rather than something smaller. The same node is your model
  server from Week 11 on; you will learn to clear the bench before a big build, which is
  the whole art of doing two jobs on one free machine.
- **`install.sh`** runs on the laptop and drives the **device**: it copies the finished
  pieces to the handheld over SSH, verifies each one landed, and refuses to run if a game
  is in progress. Its first comment reads *"the operator runs this script; Claude never
  does."*

That last rule is the one to take away. ETK's
[Track Manual](https://github.com/mercurious/etk/blob/main/TRACK_MANUAL.md) calls it
**bytes-to-atoms**: the assistant works in bytes — code, analysis, a staged build — which
are cheap and reversible; a human presses the button at the three moments that reach the
physical world — deploying to hardware, spending money, publishing to other people — not
because the human reasons better, but because only a human can be accountable. It is
chapter 0's Rule 1, grown up. And its companion, *"verify the surface, not the pipeline"*
— a change is not done until the device's own screen shows it, after a cold boot — is
Rule 2, "no step ends in faith," applied to a machine in your hand.

### If you have no paid assistant

Every prompt in this guide works pasted into a free chat assistant. None of this
requires a subscription. If you completed the Week 2 GitHub setup, the **GitHub Student
Developer Pack** also gives verified students a free AI assistant that works inside an
editor — one option among many, not a requirement and not better than what you already
use. Use whatever you have. The course cares that you direct a model well, not which
company's model it is.

<details>
<summary><strong>Expert shortcut</strong> — if you use an agentic CLI assistant</summary>

If your assistant runs as a command-line agent (Claude Code, Codex, Cursor's terminal
agent, or similar), you can install it *on the node itself* and let it work directly in
the node's filesystem — edit, build, run, read the errors, and iterate without you
copying output back and forth.

Two cautions worth more than the convenience:

- Read what it proposes before you approve it, especially anything with `sudo`. The
  node is small enough to rebuild, but rebuilding costs you an evening.
- Any credentials you put on the node live on a machine reachable from the public
  internet. Keep secrets out of your project files and out of your shell history.

Students without a CLI assistant lose nothing here. Pasting between a chat window and a
terminal teaches you to read the output, which is the skill being graded.
</details>

### When it breaks — and it will

Something will fail. That is the normal condition of this work, not evidence that you
are bad at it. What separates a fast recovery from a lost evening is **what you paste**.

Always paste the exact text:

> Here is the exact error text: `<paste everything, including the parts that look like
> noise>`. Here is what I was doing: `<one sentence>`. Here is what I expected to
> happen: `<one sentence>`.

Three habits that make your assistant dramatically more useful:

1. **Never describe an error in your own words when you can paste it.** "It didn't work"
   is unanswerable. Forty lines of ugly output is a diagnosis.
2. **Say what you already tried.** Otherwise you'll be told to try it again.
3. **Ask "what does this command do?" before running it.** Especially anything with
   `sudo`, `rm`, or a `curl … | bash` pipe. You are allowed to say no to your assistant.

And when you are stuck for more than an hour: open a **Help request** issue in the class
repo with the exact command and the exact output. Being stuck is not a secret worth
keeping.

### Keep the transcript

Save these conversations. Your coursework in this class is attributed as co-authored
with a specific, named model, and the record of how you directed it is part of what is
evaluated. The transcript of standing up this node — including the parts where it went
wrong — is a legitimate, useful artifact. Don't throw it away because it wasn't clean.

### One last thing

**This node comes back in Week 11**, when you host your own model on it. That is why you
took the full 4 OCPU / 24 GB and the large disk. Keep it alive: log in weekly, don't
terminate it, don't let it go idle.

You now own a computer in a data center that speaks the same language as the thing on
your desk. Go make it do something nobody asked for.

---

*Every step in this guide ends with something you can see. If you found a step that
didn't, that's a bug in the guide — open an issue and say which one.*
