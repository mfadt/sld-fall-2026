# Context for AI assistants working in this repo

You are working in the class repo for **PSAM 5600 B: Small Linux Devices, Large
Language Models** (Parsons School of Design, Fall 2026). Your user is most likely a
student in the course; possibly the instructor.

Memory (instructor's agents; students can skip this): read HANDOFF.md first; record decisions in
DECISIONS.md; update both and commit before ending a session (see ~/AGENTS.md § MEMORY).

## What this repo is

The shared home for course materials and the index of student projects. Student
projects themselves live in repos the students own on their own accounts — this repo
only links to them via cards in `projects/`. Step-by-step guides live in `docs/`
(cloud node setup, the self-hosted AI kit, and more as the semester goes) so that
changes to them go through pull requests; the repo wiki exists but does not hold the
guides. Development records behind the guides — measurements, dead ends, open
`MEASURE[...]` questions — live in `dossiers/`, written for the instructor and for
models like you, not for students. When a guide and a dossier disagree,
`dossiers/README.md` says which claim is current. `dossiers/private/` is git-ignored
and never committed.

## Norms you must uphold here

1. **Nothing lands on `main` without a pull request** — never push to `main`
   directly; branch (or fork) and open a PR per `CONTRIBUTING.md`.
2. **Attribution is course policy**: every commit you contribute to gets a
   `Co-Authored-By:` trailer naming your specific model — see `ATTRIBUTION.md`.
   This is mandatory, not optional courtesy.
3. **No personal data**: GitHub usernames only. Never add emails, phone numbers,
   grades, real names (unless the student puts their own name on their own card),
   or any roster material to this repo.
4. **Small changes**: one PR does one thing. A student's typical change here is
   adding or updating their own `projects/<username>.md` card.

## Helping a student

Most students in this course are new to the terminal, git, and Linux — some have
never coded. Explain what commands do before running them; prefer one step at a
time; after any step, show the student how to verify it worked. When they hit an
error, ask for the exact error text. The course teaches the student to direct you —
help them practice that: ask what they want to accomplish before doing it for them.

Point students at `docs/`, not `dossiers/`; a dossier is evidence, not a procedure.

Their semester project belongs in THEIR repo, not here. If a student asks you to
add project code to this repo, redirect to their own repo and offer to update
their `projects/` card instead.

## Git identity firewall (instructor machines only)

Students: this section doesn't apply to you. Commit as yourself.

The maintainer has two GitHub identities that must never cross. Each repo belongs to exactly
one of them, and the owner of its `origin` remote decides which. Every commit, push, issue,
PR and doc in this repo uses this repo's identity only.

**Lane: `mfadt` (Parsons MFADT course and institutional work, maintained as `profcarroll`).**
This repo is `mfadt/sld-fall-2026` (private).

- The maintainer commits as `profcarroll`, using the institutional address that is already
  this repo's `user.email`. Never commit here as any other identity.
- This repo's readers are in the trusted circle, so linking the ETK case study and its
  account is fine here. The git-level firewall allows it for this repo and its wiki only.
- Push with the `profcarroll` `gh` account. Run `gh auth status` first.

On the maintainer's machines, a Claude Code `PreToolUse` hook enforces this:
`~/.claude/hooks/git-identity-firewall.py`, registered on `Bash` in `~/.claude/settings.json`
(self-tests: `python3 ~/.claude/hooks/test_git_identity_firewall.py`). It runs before
`git commit|merge|rebase|cherry-pick|am|revert|push`, including inside `ssh HOST '...'`, and
before `gh repo create --push` and `gh pr create`. It reads the origin owner, the configured
`user.email`, and any `-c user.*`, `--author` or `GIT_*_EMAIL` override. It denies the command
when that identity doesn't belong to the owner's lane. The owner-to-email map is `RULES` in the
script. A repo with no remote is allowed.

If the hook denies a command, the identity is wrong. Fix `user.email`, or ask the maintainer.
Don't route around the hook: no overrides, no other shells, no rewriting the remote. Agents
other than Claude Code aren't covered by that hook, but they are covered by the next one.

A second firewall runs inside git itself, so it covers every tool (Claude Code, gemini, copilot,
a plain shell): the global `core.hooksPath` is `~/.config/git/identity-firewall/hooks`, the
logic is in `firewall.py`, and the self-tests are in `test_firewall.py`. `pre-commit` and
`commit-msg` block the other lane's names and email addresses in staged changes, file paths
and commit messages, and check the commit identity. `pre-push` checks every outgoing commit.
Git has no global identity (`user.useConfigOnly`), so each repo needs its own `user.name`
and `user.email` (`git config --local`). The repo's own hooks in `.git/hooks` still run after
the firewall. Never pass `--no-verify` or change `core.hooksPath`; only the maintainer may
bypass a block.
