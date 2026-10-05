# First build on a device — starter

**How to use it:** the class guide
[*Your first build on a device*](https://github.com/mfadt/sld-fall-2026/blob/main/docs/first-build-on-a-device.md).
(The link is a full web address because you will copy this folder out of the class repo.)

This folder is what exists *before* you type your first prompt. You copy it out of the
class repo, make it your own git repo on your laptop, and start Claude Code inside it.
Claude Code then writes a tiny script, copies it to your device over SSH, runs it there,
and shows you what the device said.

| File | What it is |
|---|---|
| `CLAUDE.md` | The facts Claude Code reads first: the device is `ssh pi`, files go in `~/first-build/` on the device, run things there and report the real output. |
| `.gitignore` | Files git should never save. |

The script is not here on purpose. Claude Code writes it while you watch.

This is practice, not your semester project. Your project lives in its own repo.
