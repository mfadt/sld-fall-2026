# Setting up a Free Oracle Cloud Node for arm64 Ampere

**Week 3 homework support · PSAM 5600 B, Fall 2026**

<!--
DRAFT — Phase 1 (text only). Screenshots are captured in Phase 2 and live in
docs/images/. Every frame this guide needs is marked below as:
  <!-- TODO-SCREENSHOT: images/chNN-slug.png — what the frame must show -- >
and is listed with its redaction requirements in docs/shot-list.md.
Items marked ASK-OPERATOR[...] are facts to confirm before publishing.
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
`VM.Standard.A1.Flex` at 4 OCPU / 24 GB, Ubuntu 24.04 aarch64, boot volume grown toward
the free block-storage allowance, wizard-default networking. Create a **Reserved Public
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

<!-- TODO-SCREENSHOT: images/ch01-console-home.png — the console landing page after first sign-in; tenancy name, account email, and any OCID cropped or blurred -->

**You know this worked when…** you sign out and sign back in successfully using only what
you saved. Do this now, once. It takes a minute and saves you an evening.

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

<!-- TODO-SCREENSHOT: images/ch02-keygen-macos.png — a macOS Terminal running ssh-keygen, showing the prompts and the "key fingerprint" output; fingerprint and randomart blurred, username in the path cropped -->
<!-- TODO-SCREENSHOT: images/ch02-keygen-windows.png — the same command in Windows PowerShell, showing that it is the identical command -->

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

<!-- TODO-SCREENSHOT: images/ch02-public-key.png — terminal output of the .pub file, with the key body blurred and only the "ssh-ed25519" prefix and trailing comment legible -->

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

## Chapter 3 — Request the free instance

An **instance** is one virtual computer. This is the chapter where you get yours.

### The spec you are asking for, and why

| Setting | Value |
|---|---|
| Shape | `VM.Standard.A1.Flex` (the Ampere arm64 shape) |
| Processors | **4 OCPU** |
| Memory | **24 GB** |
| Image (operating system) | **Ubuntu 24.04 LTS**, the **aarch64** build |
| Boot volume | grown well beyond the default — around **145 GB** |
| Networking | whatever the wizard suggests. Do not change it. |

Three things to understand before you click:

**Take the whole allowance.** 4 OCPU and 24 GB is the entire Always Free compute
allowance, spent on one machine. You could split it into four small machines instead.
Don't. One machine is one thing to remember, one address, one login.

**24 GB is not extravagance — it's Week 11.** In Week 11 you will run your own AI model
on this node. A model that gives useful answers needs room to think. A 1 GB machine
cannot host one; this machine can. If you take a smaller shape now to save trouble, you
will rebuild it later. Take the full allowance today.

**Choose Ubuntu, not Oracle Linux.** Oracle offers its own Linux, and it works, but
your login name there is `opc` and roughly every tutorial and every AI answer on the
internet assumes Ubuntu and the login name `ubuntu`. Choosing Ubuntu means the help you
find matches the machine you have. That is worth more than any technical difference at
this stage.

> A machine this size is not a demo. On this exact specification, a full compiler
> toolchain builds itself from source overnight, unattended. It is a real computer.

### Step 3.1 — Open the instance-creation wizard

In the console, go to the section for **Compute**, then **Instances**, and start
creating a new instance.

ASK-OPERATOR[Confirm the exact console menu path and button label to reach the
create-instance wizard, and capture it — the navigation menu wording drifts.]

<!-- TODO-SCREENSHOT: images/ch03-create-wizard-top.png — the top of the create-instance wizard: name field, compartment, and availability domain selector; tenancy/compartment names blurred -->

**You know this worked when…** you are on a form asking you to name the instance. Name
it something you'll recognize — `sldllm-node` is fine. The name is for you; it is not
the address.

### Step 3.2 — Choose the image and shape

Two choices on this screen, and they are the two that matter most in this guide.

1. **Image**: change it to **Ubuntu 24.04**, and make sure you pick the **aarch64**
   build. If you leave the default you may get the wrong operating system entirely.
2. **Shape**: change it to **VM.Standard.A1.Flex**, then set the sliders or fields to
   **4 OCPU** and **24 GB** of memory.

<!-- TODO-SCREENSHOT: images/ch03-image-ubuntu-aarch64.png — the image selection panel with Ubuntu 24.04 aarch64 chosen and the architecture label visible -->
<!-- TODO-SCREENSHOT: images/ch03-shape-a1flex.png — the shape panel with VM.Standard.A1.Flex selected and the OCPU/memory controls set to 4 and 24 -->

**You know this worked when…** the summary on this screen reads back all four facts to
you: Ubuntu 24.04, aarch64 (or arm64), `VM.Standard.A1.Flex`, 4 OCPU / 24 GB. Read them
back to yourself before continuing. A wrong architecture here means everything you
build later will refuse to run on your device.

### Step 3.3 — Leave the networking alone

Further down, the wizard offers networking settings. It will create a virtual network,
a public subnet, an internet gateway, and a rule that lets SSH reach your machine —
all of it, correctly, by itself.

