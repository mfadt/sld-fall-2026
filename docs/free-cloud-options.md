# Free cloud, company by company

**PSAM 5600 B, Fall 2026 · for anyone Oracle turned away, and everyone else too**

> **Status: beta.** Limits below were read off each company's own pages on **2026-09-17**.
> Free tiers change without notice. Before you rely on one, open the linked page and check.
> The instructor has not signed up for each of these; if a step surprises you, open a
> **Help request** issue and say what you saw.

**If Oracle rejected your sign-up, stop fighting it.** Their fraud checks turn away real
students for no reason anyone can see, and their support will not tell you why. You have
not fallen behind. Nothing in this course requires Oracle; it requires *a Linux machine you
can reach*, and there are several free ways to get one.

Every company gives away something different. Nobody else gives away what Oracle does (a
big arm64 machine, forever), so the trick is to take the right free piece from each.

## Start here: what do you need it for?

| I want to… | Use | Card needed? |
|---|---|---|
| **Have a Linux machine I can SSH into, always on** | **Azure for Students** | **No** |
| Have a Linux terminal right now, in a browser tab | GitHub Codespaces | No |
| Compile something for my arm64 device | Azure's free arm64 VM, or **the device itself** | No |
| Put a website or a small API online | Cloudflare Pages / Workers, or GitHub Pages | No |
| Reach my Pi (or a page running on it) from outside my home | Cloudflare quick tunnel, or Tailscale | No |
| Store files on the web | Cloudflare R2 (10 GB) | Yes, never charged under the limit |
| Call an AI model from my code without paying | Cloudflare Workers AI, or GitHub Models | No |
| Run my own model (the [self-hosted AI guide](self-hosted-ai-kit.md)) | Your own Pi 5 for small models; see [Plan C](self-hosted-ai-kit-plan-c.md) | No |

