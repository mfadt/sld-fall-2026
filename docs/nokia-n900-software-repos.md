# Installing software on a borrowed Nokia N900 (Maemo 5)

**Nokia Devices Library · PSAM 5600 B, Fall 2026**

The [Nokia Devices Library](https://github.com/mfadt/sld-fall-2026/wiki/Nokia-Devices-Library)
lends out a small fleet of Nokia handhelds. The two **N900** units (and the **N810**
tablet) run a real Debian-based Linux — **Maemo 5** — so you can install packages, open a
root shell, and drive the device from your laptop over SSH. This is the "small Linux
device" the course is named after, in your hand.

The catch: Maemo installs software from **catalogues** (apt repositories), and Nokia
switched off the original servers at `downloads.maemo.nokia.com` years ago. Even the
community's canonical host, `repository.maemo.org`, is unreliable in 2026. So the first
thing you do with a borrowed N900 is point it at an **archival mirror** that still exists.

This guide has two parts:

- **Part 1 — the standard setup** every borrower does: add one working archival catalogue
  through the on-screen menus. No typing in a terminal.
- **Part 2 — the advanced technique**: run your *own* package server on your laptop and
  install from it over the LAN. Useful when the public mirrors are down or slow, when you
  want a curated, offline-repeatable set of packages, or just to understand how apt works
  from the server side.

> **Before you start:** the device must be on the same Wi-Fi as your laptop. On the N900,
> **Settings → Internet connections** joins a network. You do not need a SIM.

---

## Part 1 — Add the archival catalogue (recommended)

Everything here happens in the **Application manager** GUI — no terminal, no typing of
special characters.

1. Open **Application manager**.
2. Tap the **menu title** at the top → **Application catalogues**.
3. Tap **New**, and fill in exactly these fields:

| Field | Value |
|---|---|
| **Catalogue name** | `Maemo Extras (archival)` — any label you like |
| **Web address** | `http://maemo.viniciuspaes.com/extras/` |
| **Distribution** | `fremantle` |
| **Components** | `free non-free` |

4. Tap **Save**. The manager refreshes its catalogues.

**You know this worked when…** you return to the Application manager's list and, under
*Download*, hundreds of applications appear (games, terminals, media tools, developer
utilities). Before this step the list was nearly empty.

> ### ⚠️ The one gotcha: spell `fremantle` correctly
> Maemo 5's codename is **`fremantle`** — F‑R‑E‑M‑A‑N‑T‑L‑E, a **single "e."** It is very
> easy to type `freemantle` (double‑e). If you do, every refresh fails with a **404** and
> no apps appear, because the server has no such folder. If Part 1 shows no apps, check
> this field first.

A few things to expect, all normal for a retired platform:

- The catalogue is plain **HTTP** and **unsigned**. Maemo may note it is "not
  authenticated." That is expected here — nobody is issuing new signatures for a platform
  Nokia abandoned. Only install from mirrors the course points you to.
- `maemo.viniciuspaes.com` is one person's hobby server. **Do not bulk‑mirror or clone
  it** — installing the handful of packages you need is exactly what it is for; hammering
  it gets the whole class throttled.

### If you also need Nokia's *own* (closed) packages

The archival Extras catalogue above covers community applications — which is almost
everything you will want, including a terminal and OpenSSH. If you ever need Nokia's
original operating‑system packages (the closed "SSU," Ovi, and first‑party apps), two
independent mirrors still serve them. Add them the same way, with **Distribution `.` and
Components blank**:

| Catalogue | Web address |
|---|---|
| Nokia Fremantle apps (mirror) | `http://repository.maemo.sbs/d/mirror1/downloads.maemo.nokia.com/fremantle/ssu/apps/` |
| Nokia Fremantle apps (alt) | `https://coderus.openrepos.net/n900mirror/downloads.maemo.nokia.com/fremantle/ssu/apps/` |

### Worked example: open an SSH server so your laptop can reach the N900

Once Part 1 is done, the classic first move is to make the device reachable over SSH:

1. In Application manager, install **`rootsh`** (gives you a root shell) and **`openssh`**
   (client + server).
2. During the OpenSSH install you are prompted to set a **root password** — choose one.
3. Find the device's IP under **Settings → Internet connections**, then from your laptop:
   `ssh root@<the-N900-IP>`.

> **Typing `<` `>` `|` on the hardware keyboard:** they are not printed on any key. Hold
> the blue **↑ (Fn)** key and press **Ctrl** to open the special‑character palette, then
> tap the character you need. You rarely need them if you install through the menus.

> **Connecting from a modern laptop:** the N900's OpenSSH dates to 2009, and today's SSH
> clients refuse its old algorithms by default. If you get *"no matching host key type"*
> or *"error in libcrypto,"* re‑enable the legacy set for that one connection:
> ```
> ssh -o HostKeyAlgorithms=+ssh-rsa \
>     -o KexAlgorithms=+diffie-hellman-group14-sha1 \
>     -o Ciphers=+aes128-cbc root@<the-N900-IP>
> ```
> On Fedora/RHEL you may also need to allow SHA1 for that process (the system crypto
> policy blocks it): prefix the command with a throwaway
> `OPENSSL_CONF` pointing at a config whose `[openssl_init]` sets
> `rh-allow-sha1-signatures = yes`.

---

## Part 2 — Run your own local package server (advanced)

Sometimes Part 1 is not enough: the archival host is down, you are on a network with no
internet, or you want a **fixed, curated** set of packages you can install the same way on
every unit. The fix is to turn your laptop into the repository and serve packages to the
N900 over the LAN. The device installs through the exact same catalogue mechanism — it
just points at your laptop instead of a mirror.

This is a genuinely useful pattern for the course: **your laptop hosts, the small device
consumes.**

### 1. Collect the `.deb` files

While an archival mirror is up, download the packages you want (and their dependencies)
onto your laptop. You can browse `http://maemo.viniciuspaes.com/extras/pool/` to find
them, or copy the `Filename:` paths out of the mirror's
`dists/fremantle/free/binary-armel/Packages.gz`.

### 2. Lay out a minimal repository

apt expects a `pool/` of packages plus a `dists/` tree with an index (`Packages`) and a
summary (`Release`):

```
myrepo/
  pool/fremantle/free/...            <- your .deb files, any subfolders
  dists/fremantle/free/binary-armel/Packages     <- index of the pool
  dists/fremantle/free/binary-armel/Packages.gz  <- gzipped copy
  dists/fremantle/Release            <- lists the two Packages files + checksums
```

If you have Debian tools (`dpkg-scanpackages`, `apt-ftparchive`) this is one command each.
If you don't, the index is just, for every `.deb`: its control fields
(`dpkg-deb -f file.deb`) followed by a `Filename:` (its path under the repo), `Size:`, and
`MD5sum:`/`SHA256:` lines. The `Release` file then lists each `Packages`/`Packages.gz`
with its size and the same checksums.

### 3. Serve it

From the repo's top folder:

```
python3 -m http.server 8000
```

Find your laptop's LAN address (`ip addr` on Linux, `ipconfig getifaddr en0` on macOS) —
say `10.0.0.66`.

### 4. Point the N900 at your laptop

Add a catalogue exactly as in Part 1, but with your laptop as the address:

| Field | Value |
|---|---|
| **Web address** | `http://10.0.0.66:8000/` |
| **Distribution** | `fremantle` |
| **Components** | `free` |

Refresh, then install as usual (from Application manager, or `apt-get install <name>` in a
root terminal).

### Gotchas we actually hit (so you don't have to)

These are the sharp edges of serving a 2009 platform from a 2026 laptop:

- **Unsigned repo warning.** `apt-get update` prints a "not signed / not authenticated"
  line, and `apt-get install` asks *"install without verification [y/N]?"* — answer **`y`**.
  This is expected for a local repo.
- **The N900's `dpkg` only understands gzip.** If you build your own `.deb` on a modern
  machine, `dpkg-deb` compresses it with **xz**, and the device fails with *"contains
  ununderstood data member control.tar.xz, giving up."* Rebuild with
  `dpkg-deb -Zgzip --build …` so both members are `.gz`.
- **No `wget` or `curl` on the device.** Stock Maemo's BusyBox has neither, so you cannot
  pull files from a shell. Deliver everything **through the catalogue** (apt), not through
  ad‑hoc downloads — that is the whole point of running the repo.
- **"Incompatible application package" in the GUI.** The Application manager only *taps to
  install* packages flagged as user applications; system packages (libraries, `openssh-*`)
  are rejected with this message. Install those from a root **terminal** with
  `apt-get install`, which has no such filter.
- **Spelling, again.** The same `fremantle` (single "e") rule applies to your local
  catalogue. A `freemantle` typo produces 404s in your own server's log — a fast way to
  confirm the device is even reaching your laptop (check the `python3 -m http.server`
  output; you will see each request and its status code).

---

## Where this fits in the course

Adding a catalogue, hosting your own repo, and reaching a tiny Linux box over SSH are the
same primitives you use on the cloud node in Week 11 and the self-hosted kit — just at
handheld scale. A borrowed N900 with 256 MB of RAM will not *run* a model, but it is an
excellent Linux client, controller, or interface to one, and a very direct way to practice
directing an assistant through real system setup, one verified step at a time.

*Return the device with your catalogues left in place — the next borrower will thank you.*
