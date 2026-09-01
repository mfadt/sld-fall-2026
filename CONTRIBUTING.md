# Contributing — the pull request ritual

Everything lands on `main` through a pull request. This is not bureaucracy; it is the
core collaborative method of open source, and practicing it here is part of the
course. The ritual, every time:

1. **Start from fresh `main`**: `git pull` (or sync your fork).
2. **Branch**: `git checkout -b add-my-project-card` — name the branch after the
   change.
3. **Make one change.** A PR should do one thing. Small PRs get reviewed fast; big
   ones rot.
4. **Commit with a real message** — say what and why, not "update". Include your AI
   co-author trailer ([ATTRIBUTION.md](ATTRIBUTION.md)).
5. **Push and open the PR.** The description sells the change in 2–3 sentences: what
   it does, how you verified it.
6. **Respond to review.** Requested changes are the normal case, not a failure —
   push new commits to the same branch and the PR updates itself.
7. **Merge when approved** (squash-merge is fine here). Delete the branch after.

Forks vs branches: if you have write access (all enrolled students do), branching in
this repo is easiest. Week 4 we deliberately use the **fork** workflow instead —
that's how you'll contribute to projects that *don't* know you, which is most of
open source.

Stuck at any git step? Open a **Help request** issue with the exact command you ran
and the exact output — or paste both to your AI assistant first.
