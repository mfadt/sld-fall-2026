# Plan C — the no-Oracle kit: GitHub Education, your own device, and an €8 server

**Week 11 preparation, third path · PSAM 5600 B, Fall 2026**

<!--
STATUS: PLAN, not yet a guide. Third of three: Plan A is the free Oracle node as built
(dossiers/self-hosted-ai-kit.md); Plan B spends Oracle's trial credit
(docs/self-hosted-ai-kit-plan-b.md); this plan uses no Oracle at all.

Same conventions: MEASURE[...] marks a number the hardware or the console must supply.
Offer terms below are as reported in 2026-08/09 from secondary sources — the pack page
itself (education.github.com/pack) was unreachable from the session that drafted this.
Re-read the pack page on the day the guide is written; offers leave the pack without
notice (§1 has the proof).
-->

## Why a third plan

The syllabus already promises a budget path: *"found hardware plus a self-hosted model
on a free cloud node."* Plans A and B put the model on Oracle. Both now carry the same
two risks: the free allowance may have been halved (Plan A §7), and any credit-funded
size runs out on a clock that started at signup (Plan B). A student who cannot get an
Oracle Ampere instance at all — out of capacity for a week, card refused, account stuck
in verification — has no plan.

Every student, though, has a **newschool.edu** address, which qualifies them for
**GitHub Education** and its **Student Developer Pack**. The Week 2 homework already
sends them to GitHub. So the question is:

> **Can the pack, the student's own device, and free or nearly-free services outside
> Oracle assemble a self-hosted AI kit that is at least as good as Plan A — and what does
> each piece cost when the free part ends?**

The short answer this plan defends: **yes, and it is more honest about where a model
belongs.** The pack supplies what Oracle never could — a free AI coding assistant and a
free model API. The model itself goes where it is free forever: on the Raspberry Pi the
student already bought for the course, which benchmarks within sight of the free Oracle
node. A free tunnel gives that Pi a real HTTPS name with no open ports. And if a student
wants an always-on cloud node, the cheapest arm64 server on the market costs less than a
lunch per month, runs the *same* Ampere processor as Oracle's, and the Plan A guide
applies to it nearly verbatim.

## 1. What GitHub Education actually gives a student (2026-09)

Claim these on day one, in this order. The pack's application needs the school email,
a photo of the student ID or enrollment proof, two-factor authentication on the account,
and a few days of waiting — chapter 1's *"do this the day you read it"* applies.

| Benefit | What it is | Why this course cares | Status / caveat |
|---|---|---|---|
| **GitHub Pro** | Private repos with all features, **180 Codespaces core-hours and 20 GB storage a month**, 3,000 Actions minutes | Codespaces is a free cloud computer that exists only while you use it (§4c); Actions runs tests for Week 9 | Solid; part of the pack itself |
| **GitHub Copilot Student** | Unlimited code completions plus **200 AI credits a month** (1 credit = US$0.01) for chat and agent work, auto model selection | **This is the paid assistant the Week 3 guide said no student needs to buy.** It works in VS Code and in the terminal, on the node or the Pi, and its transcripts satisfy the attribution policy | New sign-ups were **paused April 2026** and **reopened 2026-06-17**. MEASURE[copilot-student-open]: confirm the week the class applies. 200 credits is a small monthly budget for agentic work; completions are unlimited |
| **GitHub Models** | A free, rate-limited API to 45+ hosted models (OpenAI, Meta, Mistral, DeepSeek, Cohere…) with an OpenAI-compatible endpoint; a paid tier beyond the limits | **The API for Week 12.** Agents, MCP tools, and any script that needs a strong model for a few dozen calls a day, with no key to buy. Not self-hosted, and that contrast is itself Week 11 material | Roughly 50 requests a day on the large models, 150 on the small ones, 8K tokens in / 4K out per request; limits scale with the Copilot plan. MEASURE[models-limits] |
| **Azure for Students** | **US$100 credit for 12 months, no credit card, renewable each year you are a student**, plus a set of free services | The only no-card cloud in the pack. arm64 Ampere Altra VMs exist (the Bpsv2 series). A small always-on server, or the §4b node | **Default quota is 3 vCPUs and no GPU family at all**; quota increases on student subscriptions are routinely refused. MEASURE[azure-quota], MEASURE[azure-free-vm-hours] (whether the 750 free monthly hours of the 1 GB arm64 B2pts_v2 apply to the student offer) |
| **A domain, one year** | Namecheap **.me** with SSL, or Name.com, or **.TECH**, or one of ~25 other extensions via partner registrars | The front door's real name (§3). Replaces Plan A's `sslip.io` trick and its redaction problem: a name like `<handle>.me` reveals nothing | Year two costs ~US$10–20 at renewal; that is the whole "cost after the free part" for this piece |
| **JetBrains, Termius, GitKraken, MongoDB Atlas, DataCamp, Educative…** | Editors, an SSH client, a git GUI, a hosted database, courses | Termius is a good SSH client for the Week 3 guide's phone-and-laptop life; the rest are nice-to-have | Rotating; check the pack page |
| ~~DigitalOcean US$200~~ | *Was* the pack's best cloud credit | — | **Gone.** DigitalOcean left the pack; every credit, new or already redeemed, expired **2026-08-01**. Students who built on it lost it mid-year. That is the lesson of this whole table: **claim what you need, and never plan a semester on a credit** |
| Heroku | Historically ~two years of credit for small dynos | Too small for a model (≤ 1 GB); fine for a sensor web page | MEASURE[heroku-status] |