**Change nothing here.** Building a network by hand first is the classic way people
strand themselves with a machine they cannot reach. Accept the defaults and make sure
the option to assign a public address is on.

<!-- TODO-SCREENSHOT: images/ch03-networking-defaults.png — the wizard's networking section with its create-new-VCN defaults and the public-IP option enabled; any pre-existing network names blurred -->

**You know this worked when…** the networking section says it will *create* a new
virtual cloud network and subnet for you, and shows that your instance will get a
public address.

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

**Door 1 — the network, in the console.** Add an **ingress rule** to the security list
attached to your subnet, in the console's networking section: source `0.0.0.0/0`,
protocol TCP, and the destination port you want.

<!-- TODO-SCREENSHOT: images/ch03-security-list-ingress.png — the security list ingress rule form, showing source CIDR, protocol, and destination port fields; VCN and compartment names blurred -->

*You know this worked when…* the new rule appears in the security list, showing your
port number.

**Door 2 — the machine, over SSH.** The image arrives with firewall rules already
loaded: it accepts SSH on port 22, replies to pings, keeps conversations you started —
and refuses everything else. Your port is in "everything else". Log into the node and
add your port ahead of that refusal:

```bash
sudo iptables -I INPUT 5 -p tcp --dport <port> -j ACCEPT
```

Replace `<port>` with your number, no angle brackets. The `5` is a position: it puts
your rule just before the rule that does the refusing. Order is everything in a
firewall — a rule after the refusal never gets read.

<!-- TODO-SCREENSHOT: images/ch03-iptables-open-port.png — a terminal on the node running the iptables insert and then listing the INPUT chain, with the new ACCEPT rule sitting above the REJECT rule; hostname suffix and any addresses blurred -->

*You know this worked when…* the rule is listed above the refusal rule, and — the real
test — **the port answers from your laptop**. In a browser, visit
`http://<your-reserved-address>:<port>`, or from your laptop's terminal run
`curl http://<your-reserved-address>:<port>`. Something must be listening on the node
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

### Step 3.4 — Paste your public key

The wizard asks for an SSH key. This is why chapter 2 came first. Paste the single line
you copied — the one starting `ssh-ed25519` — into the paste box, or upload the `.pub`
file.

If you paste the private key here by mistake, stop, delete both keys, and generate a
new pair. Do not use a private key that has been pasted anywhere.

<!-- TODO-SCREENSHOT: images/ch03-ssh-key-paste.png — the add-SSH-keys panel with the paste option selected; any key material blurred -->

**You know this worked when…** the console shows the key was accepted, and what it
shows begins with `ssh-ed25519`. If the console rejects it, you probably pasted a line
break in the middle — copy again and paste into one line.

### Step 3.5 — Grow the boot volume

The **boot volume** is your machine's disk. The default is modest. There is a field to
set a custom size — raise it to about **145 GB**.

This costs nothing (it is inside the free storage allowance) and it is another Week 11
decision: model files are large, and so are the toolchains you will build. Filling a
disk later is tedious to fix; asking for the space now is one number in one field.