**The short version for a student with no credit card:** Azure for Students for the
always-on machine, Codespaces for a quick terminal, Cloudflare for anything web-facing.
Apply for the [GitHub Student Developer Pack](https://education.github.com/pack) and
Azure for Students today with your `newschool.edu` address; verification can take days.

---

## Microsoft Azure: the no-card Linux machine

**Sign up at [azure.microsoft.com/free/students](https://azure.microsoft.com/en-us/free/students).**
You verify with your school e-mail. **If it asks for a credit card, you are on the wrong
page** (the regular "free account" does ask; the student one does not).

- **What you get:** US$100 of credit for 12 months, renewable each year you are a student,
  plus a set of services that are free for 12 months without touching the credit.
- **The free machine:** 750 hours a month (enough for one machine running all month) of a
  small VM. Pick **B2pts v2**: it is **arm64** (Ampere, the same family as the Oracle node
  and close kin to your Pi), 2 vCPUs, 1 GB of RAM. Choose **Ubuntu 24.04** so the rest of
  the course's guides match your machine.
- **Good for:** everything in the [node setup guide](oracle-ampere-node.md) from Chapter 5
  on: SSH practice, hosting a small web service, a build box for small arm64 programs, a
  place for your AI assistant to work.
- **Not good for:** running a language model (1 GB is far too little) or compiling a whole
  kernel. You can spend the $100 credit on a bigger VM for a few weeks when you need one;
  **stop the VM when you are done**, because a bigger machine eats the credit by the hour.
- **When it runs out:** the subscription is switched off. There is no card, so there is
  nothing to bill.
- You must be 18 or older.

## GitHub: a terminal in a browser tab, and more

You already have the account.

- **Codespaces** is a Linux machine that opens in your browser from any repo: green
  **Code** button → **Codespaces** → **Create**. Free accounts get 60 hours a month on
  the small machine; the Student Pack raises it to 90. It **goes to sleep after 30 minutes
  idle** and it is x86, not arm64, so it is a place to learn the terminal and run scripts,
  not a server and not a build box for your device. When the hours run out it stops; it
  never bills.
- **GitHub Pages** hosts a static website from a repo, free.
- **GitHub Models** and **Copilot** give you hosted AI models; see the README's
  [no-budget section](../README.md#no-budget-for-an-ai-subscription).
- The **Student Pack** also includes a free domain name for a year and the Azure offer
  above. It no longer includes DigitalOcean credit, whatever older tutorials say.

## Cloudflare: everything web-facing, but no Linux machine

Cloudflare does not rent computers. There is no VM and nothing to SSH into. What it gives
away is the stuff *around* a computer, and the free plan is generous. Signing up at
[dash.cloudflare.com](https://dash.cloudflare.com/sign-up) takes an e-mail address.

- **Quick tunnel: your Pi on the internet in one command, no account at all.** Install
  `cloudflared` on the Pi, run `cloudflared tunnel --url http://localhost:3000`, and it
  prints a temporary `https://….trycloudflare.com` address that reaches whatever is
  running on the Pi's port 3000. No router settings, no open ports. It is meant for demos
  and testing: the address changes every time. *This is the fastest way to show the class
  something running on your device.*
- **Pages and Workers: host a website or a small API.** Pages serves a static site from a
  GitHub repo (500 builds a month). Workers runs small pieces of JavaScript or Python on
  Cloudflare's servers: 100,000 requests a day, free. A Worker is *not* a Linux box; it is
  a function that wakes up when someone calls it, with 10 ms of CPU time per call.
- **Workers AI: a hosted model your code can call.** 10,000 "neurons" a day free, which is
  roughly 100,000 words of output from a small Llama model, or four hours of speech
  transcribed by Whisper. A way for a device to use AI with no subscription and no node.
- **Small databases:** KV (1 GB) and D1 (5 GB SQL), free, usable from a Worker.
- **R2: 10 GB of file storage on the web,** with no charge for downloads. This one makes
  you put a payment card on file even though staying under 10 GB costs nothing.
- **A permanent tunnel with a login page in front** (instead of the temporary one) needs a
  domain name added to Cloudflare, and the Zero Trust sign-up asks for a card it does not
  charge. The Student Pack's free domain works. [Plan C](self-hosted-ai-kit-plan-c.md)
  walks through it.

## Google Cloud and AWS: real, but they want a card

Both are legitimate and neither will bill you by surprise, but both require a credit or
debit card to prove you are a person. If a card is what stopped you at Oracle, skip these.

- **Google Cloud** has the only other *forever-free* VM: an **e2-micro** (x86, 1 GB RAM,
  30 GB disk) in a US region (`us-east1`, `us-central1` or `us-west1`). Small, but it never
  expires. New accounts also get $300 of credit for 90 days; when that ends everything
  stops unless you choose to upgrade. Free outbound traffic is only 1 GB a month.
- **AWS** changed in 2025. New accounts get $100 of credit (up to $200) on a "Free plan"
  that lasts six months or until the credit is spent, then the account closes; it cannot
  charge you. The arm64 choice is **t4g.small** (Graviton, 2 GB RAM). Six months covers
  the semester, and that is all it covers.

## Not free, but cheap and arm64

If you decide a few dollars a month is worth it, **Hetzner's CAX11** is an arm64 Ampere
server with 4 GB of RAM for about €6 a month plus tax, billed by the hour, cancel any
time. It needs a card or PayPal and sometimes an ID check. Services you may see
recommended in older tutorials (Fly.io, Railway, Heroku, DigitalOcean) no longer have a
useful free tier.

## Whatever you pick

- **Choose Ubuntu 24.04** where you get a choice, and arm64 where it is offered. The
  course's guides and your assistant's answers will match your machine.
- The [node setup guide](oracle-ampere-node.md)'s chapters on SSH keys, first login,
  `~/.ssh/config` and the weekly habit apply to any of these machines unchanged. Only the
  "create the instance" chapter is Oracle's.
- **Tell your AI assistant what you actually have**: "an Azure B2pts v2, arm64, 1 GB RAM,
  Ubuntu 24.04". It will size its advice to the machine.
- **Your device is a computer too.** A Raspberry Pi 5 compiles its own software, hosts its
  own web page, and runs a small model. A cloud node is a convenience, not a requirement.
- Put what you ended up using on your [project card](../projects/). The next student in
  your position will want to know.