Two things the pack does **not** give: a GPU (no partner does, and Azure for Students
blocks GPU families), and a card-free arm64 server big enough for a 4B model (Azure's 3
vCPU quota caps you at a 4 GB machine). Those two gaps are why §4 and §5 look outside
the pack.

## 2. The kit

Five layers. A student can stop after any of them and have something that works.

```
  Layer 5 — a free GPU, for one afternoon        Kaggle (30 GPU-h/week) · Colab free      x86 + T4/P100
  Layer 4 — an always-on cloud node (optional)   Hetzner CAX21 €8/mo (arm64, Ampere Altra) · Azure $100/yr · Codespaces 45 h/mo
  Layer 3 — the front door                       Cloudflare Tunnel + Access (free, 50 users) + the pack domain     zero open ports
  Layer 2 — the model, self-hosted for real      Ollama on the Raspberry Pi (or the laptop)                        arm64, $0
  Layer 1 — the assistant and the API            Copilot Student · GitHub Models                                   from the pack
```

Compared with Plan A, the front door and the assistant get *better* (a real domain, a
login gate, a free coding model); the model server gets *smaller* (a Pi 5 instead of a
4-core Altra) unless the student pays €8 a month, at which point it gets *bigger*. And
the architecture lesson survives: Pi, Hetzner CAX, and Azure Bpsv2 are all arm64.

## 3. Layer by layer

### Layer 1 — Claim the pack (day one)

Apply at GitHub Education with the newschool.edu address; enable 2FA first (the
application checks it); upload the enrollment proof; wait. Then, in the pack dashboard:
claim **Copilot Student**, generate a **GitHub Models** token (a fine-grained personal
access token with the `models:read` permission), claim the **domain**, and activate
**Azure for Students** (no card asked; if a card is asked, you are on the wrong offer
page — stop).

- **You know this worked when…** Copilot answers a question inside VS Code; the
  `client.py` from the Plan A kit, pointed at GitHub Models with the token, prints a
  reply from a hosted model; the domain shows in the registrar's dashboard; the Azure
  portal shows a **Azure for Students** subscription with US$100 remaining.
- MEASURE[pack-days]: application-to-approval time for a newschool.edu address, so the
  Week 2 homework can say when to start.

### Layer 2 — Self-host on the device (the actual thesis of the course)

The Pi 5 is an arm64 computer with 8 or 16 GB of memory. Published runs put a 4B model
at Q4 around **8–11 tokens/s** and a 1B model around **18–22 tokens/s** on a Pi 5 — the
same *class* of numbers Plan A expects from the free Oracle node. The Plan A guide's
phase 1 and 2 apply unchanged: install Ollama, `ollama run qwen3.5:4b --verbose`, then
`bench.py`. The results table gets a **Pi 5** column beside the node's.

