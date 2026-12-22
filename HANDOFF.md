# HANDOFF — sld-fall-2026

For the instructor's agents. Students: start at `README.md`. Current state only; overwrite each session.
Standing rules: `AGENTS.md` (= `CLAUDE.md`). Decisions: `DECISIONS.md`.

## Mission
Class repo for PSAM 5600 B *Small Linux Devices, Large Language Models* (Fall 2026, Wednesdays): course
materials (`docs/` guides, `dossiers/` evidence, `examples/`) and the index of student projects, which live
on the students' own accounts. Now: close out the semester and leave the repo as a clean public record.

## State (2026-12-21)
- **Semester taught out.** Week 15 Final Showcase was 2026-12-09; "final releases" were due the following
  week. No sessions remain. Grades and anything personal live on Canvas, never here.
- **origin/main** `f376f54` (2026-12-18). Last guide: `docs/blender-mcp.md` (Week 12, 2026-11-10); last dossier
  change 2026-10-07. Since late November the only traffic is project-card PRs.
- **Project cards** (`projects/`): 21 cards — 18 by 17 students (one student has two), 3 instructor cards
  (freracer, fremarble, sketchgen). Index table in `projects/README.md`: 20 rows. Card statuses at term end
  are mixed: about half say working/final/released, several still read concept, proposal or prototype.
- **Open on GitHub:** PR #138 (one student's final card update, mergeable, unreviewed). No open issues.
  Milestones Week 4/7/10/13/15 all still open (no issues attached).
- **Wiki** (`/home/dave/sld-fall-2026.wiki`, branch `master`, in sync): 6 pages (Home, Copilot for semester
  projects, Nokia devices library, SSH keys, Raspberry Pi toolchain, Symbian S60); last edit 2026-10-07.
  Guides stay in `docs/`, not the wiki.
- **Infrastructure the course depends on:** the D12 GPU lending desk — state, units and student setup path
  are in `mfadt/d12-compute`'s `HANDOFF.md` (`/home/dave/d12-compute`); don't duplicate it here. The Week 3
  cloud-node demo machine `sld-cloud` (OCI) backs the self-hosted-kit and node-coding dossiers.
- **Local checkouts:** `/home/dave/sld-fall-2026` (main) was 24 commits behind origin with the instructor's
  untracked `.claude/`, `dossiers/qwen3-coder-session-transcript-091326.md` and
  `examples/week8-bootstrap-harness/` (his; never commit them unasked). `/home/dave/teaching/sldllm-fall-2026`
  is a stale second clone (356 behind, SSH remote `github-teaching:`, local edits to AGENTS.md/CLAUDE.md that
  predate the firewall section now on origin).

## Open problems (ranked)
1. PR #138 unmerged; the index row for that card still shows the old project name (card renamed in `0e33d2a`).
2. `AGENTS.md`/`CLAUDE.md` call the repo "(private)"; it is public. Anything committed is world-readable.
3. Several cards never reached a final status; the index may not match the cards (last full pass: PR #137).
4. Pulse-survey re-runs planned for Weeks 10 and 13 (instrument v2) are not in
   `dossiers/week4-pulse-survey.md`; only Weeks 4 and 6 are recorded.
5. Whether `sld-cloud` was reshaped to Always Free or terminated after the move to D12 is not recorded.

## Next steps (ranked)
1. Review/merge #138 (instructor approves; ruleset needs 1 approval) and fix its index row in the same pass.
2. Fix "(private)" in `AGENTS.md` and `CLAUDE.md` (keep the two files identical) by PR.
3. After grades are in: one PR reconciling `projects/README.md` with the cards; close the five milestones.
4. Decide the repo's after-life: archive read-only, or keep open for late card updates; decide whether a
   next offering gets a fresh repo (this one is named for Fall 2026).
5. Confirm the demo node no longer bills; record the outcome in `dossiers/` or `DECISIONS.md`.
6. Cleanup: after checking its two local diffs are on origin, remove `/home/dave/teaching/sldllm-fall-2026`;
   fast-forward `/home/dave/sld-fall-2026` once the instructor has dealt with his untracked files.

## Environment
- Every change goes through a PR, the instructor's too (default-branch ruleset: PR + 1 approval, no force
  push). Commit trailers: `Co-Authored-By:` naming the model (`ATTRIBUTION.md`).
- Teaching lane: commit as the repo's configured profcarroll identity; global identity-firewall pre-commit
  hook; never `--no-verify`. The repo is in the firewall's TRUSTED set (the Week 5 ETK case study may be named).
- `gh` may be on the other account: prefix `GH_TOKEN=$(gh auth token -u profcarroll)`; don't switch accounts.
- GitHub merge checks are slow ("checking the branch's status"); there is no CI to speed up.
- No personal data: GitHub usernames only; no emails, grades, roster material. `dossiers/private/` is
  git-ignored and never committed. `results/` is local except `results/community/`.
- Generated table: `dossiers/node-harness.md` comes from `examples/week13-delegation/exp/summary.py --inject`.

## Pointers
- `SYLLABUS.md` (schedule, weights), `RUBRIC.md` (repository grade), `CONTRIBUTING.md`, `ATTRIBUTION.md`.
- `dossiers/README.md`: which dossier is current, conventions (`STATUS:`, `MEASURE[...]`, dated corrections).
- `dossiers/d12-lab-cluster.md` (lab boxes, Oct), `dossiers/sketchgen-*.md` (instructor demo project).
- `mfadt/d12-compute` `HANDOFF.md`: the lending desk students use.
