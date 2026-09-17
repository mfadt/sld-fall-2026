# Community benchmarks

One file per student, named for your GitHub username: `results/community/<username>.md`.

`dossiers/self-hosted-ai-kit.md` §6 is a single machine measured on a handful of days. It is
one sample. These files make it a distribution — the same three prompts, run on every
node in the class, so we can say what a small Linux device *actually* does rather than
what one of them did once.

## How to add yours

```bash
cd ~/sld-fall-2026/examples/week11-self-hosted-ai
./student-bench.sh <your-github-username>
```

It downloads rungs 1–3 (about 11 GB), runs `bench.py` against each, and writes
`results/community/<your-username>.md` filled in. Budget 25–40 minutes, most of it
waiting. Then replace the TODO at the bottom with what you noticed, and open a pull
request following the seven steps in [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

## Three rules, and the reasons

**1. Do not modify `bench.py`.** The whole value here is that every number in this
folder was produced the same way. A tweaked prompt, a different context size or a
changed token cap makes your file un-poolable with everyone else's. `student-bench.sh`
calls it unmodified and pins the settings for exactly this reason.

**2. One file per person, and touch no other file.** Not a shared table — if fifteen
people edit the same table, fourteen of them get a merge conflict as their first
experience of git. Your pull request adds one new file and changes nothing else.

**3. No hostnames, no IP addresses, no `sslip.io` names.** Your node's `sslip.io`
hostname *is* its IP address with dashes. This repo is public and the course's
no-personal-data rule covers your infrastructure as much as your name. `student-bench.sh`
reads only the cloud shape fields, never the addresses; if you fill the template in by
hand, leave them out.

## Honest numbers only

Report what the machine printed, including the runs that failed, ran out of memory, or
came out slower than the published table. A result that contradicts §6 is worth more
than one that agrees with it — it is the reason for collecting these at all. The table
in §6 was measured on one node in one tenancy and has no special authority over yours.

## What happens to these

They get aggregated into `dossiers/self-hosted-ai-kit.md` §6 as a range rather than a single
figure, with the spread and the sample size named. Your username stays on your file.