What changes: the Pi has no reserved IP, sits behind home NAT, and has a microSD or NVMe
for disk — an NVMe HAT is the one upgrade that matters, because model loads from microSD
are slow and wear it. A 16 GB Pi runs the 8B class at 2–4 tokens/s (patient) and fits
the 14B class as a stunt; the 30B-A3B does not fit. MEASURE[pi-ladder]: the same ladder
as Plan A §4, rungs 1–3, on whatever Pi variants the class owns. A laptop, especially an
Apple Silicon one, is faster than any of these and is a legitimate self-host for a
student whose device is too small.

- **You know this worked when…** the Pi answers a question in its own terminal, with
  a statistics block, and `free -h` on the Pi shows the model fitting with room to spare.
- The teaching point: **the "large language model" of the course title runs on the
  "small Linux device" of the course title, with no cloud in between.** Everything above
  this layer is about *reaching* it, not *running* it.

### Layer 3 — A front door with no open ports

Cloudflare Tunnel is free for everyone as of mid-2026, and Cloudflare Access is free for
up to 50 users. Together with the pack domain (moved onto Cloudflare's free DNS), the Pi
at home gets `https://ai.<your-domain>` with a real certificate and a login screen —
and **not one port is opened on the home router, nor on the Pi.** The daemon on the Pi
dials *out* to Cloudflare; visitors come in through Cloudflare.

On the Pi: Docker, the Plan A compose file's `open-webui` service (Caddy is not needed;
the tunnel terminates TLS), and `cloudflared` as a third service pointed at
`http://127.0.0.1:3000`. In Cloudflare: one tunnel, one public hostname, one Access
policy (*allow emails ending in newschool.edu*, or a one-time-PIN list of classmates).

- **You know this worked when…** a classmate on cellular opens the address, is asked
  by Cloudflare for a login, then sees Open WebUI; and `sudo ss -ltnp` on the Pi shows
  Open WebUI listening only on localhost.
- MEASURE[tunnel-minutes]: zero to a working hostname, for the guide's time estimate.
  MEASURE[webui-on-pi]: Open WebUI's memory beside a 4B model on an 8 GB Pi (expect
  ≈ 1 GB + 3 GB; fits, with the embedding model offloaded to Ollama as in Plan A).
- Alternative with no domain at all: **Tailscale** (free, 3 users), which is also the
  cleanest way for the *laptop* to reach the Pi's API from anywhere. Both can coexist.
- The Pi must stay on and on wifi. A student who moves between dorm and studio should
  know the tunnel reconnects on its own, and that "my site is down" usually means the Pi
  is unplugged.

### Layer 4 — An always-on cloud node, if wanted, three ways

None of these is required. Each is here because a student may want a machine that does
not live in a dorm room, and the plan should price that honestly.

**4a — Hetzner CAX (recommended if paying anything).** Hetzner's CAX series are arm64
cloud servers on **Ampere Altra — the same Neoverse N1 cores as Oracle's A1**, at the
lowest prices in the industry after their April 2026 increase:

| Plan | Cores / RAM / disk | Price (EUR, monthly, plus ≈ €0.50 for an IPv4) | What it runs | Plan A rung |
|---|---|---|---|---|
| CAX11 | 2 / 4 GB / 40 GB | ≈ €3.99 | 1B–2B models; a front door | 1 |
| **CAX21** | 4 / 8 GB / 80 GB | **≈ €7.99** | **the 4B daily driver, same cores and count as the free Oracle node, a third of the RAM** | 1–2 |
| CAX31 | 8 / 16 GB / 160 GB | ≈ €15.99 | 8B comfortably, 14B at Q4; roughly Plan A's node with twice the cores and two-thirds the memory | 1–4 |
| CAX41 | 16 / 32 GB / 320 GB | ≈ €31.49 | the 30B-A3B mixture-of-experts, at speed | 1–5 |

