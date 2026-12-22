# Decisions

- 2026-08-31 — Student projects live in repos on the students' own accounts; this repo only indexes them with one card each plus the `sldllm-f26` topic — the work is their portfolio and outlives the course (README "Your project lives on YOUR account")
- 2026-08-31 — No personal data here: GitHub usernames only, real names optional on a student's own card, grades and roster stay on Canvas; instructor notes go in git-ignored `dossiers/private/` (README house rule 4, `.gitignore`)
- 2026-09-05 — Every change lands by PR with one approval, the instructor's included (default-branch ruleset after the org moved to GitHub Team via Education) — PR review and attribution trailers are part of what is taught (CONTRIBUTING.md)
- 2026-09-05 — Guides stay in `docs/` even though the wiki is now available — changes to them must go through PR review; the wiki holds only reference pages (README "How to use this repo")
- 2026-09-08 — Course thesis: a paid model plans and reviews, a free model on the student's node does the grunt coding, the student orchestrates — students have time, not money (`dossiers/node-delegation.md`, `examples/week13-delegation/`)
- 2026-09-11 — Dossier corrections stay in the text beside the original, dated, rather than silent edits — the mistake is usually the lesson (`dossiers/README.md`, commit 0f8430f)
- 2026-09-17 — `docs/` guides are short 1-2-3 procedures marked "Status: beta" until validated; tables, measurements and `MEASURE[...]` go in `dossiers/` — Week 4 survey: 10 of 15 found the guides too dense (`dossiers/week4-pulse-survey.md`, `dossiers/README.md`)
- 2026-09-30 — The instructor does not build on a Raspberry Pi; his demo device is a handheld console. Pi material comes from an emulator, a student's Pi, or is device-neutral — an instructor Pi would turn it into "a Raspberry Pi class" (`docs/first-build-on-a-device.md`, `dossiers/first-build-video.md`)
- 2026-09-30 — Rejected: chasing the Azure pivot or treating a missing cloud node as a failure — some students dropped the node on purpose (capable laptop, project doesn't need it) (`dossiers/week4-pulse-survey.md`)
- ~2026-10 — GPU work moves from rented Oracle capacity to the D12 lab boxes, later the student lending desk (`mfadt/d12-compute`) — no billing, no trial expiry, more GPU than the trial credit could buy (`dossiers/d12-lab-cluster.md`)
- 2026-10-09 — This repo and its wiki may name the Week 5 ETK case study and its account (identity-firewall TRUSTED set); identity checks still apply — the instructor's call (AGENTS.md "Git identity firewall")
