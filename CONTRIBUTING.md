# Contributing — the pull request ritual, and the git you need for it

Everything lands on `main` through a pull request. This is not bureaucracy; it is the
core collaborative method of open source, and practicing it here is part of the
course. This page is two things: the **ritual** (the seven steps, every time) and a
**reference** for the handful of git commands the ritual uses. You do not need to know
git to start. You need to know these.

## The picture

Git keeps your work in three places, and every command below moves things between
them:

```
 your files          the staging area          the history
 (what you edit) --add-->  (what goes in     --commit-->  (a saved snapshot,
                            the next commit)                with a message)
                                                                |
                                                              push
                                                                v
                                                   GitHub (where the PR happens)
```

A **repository** ("repo") is a folder whose history git tracks. A **commit** is one
saved snapshot with a message. A **branch** is a named line of commits; `main` is the
one everybody shares, and you never work on it directly. A **pull request** (PR) asks
for your branch to be merged into `main`, and shows the difference for review.

## The ritual — seven steps, every time

Run these in your terminal, inside your copy of this repo. (Don't have a copy yet?
See *Getting a copy* below, then come back.)

**1. Start from fresh `main`.**

```bash
git switch main
git pull
```

*You know this worked when…* `git pull` prints either `Already up to date.` or a list
of files that changed. Either is fine.

**2. Make a branch, named after the change.**

```bash
git switch -c add-my-project-card
```

`-c` means *create*. Lowercase words joined by hyphens; say what the change does.

*You know this worked when…* `git status` starts with `On branch add-my-project-card`.

**3. Make one change.** Edit files with whatever editor you like. One PR does one
thing: a new card, a fixed typo, one guide correction. Small PRs get reviewed fast;
big ones rot.

**4. Look at what you did, then stage it.**

```bash
git status
git diff
git add projects/yourusername.md projects/README.md
```

`git status` lists what changed; `git diff` shows the actual lines. `git add` names the
files that should go in the commit. (`git add .` adds everything changed, which is fine
when *everything changed* is exactly your one change. Check `git status` first.)

*You know this worked when…* `git status` shows your files under **Changes to be
committed**, in green.

**5. Commit, with a real message and your co-author trailer.**

```bash
git commit -m "Add project card for @yourusername" -m "Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

The first `-m` is the title: what and why, in one line, not "update". The second `-m`
is the trailer naming the model that helped — required by
[ATTRIBUTION.md](ATTRIBUTION.md). Name the model you actually used. Work you did
entirely by hand needs no trailer.

*You know this worked when…* `git log --oneline -1` prints your message.

**6. Push, and open the PR.**

```bash
git push -u origin add-my-project-card
```

`-u origin <branch>` is needed the first time you push a new branch; after that, plain
`git push` works. The output ends with a link that says **Create a pull request** —
open it in your browser. Write 2–3 sentences: what the PR does and how you checked it.
The template asks you exactly that.

*You know this worked when…* the PR page exists and shows your one change under
**Files changed**.

**7. Respond to review, then merge.** Requested changes are the normal case, not a
failure. Make the edits on the same branch, then repeat steps 4–6 (plain `git push`
this time). The PR updates itself. When it is approved, click **Merge** (squash-merge
is fine here), then **Delete branch**. On your laptop:

```bash
git switch main
git pull
git branch -d add-my-project-card
```

*You know this worked when…* `git log --oneline -3` on `main` shows your change, and
`git branch` no longer lists the old branch.

## Getting a copy

Once, per laptop:

```bash
git clone https://github.com/mfadt/sld-fall-2026.git
cd sld-fall-2026
```

`clone` downloads the repo and its whole history into a new folder. `cd` steps into it;
every command on this page runs from inside that folder. If you set up an SSH key for
GitHub, `git clone git@github.com:mfadt/sld-fall-2026.git` works too — see the wiki page on
[SSH keys and pairing](https://github.com/mfadt/sld-fall-2026/wiki/SSH-Keys-and-Pairing).

*You know this worked when…* `git status` says `On branch main` rather than
`fatal: not a git repository`.

## The commands, in one place

| You want to… | Command | What it does |
|---|---|---|
| See where you are | `git status` | Branch name, changed files, staged files. Run it constantly. It never changes anything. |
| Get the latest `main` | `git pull` | Downloads new commits and applies them. Do it before you branch. |
| Make and move to a branch | `git switch -c <name>` | `-c` creates. Without `-c`, `git switch <name>` moves to one that exists. |
| See what you changed | `git diff` | Line by line, before staging. `git diff --staged` after. |
| Stage files | `git add <file>` | Choose what goes in the next commit. |
| Save a snapshot | `git commit -m "title" -m "trailer"` | Records staged files with your message. |
| Send it to GitHub | `git push -u origin <branch>` | First push of a branch. Afterwards, just `git push`. |
| Read the history | `git log --oneline -10` | The last ten commits, one line each. |
| List branches | `git branch` | The current one has a `*`. |
| Undo an unstaged edit | `git restore <file>` | Puts the file back to the last commit. **Your edit is gone.** |
| Unstage a file | `git restore --staged <file>` | Keeps your edit, just takes it out of the next commit. |
| Fix the last commit message | `git commit --amend -m "title" -m "trailer"` | Replaces the whole message. Only before pushing. |

> **Older tutorials say `git checkout`.** It still works; `switch` and `restore` are the
> newer, clearer halves of it. `git checkout -b <name>` is `git switch -c <name>`.

## When it goes wrong

Read the message git prints. It is usually telling you exactly what to do; you just have
to believe it. The classics:

**"Your branch is behind" / "Updates were rejected because the remote contains work
that you do not have."** Someone (maybe you, in the browser) changed the branch on
GitHub. Run `git pull`, then `git push` again.

**"You have divergent branches and need to specify how to reconcile them."** Same
situation, and git wants to be told a policy. Run `git pull --no-rebase` this once. To
stop being asked, set it permanently:

```bash
git config --global pull.rebase false
```

**A merge conflict.** `git pull` stopped and named a file. Open it; you will find
markers like `<<<<<<<`, `=======`, `>>>>>>>` around the two competing versions. Edit
the file so it says what it should, delete the markers, then `git add` the file and
`git commit`. Your AI assistant is good at this if you paste the whole file.

**"Please tell me who you are."** Git needs a name and email on your commits, once
per laptop. The email can be GitHub's private one, from your GitHub email settings:

```bash
git config --global user.name "yourusername"
git config --global user.email "12345678+yourusername@users.noreply.github.com"
```

**You committed on `main` by accident.** Nothing is lost. Make the branch you should
have made — it takes your commit with it — then put `main` back:

```bash
git switch -c add-my-project-card
git switch main
git reset --hard origin/main
git switch add-my-project-card
```

**You forgot the `Co-Authored-By:` trailer.** Before pushing, rewrite the last
commit's message with the trailer included:

```bash
git commit --amend -m "Add project card for @yourusername" -m "Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