Ubuntu 24.04 arm64, SSH keys at creation, a cloud firewall (door 1) and the host firewall
(door 2), a static IPv4 — **the Plan A guide applies almost line for line**, which is the
strongest argument for this option: nothing the student learned on Oracle is wasted.
Caveats: a payment method and a government-ID verification at signup, which Hetzner
sometimes refuses; the arm64 plans are in **German and Finnish data centers only**, so
≈ 90 ms from New York, which is unnoticeable for SSH and chat; prices are in euros.
MEASURE[hetzner-signup], MEASURE[cax21-tok-s] (expect Plan A's rung 1–2 numbers).

**4b — Azure for Students.** The no-card option. Within the 3 vCPU default quota the
useful machine is a **B2pls_v2** (2 arm64 vCPU, 4 GB) — enough for the 1B–2B rungs, or
for the front door if the Pi is the model host. At roughly US$0.03 an hour, the US$100
credit covers about four and a half months always-on, or the whole year at a few hours
a day. The 1 GB **B2pts_v2** may be free for 750 hours a month under the student offer
(MEASURE[azure-free-vm-hours]); it cannot run a model but it can run `cloudflared` or
Caddy. Ask for a quota increase to 4–8 vCPUs early; expect it to be refused.
MEASURE[azure-quota].

**4c — GitHub Codespaces.** The pack's 180 core-hours a month buy **≈ 45 hours of a
4-core, 16 GB machine** — the largest a Pro account can start. It is x86, it stops after
30 minutes idle, and its disk is 20 GB shared across codespaces, so a 4B model and Ollama
fit and a ladder does not. But it is *free*, it is one click from the class repo, and its
port forwarding gives a private HTTPS URL with no tunnel at all. Think of it as a node
that exists only while you are looking at it: right for Week 11's *first hour*, wrong
for anything that must be up when you are not. A `devcontainer.json` in the kit folder
that installs Ollama and pulls the 4B model on creation makes this a two-minute demo for
the whole class at once. MEASURE[codespaces-tok-s].

### Layer 5 — A free GPU for the side-by-side (one afternoon, no bill)

**Kaggle** gives 30 GPU-hours a week (a T4 ×2 or a P100, 9-hour sessions) and **Colab**
gives a T4 on a variable weekly allowance with 12-hour sessions. Neither can *host* a
model — sessions end, disks vanish — but either can run Ollama or llama.cpp for an
afternoon, load the 30B-A3B model that no free CPU box can carry, and produce the same
`--verbose` statistics block as the Pi, next to it. That is Plan B's Track 2 headline
screenshot, for free, with the honest caveat printed under it: *this machine will not
exist tomorrow.* Also the place for Week 12's modality experiments (speech, images)
before anyone decides whether they are worth a GPU-hour. Kaggle requires phone
verification for GPU sessions. MEASURE[kaggle-30b-tok-s].

## 4. What it costs, honestly

`python3 cost.py planc` prints this from the same calculator as Plans A and B.

| Piece | Free part | After the free part | arm64? |
|---|---|---|---|
| Copilot Student | free while a student | Copilot Pro is ≈ US$10/month; or Copilot Free's smaller allowance | — |
| GitHub Models | rate-limited free tier, indefinitely | paid per token beyond the limits, if ever | — |
| Model on the Pi | the Pi the student already owns | ≈ US$1/month of electricity at ~6 W; an NVMe HAT once, ≈ US$15–30 | yes |
| Cloudflare Tunnel + Access | free (≤ 50 users) | free | — |
| Domain | year one | ≈ US$10–20/year | — |
| Hetzner CAX21 | none | ≈ €8.50/month, cancel any hour | yes |
| Azure B2pls_v2 | ≈ 4.5 months always-on from the US$100, renewed yearly | ≈ US$22/month | yes |
| Codespaces 4-core | 45 hours/month | US$0.36/hour beyond, or stop | no |
| Kaggle / Colab GPU | 30 h/week / variable | Colab Pro ≈ US$10/month, if wanted | no |

So the **fully free** Plan C — pack assistant, pack API, model on the Pi, free tunnel,
free domain, free GPU afternoons — costs **US$0 this year and about US$1–2 a month plus
a domain renewal next year.** Adding an always-on arm64 node costs **€8–16 a month with
no credit clock, no reclamation policy, and no capacity lottery.** Put beside Plan B's
day-25 numbers — US$28/month to keep the Oracle node at 4/24 if the free tier is 2/12
now — a €8 Hetzner CAX21 with the same four Altra cores is the better deal, and a €16
CAX31 is a better *machine* than the free node ever was. That comparison is the
finding this plan exists to make legible to students.

## 5. Hypotheses to confirm or kill

1. **The Pi 5 is a credible Plan A.** A 16 GB Pi 5 with NVMe runs the 4B class within
   ~30 % of the free Oracle node's speed. If true, the Week 11 guide should open on the
   device, not on any cloud.
2. **The free front door is better than Plan A's.** Tunnel + Access + a real domain takes
   under an hour, opens no ports, and needs no `sslip.io` redaction rule.
3. **Copilot Student plus GitHub Models covers the "no paid assistant" student
   completely** for coursework — completions, chat, agent mode within 200 credits, and
   an API for Week 12 — and the transcript record it leaves satisfies ATTRIBUTION.md.
4. **Hetzner CAX21 ≈ the free Oracle node minus 16 GB, for €8**, and the Plan A guide
   needs only a "Hetzner variant" box, not a rewrite.
5. **Azure for Students is a front-door host, not a model host**, because of the quota,
   unless MEASURE[azure-quota] surprises us.
6. **Nobody should build on a pack credit.** DigitalOcean's exit is the case study for
   the tech-policy strand of the course: free tiers are marketing budgets, and they end.

## 6. Risks and how the plan absorbs them

| Risk | Handling |
|---|---|
| Pack application takes a week, or is refused (name mismatch, missing 2FA) | Start in Week 2, with the GitHub homework; the guide says what proof to upload |
| Copilot Student sign-ups pause again | Copilot Free still exists; GitHub Models is unaffected; the Pi model is the fallback assistant, slowly |
| An offer leaves the pack mid-semester | Every layer has a no-pack fallback (Cloudflare, Tailscale, the Pi, Kaggle are not pack offers at all) |
| Student's Pi is 4 GB or 8 GB | 4 GB: rung 1 only, and the laptop becomes the host. 8 GB: rung 2 fits with the UI offloaded to a laptop or a CAX11 |
| Home network blocks or sleeps | The tunnel dials out, so most networks work; a Pi on Ethernet and a UPS-free wall plug is the fix, not a setting |
| Hetzner refuses the account | Azure B2pls_v2 for a small node; Codespaces for demos; the Pi for the model |
| Codespaces hours run out | Stop codespaces when done (they idle-stop at 30 min); 45 hours is a semester of demos, not a server |
| Kaggle/Colab session dies mid-benchmark | Benchmarks are 20 minutes; save the statistics block as you go |

## 7. What lands in the repo afterward

- **`docs/self-hosted-ai.md`** (the Week 11 guide) gets a **Part 0: on the device** —
  Plan A's phases 1–2 run on the Pi — before any cloud chapter, and a **front door**
  chapter with the tunnel as the main path and Plan A's Caddy + `sslip.io` as the
  "if you have a public node" variant.
- A **Week 2 addendum**: apply for GitHub Education, and the pack checklist in §3
  Layer 1.
- `examples/week11-self-hosted-ai/`: a `cloudflared` service and a `.devcontainer/` for
  Codespaces added to the kit; `cost.py planc`; `client.py --host` documented for GitHub
  Models.
- `docs/shot-list.md`: rows for the pack dashboard (account name and email blurred),
  the Cloudflare tunnel and Access pages (domain visible is fine — that is the point of
  having one that reveals nothing), `nvidia-smi` on Kaggle, and the Pi's statistics block
  beside the node's.
- A one-page **"three plans, one table"** for the Week 11 lecture: A, B, C by cost per
  month, tokens per second on the 4B model, arm64 or not, and what ends when.

---

*Every layer in this plan ends with something you can see, and the first one you can hold
in your hand. That was the syllabus all along.*