ASK-OPERATOR[Confirm the exact Always Free block-storage total to quote here, so
students know the ceiling and don't request more than the allowance covers.]

<!-- TODO-SCREENSHOT: images/ch03-boot-volume-size.png — the boot volume section with the custom size field filled in -->

**You know this worked when…** the boot volume size field reads your chosen number
instead of the default.

### Step 3.6 — Create it

Click the button that creates the instance, and wait. Provisioning takes a few minutes.

<!-- TODO-SCREENSHOT: images/ch03-instance-running.png — the instance detail page with state RUNNING and the public IP visible; OCID, tenancy name, and the IP address itself blurred -->

**You know this worked when…** the instance page shows the state **RUNNING** (usually
green) and displays a **public IP address** — four numbers separated by dots. Write that
address down. Chapter 4 will replace it with a permanent one, and chapter 5 will use it
to log in.

<details>
<summary><strong>"Out of capacity" — read this, it is normal</strong></summary>

You will very likely see an error saying there is no capacity for the shape you asked
for. **This is expected.** Free Ampere machines are in constant demand and the supply
moves hour to hour. It is not your account, your card, or a mistake you made.

<!-- TODO-SCREENSHOT: images/ch03-out-of-capacity.png — the capacity error as the console presents it, so students recognize it instantly; tenancy/compartment identifiers blurred -->

What actually works, in order:

1. **Try a different availability domain.** If your region offers more than one, the
   wizard lets you pick; they have separate capacity.
2. **Retry at odd hours.** Early morning and late night in your region are genuinely
   better. Retrying is free and costs you nothing but a click.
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

**With your AI assistant**

> I'm creating a free-tier Oracle Cloud instance: shape VM.Standard.A1.Flex, 4 OCPU,
> 24 GB RAM, Ubuntu 24.04 for aarch64, with the boot volume enlarged. Explain what each
> of those five things is, in plain language, as if I've never made a virtual machine
> before. Then tell me what an "availability domain" is and why an out-of-capacity error
> is common on this free tier. Save this conversation — your coursework in this class is
> attributed as co-authored with your model, and this is part of the record.

---

## Chapter 4 — Give it an address that never changes

Your machine has a public address right now, but by default it is **ephemeral** — it
belongs to the machine only while the machine is running. Stop the instance, and the
address can be gone when it comes back.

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

### Step 4.1 — Create a reserved public IP

In the console's networking section, create a new **Reserved Public IP** in your
region. Give it a name you'll recognize.

ASK-OPERATOR[Confirm the exact console path and labels for creating a Reserved Public
IP (the create-side navigation), and capture it. The attach-side path in step 4.2 is
confirmed; the create-side is not.]

<!-- TODO-SCREENSHOT: images/ch04-reserved-ip-create.png — the create-reserved-public-IP form, and the resulting entry in the reserved IP list; the address itself and any compartment name blurred -->

**You know this worked when…** the reserved IP appears in the list with a state saying
it is available, and it is **not yet attached** to anything.

### Step 4.2 — Attach it to your instance

The path through the console is:

**Instance → Attached VNICs → (your VNIC) → IPv4 Addresses → Edit → assign the reserved
IP.**

A **VNIC** is a "virtual network interface card" — the machine's network adapter, the
part that holds addresses. Your instance has one.

<!-- TODO-SCREENSHOT: images/ch04-vnic-ipv4-addresses.png — the VNIC's IPv4 Addresses list before the change, showing the ephemeral public IP entry; addresses and OCIDs blurred -->
<!-- TODO-SCREENSHOT: images/ch04-assign-reserved.png — the edit dialog where the reserved public IP is selected and assigned; addresses blurred -->

**You know this worked when…** the instance's detail page shows your **reserved**
address as its public IP. Copy that address into your notes now, and cross out the old
one. This is the address you will use for the rest of the semester.

### Step 4.3 — Know the one billing rule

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
2. Only then remove the ephemeral address from the VNIC and assign the reserved one in
   its place.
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

## Chapter 5 — Your first login, and looking around

### Step 5.1 — Connect

Back in your terminal. Replace `<your-address>` with the reserved address from
chapter 4 — no angle brackets:

```bash
ssh ubuntu@<your-address>
```

Read that command: connect **as the user `ubuntu`**, **at** that address. The login name
is `ubuntu` because you chose the Ubuntu image; that was step 3.2 paying off.

### Step 5.2 — The machine introduces itself

The first time, SSH stops and says something like *"The authenticity of host … can't be
established"* and shows a **fingerprint** — a long string of characters.

**This is not an error, and nothing is broken.** Your machine has never met this
computer before, so it is showing you the far computer's identity and asking whether to
remember it. Type `yes` and press Return.

<!-- TODO-SCREENSHOT: images/ch05-host-key-prompt.png — the first-connection authenticity prompt in a terminal; the fingerprint string and the IP address blurred -->

That fingerprint is your machine's identity, and it is genuinely useful later: **if the
address ever changes and the fingerprints still match, it is the same machine.** That
is how you prove you reached your own computer and not a recycled address belonging to
somebody else. Your laptop remembers the fingerprint from now on, and will warn you
loudly if it ever changes unexpectedly. That warning is a feature. Listen to it.

**You know this worked when…** the prompt in your terminal changes to something ending
in `ubuntu@` and your instance's name, with a `$` at the end. You are typing on the far
computer now. Everything you type goes there.

<details>
<summary>If the connection is refused, times out, or asks for a password</summary>

- **Times out / no response:** almost always the address. Check it against the instance
  page. Also confirm the instance state is RUNNING.
- **"Permission denied (publickey)":** the far machine doesn't recognize your key.
  Confirm you pasted the **public** key in step 3.4, and that you're connecting as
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

### Step 5.3 — The payoff: confirm the architecture

Type:

```bash
uname -m
```

**You know this worked when…** the answer is exactly:

```
aarch64
```

<!-- TODO-SCREENSHOT: images/ch05-uname-aarch64.png — terminal showing the ubuntu@ prompt and `uname -m` printing aarch64; hostname suffix and IP blurred -->

Stop and notice what that means. This machine speaks the same machine language as your
Raspberry Pi or handheld. Software you build here can run there. That is the entire
reason this guide exists, and you just proved it in one word.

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

How much disk you have. Look for the large number matching the boot volume you asked
for in step 3.5.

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
    HostName <your-reserved-address>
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
    HostName <your-reserved-address>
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

<!-- TODO-SCREENSHOT: images/ch06-instance-actions.png — the instance action menu showing Stop / Reboot / Terminate options; instance name and OCID blurred -->

**You know this worked when…** you can say out loud which of those three you would use
to save power over winter break (stop), and which you would never click by accident
(terminate).

### Step 6.3 — Log in once a week (this is not optional)

Oracle reclaims **idle** Always Free machines. This is a real published policy, not a
rumor. A student who sets this node up in Week 3 and ignores it until Week 11 may find
it stopped — or gone.

ASK-OPERATOR[Confirm whether Oracle publishes a specific idle threshold (CPU % over
how many days) that we can quote here, or whether we keep this qualitative.]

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