After pushing, leave it: make sure the *next* commit has the trailer and say so in the
PR. An honest correction is exactly the record we want.

**`git push` asks for a password and rejects it.** GitHub does not accept account
passwords over HTTPS. Either sign in through the browser when prompted (Git Credential
Manager does this on macOS and Windows), or switch to SSH — see the wiki page on
[SSH keys and pairing](https://github.com/mfadt/sld-fall-2026/wiki/SSH-Keys-and-Pairing).

**Something else.** Open a **Help request** issue with the exact command you ran and
the exact output — or paste both to your AI assistant first. Text, not screenshots.

## Contributing a benchmark

Adding your node's numbers to [`results/community/`](results/community/) is the same
seven steps above, with the file written for you instead of by hand. It is also the
first contribution most of you will make that is *research* rather than housekeeping:
§6 of the self-hosted AI kit is one machine measured on one day, and fifteen of these
files turn it into something you can actually draw a conclusion from.

```bash
git switch main && git pull
git switch -c add-<your-username>-benchmark
cd examples/week11-self-hosted-ai
./student-bench.sh <your-github-username>
```

The script checks your node, downloads rungs 1–3 (about 11 GB), runs the benchmark, and
writes `results/community/<your-username>.md`. Budget 25–40 minutes, nearly all of it
waiting on the long prompt — that wait *is* the finding. Open the file when it finishes
and replace the `TODO` at the bottom with two or three sentences on what you noticed.

Then steps 4–7 as usual: `git add results/community/<your-username>.md`, commit with your
`Co-Authored-By:` trailer, push, open the PR.

*You know this worked when…* `git status` lists exactly one new file and nothing else.
If it lists more, you have picked up your own local benchmark output — `git restore
--staged` the extras and add only your one file.

Three things that will get a benchmark PR sent back: a modified `bench.py` (your numbers
stop being comparable with everyone else's), an edit to any file other than your own
(that is how fifteen people end up in one merge conflict), and a hostname or IP address
anywhere in the file (this repo is public). The reasons are spelled out in
[`results/community/README.md`](results/community/README.md).

Report what the machine actually printed, including runs that failed or came out slower
than the published table. A number that contradicts §6 is worth more than one that
agrees with it.

## Forks vs branches

If you have write access (all enrolled students do), branching in this repo is
easiest and is what the ritual above assumes. In **Week 4** we deliberately use the
**fork** workflow instead — your own copy of the repo on your account, with the PR
going from your fork to ours. That is how you contribute to projects that *don't* know
you, which is most of open source. Same seven steps; step 1 becomes "sync your fork"
and step 6's PR page has one extra dropdown.

## With your AI assistant

Direct it; don't let it drive. A good opening:

> I'm a beginner. I'm in a clone of a class GitHub repo on [macOS / Windows], on branch
> `main`. I want to add one file, `projects/<myusername>.md`, and one line to
> `projects/README.md`, on a new branch, and open a pull request. Walk me through it
> one command at a time. Before each command tell me what it does, and after it tell me
> what output means it worked. Don't run anything for me, and don't push to `main`.

If it suggests `git push --force`, `git reset --hard` on a branch you have pushed, or
anything with the word `sudo`, stop and ask what it is trying to undo.
