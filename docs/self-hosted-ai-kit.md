# Run your own AI on your free node

**PSAM 5600 B, Fall 2026 · the Week 11 workshop, usable today**

> **Status: beta.** Every command here was run on the instructor's node. It has not yet
> had the screenshot pass the [node setup guide](oracle-ampere-node.md) got. If a step
> doesn't match your screen, open a **Help request** issue with the exact text.

By the end you will have an open-source language model running on your own node: first in
your terminal, then as a private chat page in your browser, then as something your scripts
and your device can call. It is free, nobody else sees your chats, and no port is opened.

It takes about an hour, most of it waiting for downloads. You need a node you can reach
with `ssh mynode` (the end of the [node setup guide](oracle-ampere-node.md)) and nothing
else.

## The whole guide on one screen

- [ ] **A model in your terminal.** Install Ollama, give it five settings, pull one model.
  *Done when* the model answers a question in your SSH window. → [Part 1](#part-1--a-model-in-your-terminal)
- [ ] **A chat page in your browser.** Copy the kit to the node, install Docker, start the
  chat interface, reach it through an SSH tunnel.
  *Done when* `http://localhost:3000` shows a chat that answers, and sign-ups are off. → [Part 2](#part-2--a-chat-page-in-your-browser)
- [ ] **A model your code can call.** Run a ten-line script against the node.
  *Done when* `client.py` prints an answer on your laptop. → [Part 3](#part-3--call-it-from-code)
- [ ] *(Optional)* **A public address.** Only if you want it on your phone or want to
  share it. → [Part 4](#part-4-optional--put-it-on-the-internet)

**With your AI assistant.** Paste this first, then paste each command below and ask what
it does before you run it:

> My cloud node is Ubuntu 24.04 on arm64 with 4 CPUs, 24 GB of RAM, no GPU. I reach it
> with `ssh mynode`. I'm following a class guide to run a language model on it with
> Ollama and put the Open WebUI chat interface in front of it. I'll paste one command at a
> time. Tell me what it does before I run it, and how to check it worked after. I'm new
> to Linux.

Two windows are used throughout. The **node window** is a terminal where you have run
`ssh mynode`; its prompt starts `ubuntu@`. The **laptop window** is a plain terminal on
your own machine. Every command block says which one. Check the prompt before you paste.

---

## Part 1 — A model in your terminal

**1. Install Ollama**, the program that downloads and runs models. Download the installer,
look at it, then run it. **Node window:**

```bash
curl -fsSL https://ollama.com/install.sh -o install-ollama.sh
less install-ollama.sh
sh install-ollama.sh
```

`less` shows you the script; press `q` to leave. You are not expected to follow all of
it. Paste it to your assistant and ask what it changes on your machine.

*You know this worked when…* `ollama --version` prints a version number.

**2. Give it five settings.** Paste the whole block at once. **Node window:**

```bash
sudo mkdir -p /etc/systemd/system/ollama.service.d
sudo tee /etc/systemd/system/ollama.service.d/override.conf >/dev/null <<'EOF'
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_KEEP_ALIVE=30m"
Environment="OLLAMA_CONTEXT_LENGTH=8192"
EOF
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

In order: listen only to this machine (Ollama has no password, so it must never face the
internet), answer one request at a time, keep one model in memory, keep it loaded for half
an hour after the last question, and give it room for a long conversation. Without the
last line, long answers stop in the middle of a sentence.

*You know this worked when…* `systemctl cat ollama --no-pager | grep CONTEXT` prints the
last line of the block.

**3. Pull a model and talk to it.** **Node window:**

```bash
ollama pull qwen3.5:4b
ollama run qwen3.5:4b
```

The pull is 3.4 GB and takes well under a minute. At the `>>>` prompt, first type
`/set nothink` and press Enter. This model can reason silently before it answers, which
on a machine with no GPU means a minute of nothing. Then ask it something. `/bye` leaves.

*You know this worked when…* a model answers you, at about reading speed, from your own
machine in a data center. `ollama list` shows one row.

---

## Part 2 — A chat page in your browser

**4. Copy the kit to the node.** The kit is a folder in the class repo. The class repo is
private, so the node cannot download it; your laptop hands it over. **Laptop window**,
from inside your clone of the class repo:

```bash
git switch main
git pull
scp -r examples/week11-self-hosted-ai mynode:~/
```

*You know this worked when…* in the **node window**, `ls ~/week11-self-hosted-ai` lists
`docker-compose.yml`.

**5. Install Docker**, which runs the chat interface in a container. **Node window:**

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo docker ps
```

*You know this worked when…* `sudo docker ps` prints a header row and nothing under it.

**6. Start the chat interface.** The first line pulls a small model the interface uses to
read documents you attach. The last line downloads about 6.5 GB, so it is a wait of a few
minutes, not a hang. **Node window:**

```bash
ollama pull nomic-embed-text
cd ~/week11-self-hosted-ai
sudo docker compose up -d open-webui
```

Give it two minutes after it finishes, then:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000
```

*You know this worked when…* it prints `200`. If it prints `000`, wait thirty seconds and
try again.

**7. Open a tunnel to it.** **Laptop window:**

```bash
ssh -N -L 3000:127.0.0.1:3000 mynode
```

The window goes quiet and shows no prompt. **It looks like it hung. It did not.** That is
the tunnel, working. Leave this window alone; Ctrl-C in it closes the tunnel, which you do
when you are finished for the day. Now open `http://localhost:3000` in your laptop's
browser.

*You know this worked when…* the page shows Open WebUI's welcome screen.

**8. Make your account, then lock the door behind you.** Create the account the page asks
for. The first account becomes the administrator, and the e-mail address only has to look
like one; nothing is sent. Then three settings, all reached by clicking your name at the
bottom left → **Admin Panel** → **Settings**:

1. **Admin → Authentication → New Sign ups: off → Save.** Nobody else can make an account.
2. **Models →** click `qwen3.5:4b` **→ Advanced Params → Show →** click the value beside
   **think (Ollama)** until it reads **Off → Save & Update.** Same reason as `/set nothink`.
3. **Interface →** turn off **Title Generation**, **Tags Generation** and **Follow Up
   Generation → Save.** Otherwise the model spends minutes after every answer naming and
   tagging your chat, and your next question waits behind that.

Open WebUI rearranges its settings between releases. If one of these is not where this
says, search the admin settings for "sign", "think" or "title".

**9. Use it.** Start a **New Chat**, confirm `qwen3.5:4b` is selected at the top, and ask
something. Then click **+** in the message box, attach a PDF, and ask a question about it.

*You know this worked when…* the answer starts within a few seconds, with no *Thinking…*
box above it.

**You can stop here.** This is a private AI with a web page and no open ports, and it is a
fine place to stay for the whole semester.

---

## Part 3 — Call it from code

Ollama speaks the same API dialect most AI tools use, so anything that can talk to
"an OpenAI-compatible endpoint" can talk to your node. The kit has a ten-line example.

**10. Tunnel the model's port, then ask.** **Laptop window** (a new one; leave the first
tunnel alone):

```bash
ssh -N -L 11434:127.0.0.1:11434 mynode
```

Then, in **another laptop window**, from inside your clone of the class repo:

```bash
python3 examples/week11-self-hosted-ai/client.py "Explain what a firewall is in two sentences."
```

*You know this worked when…* it prints two sentences. The script is short enough to read;
it is the starting point for your own.

The same two commands work on a Raspberry Pi: open the tunnel from the Pi, run the script
on the Pi, and your small device is asking your big node a question. Always through a
tunnel. Port `11434` is never opened to the internet.

---

## Part 4 (optional) — Put it on the internet

Skip this unless you want the chat on your phone or want to share it with someone. After
this part your login page is public: anyone can find it, and robots will knock on it within
hours. With sign-ups off (step 8) a stranger meets a login page and stops there. Use a
real password.

**11. Back up first.** Oracle console → menu → **Storage → Block Storage → Boot Volumes** →
click your volume's name → **Backups** tab → **Create boot volume backup**, named
`before-public`.

*You know this worked when…* the backup's row reads **Available**. Wait for it.

**12. Make your address.** Take your node's reserved IP, replace every dot with a dash, and
add `.sslip.io`: `203.0.113.7` becomes `203-0-113-7.sslip.io`. Close the port-3000 tunnel
from step 7 with Ctrl-C. Then, **node window**:

```bash
cd ~/week11-self-hosted-ai
cp .env.example .env
nano .env
```

Type your address after `SITE_ADDRESS=`, with no spaces and no `https://`. Save with
**Ctrl-O**, **Enter**, then leave with **Ctrl-X**.

*You know this worked when…* `grep SITE_ADDRESS .env` prints your address. That file is
your IP address with dashes in it: blur it in any screenshot.

**13. Open door one, in the Oracle console.** Menu → **Networking → Virtual cloud
networks** → your VCN → the default **security list** → **Add Ingress Rules**. Source CIDR
`0.0.0.0/0`, IP protocol TCP, destination port `443`. Click **+ Another Ingress Rule** and
do the same with port `80`. Save.

*You know this worked when…* the rules table has new rows for `443` and `80`.

**14. Open door two, on the node.** **Node window:**

```bash
sudo iptables -I INPUT 5 -p tcp --dport 443 -j ACCEPT
sudo iptables -I INPUT 5 -p tcp --dport 80 -j ACCEPT
sudo apt install -y iptables-persistent
sudo netfilter-persistent save
```

The install shows a blue dialog twice; choose **Yes** both times.

*You know this worked when…* `sudo iptables -L INPUT -n --line-numbers` shows `dpt:80` and
`dpt:443` above the `REJECT` line.

**15. Start the front door.** **Node window:**

```bash
sudo docker compose up -d
sudo docker compose logs -f caddy
```

*You know this worked when…* a log line says **certificate obtained successfully**,
usually within a minute. Ctrl-C stops the log, not the server.

**16. Prove it from outside.** On your phone, on cellular rather than Wi-Fi, open
`https://` followed by your address.

*You know this worked when…* the page loads with a padlock, shows a login page, and offers
no way to sign up.

**To close it again:** `sudo docker compose stop caddy` takes the site off the air within a
second, and the tunnel from step 7 works as before. `sudo docker compose start caddy` puts
it back.

---

## Living with it

**Which model.** Start with the 4B and stay there until you have a reason to move.

| Model | What it's like on your node |
|---|---|
| `qwen3.5:4b` | Reading-speed chat. The everyday choice. |
| `qwen3.5:9b` | Better answers at about half the speed. Drafts and code review. |
| `qwen3-coder:30b-a3b-q4_K_M` | The best answers on the machine, and quick on short questions. Takes four minutes to load and 19 GB of your 24. Keep prompts short. |

`ollama pull <name>` fetches one and it appears in the chat page's picker. Only one stays
in memory at a time, so switching models means waiting for a load. **On a 2 OCPU / 12 GB
node,** the first two fit and the third does not.

**Long prompts are slow; long answers are not.** Your node reads far slower than a paid
model does. A big PDF or a whole source file can mean two minutes before the first word.
That is the machine, not a fault.

**Sharing the node with your other work.** A loaded model holds memory. Before a big
compile: `ollama stop qwen3.5:4b`, and `sudo docker compose stop open-webui` from the kit
folder. `sudo docker compose start open-webui` brings the page back with every chat intact.

**Disk.** `ollama list` shows what each model takes and `ollama rm <name>` gives it back.

**The weekly login** from the node guide now has something to check: `ollama ps`,
`sudo docker compose ps`, `df -h /`. A node that gets used does not get reclaimed.

**Attribution.** Work you do with this model is co-authored like any other:
`Co-Authored-By: Qwen3.5 4B (self-hosted) <noreply@localhost>`. See
[ATTRIBUTION.md](../ATTRIBUTION.md).

## When it goes wrong

- **An answer stops in the middle of a sentence.** The context setting did not take. Run
  `ollama ps` while the model is loaded: the `CONTEXT` column should read `8192`. If it
  reads `4096`, redo step 2.
- **Nothing happens for a minute, then an answer.** Thinking is on. Step 8, setting 2; or
  `/set nothink` in the terminal.
- **The CPU stays busy long after the answer finished.** The interface is generating
  titles and tags. Step 8, setting 3.
- **The tunnel says `Address already in use`.** Something on your laptop already has that
  port. Use `-L 3001:127.0.0.1:3000` and open `localhost:3001`.
- **`scp` says `No such file or directory`.** You are not inside your clone of the class
  repo, or the clone is a fork that has not been synced. On GitHub: your fork → **Sync
  fork** → **Update branch**, then `git pull` again.
- **Step 6 keeps printing `000`.** `sudo docker compose logs --tail 20 open-webui` shows
  what it is doing. Paste that to your assistant.
- **Step 15 repeats errors about a rate limit.** The shared `sslip.io` domain has used up
  its weekly certificates. `nano Caddyfile`, remove the `#` before `tls internal`, save,
  and `sudo docker compose restart caddy`. It works; each browser warns once.
- **Anything else.** A **Help request** issue with the command you ran and the exact
  output. Text, not screenshots.

## Where this came from

Every setting and number above was measured on the instructor's node. The full record,
with the benchmark tables, the dead ends and the reasons behind each choice, is
[`dossiers/self-hosted-ai-kit.md`](../dossiers/self-hosted-ai-kit.md). Read it when you
want to know *why*; you do not need it to get this working.

Next: [*Coding with the model on your free node*](coding-on-your-node.md). No Oracle
account? [Plan C](self-hosted-ai-kit-plan-c.md) does this without one.
