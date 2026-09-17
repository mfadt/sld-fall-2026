# Week 4 pulse survey — the baseline

<!--
STATUS: RECORD of one live Mentimeter poll run at the start of class on 2026-09-16
(Week 4), 15 respondents, anonymous. Digested from the instructor's screenshots on
2026-09-17. Aggregate counts only; free text is paraphrased, because a project name
identifies its author. The screenshots are not in the repo.

Purpose: a baseline, so that later surveys ask the same questions in the same words and
the differences mean something. Conventions as in dossiers/README.md: MEASURE[...] marks
what a later survey or the repo itself must answer; corrections are dated and stay in.
-->

## 1. The instrument

Re-run these **verbatim**, options included and in this order. Changing a word breaks the
comparison. Joke options are part of the instrument; they keep the room honest and they
are marked below so nobody reads them as data.

| # | Question | Options, in order |
|---|---|---|
| 1 | How's it going? (This class.) | Not great, feeling lost · Good, finding my way · Kind of amazing |
| 2 | What word are you associating with this class right now? | open text, word cloud |
| 3 | Do you have a small linux device? | Still deciding, searching · On the way · Have one, not building yet · AI-enabled and building on it |
| 4 | How is your free cloud node going? | Account Issues · Instance Issues · Networking Issues · Up and running · Reshaped to 16 cores 96GB · Building on it |
| 5 | Are you working with your AI assistant on this classwork? | Still getting set up · A little · A lot · Overwhelmed & Overloaded |
| 6 | Are you hitting your AI usage limits? | Not yet · Rarely · Frequently · It's holding me back |
| 7 | How are the AI written course guides, so far? | Confusing · Understandable but too dense · Genuinely instructive |
| 8 | How is your project concept going? | Still thinking, tinkering · Testing out a few options · Prototyping · Fully harnessed sprints on artifact, spec, delegation build, deploy, and test *(aspirational ceiling)* |
| 9 | Ready to PR your project card? | Not even close · Soon · Will do it this class session · Already done · Huh? |
| 10 | Is the new course git header image slop or not? | Slop · Not sure · Not slop |
| 11 | Tell us what you're working on | open text |

## 2. Results, 2026-09-16 (n = 15)

| # | Result |
|---|---|
| 1 | lost **3** · finding my way **11** · amazing **1** |
| 2 | 13 respondents, 22 words. *experimental* ×3; *difficult*, *interesting*, *intriguing* ×2; once each: anxious, challenge, chill, cool, curious, decision paralysis, eager, excited curious, exploring, good, machine, ready, work-in-progress |
| 3 | deciding **2** · on the way **2** · have one, not building **9** · building **2** |
| 4 | account issues **2** · instance **0** · networking **1** · up and running **11** · reshaped **0** · building on it **1** |
| 5 | setting up **3** · a little **5** · a lot **7** · overwhelmed **0** |
| 6 | not yet **11** · rarely **2** · frequently **1** · holding me back **1** |
| 7 | confusing **0** · too dense **10** · genuinely instructive **5** |
| 8 | thinking **12** · testing options **2** · prototyping **1** · fully harnessed **0** |
| 9 | not even close **4** · soon **3** · this session **0** · done **1** · Huh? **7** |
| 10 | 11 respondents. slop **2** · not sure **7** · not slop **2** |
| 11 | 10 responses, paraphrased: a Pi with Arduino-class electronics and cameras; an embodied "creature" on a Pi 5 with sensors and, later, servos; camera + AI + printer + memory; a talking computer, with a question mark over consciousness; thesis work; three still connecting or learning their assistant; one asking for patience with the "geeky set-up things"; **one blocked at Oracle account registration, saying they are sad about it and afraid of falling behind** |

## 3. Readings

1. **The infrastructure mostly worked.** 11 of 15 nodes up from a 2,000-line guide nobody
   called confusing. Mood is 12 of 15 positive; the word cloud is curious more than afraid.
2. **The gap is between having and building.** 9 hold a device they have not started on;
   12 are still thinking about a concept; 1 is building on the node. Pre-prototyping is the
   current assignment and the pitch is Week 7, so this is the number to watch, not yet a
   problem.
3. **"Too dense" is a process finding, not a copy-editing one.** *Instructor, 2026-09-17:*
   only the Oracle node guide was screenshot-produced and double-validated. Every guide
   after it is beta: written while co-developing the course and validating its hypothesis
   in real time, for co-creators rather than students, and stuffed with the proof that a
   thing works when a student wants the steps to make it work. `CONTRIBUTING.md` is a
   reference handbook and is not the problem. The fix is a mechanism for refining a dev
   document into a student guide, not surgery on one file. See §4.
4. **"Huh?" ×7 on the project card.** *First reading, 2026-09-17:* the Week 4 exercise had
   not registered as vocabulary. *Instructor's correction, same day:* the poll ran at the
   start of class, the instructor saw the number live and taught the card PR carefully in
   that session. Four student cards were on `main` by 2026-09-17. Wait for the repo before
   reacting. MEASURE[card-completion].
5. **The two "account issues" are Oracle's sign-up heuristics, not student error.** Most of
   the class are international students, whose details may trip fraud scoring at any
   provider. The decision: do not send them to Oracle support; pivot them to the next free
   option. See §4.
6. **Nobody has filed a Help request issue, ever,** and one student asked for help in an
   anonymous poll instead. The public help channel is not the one students reach for.
   MEASURE[help-channel].
7. **Usage limits bind for 2 of 15.** Individual, not structural, for now.
8. **The header image:** 7 of 11 "not sure". A discussion prompt, not a finding.

## 4. What was done about it

| Date | Action | Where |
|---|---|---|
| 2026-09-16 | Card PR taught in class after the live result | — |
| 2026-09-17 | The self-hosted AI kit plan moved to `dossiers/`; a 343-line 1-2-3 guide took its URL. The pattern for the rest: `git mv` the dense document into `dossiers/` with section numbers intact, write the procedure at the `docs/` path, mark it **beta** until validated | PR #71 |
| 2026-09-17 | *Free cloud, company by company*: the pivot for Oracle-rejected students is Azure for Students (no card, arm64 VM); Cloudflare for web-facing pieces; Google and AWS need a card | PR #72 |
| pending | Two students to test the Azure path from the guide | closes MEASURE[azure-pivot] |
| held | Bridge-to-building material (first hour on the device, concept narrowing) | revisit after the Week 7 pitch |

The student-guide contract this produced, for whoever refines the next one: a one-screen
checklist at the top; each step is a command, one sentence, and a "You know this worked
when…"; no `MEASURE` markers, no dated measurement asides, no benchmark tables;
troubleshooting at the bottom; a "where this came from" link to the dossier; a **Status:
beta / validated** banner. Remaining candidates in `docs/`, same genre as the kit plan:
the kit runbook, Plans B and C, `coding-on-your-node.md`.

## 5. Still open

- MEASURE[card-completion]: student cards on `main`. 4 on 2026-09-17, of 15.
- MEASURE[density-after]: question 7 re-asked after the refined guides have been used.
  The claim under test: splitting record from procedure moves "too dense" down without
  moving "confusing" up.
- MEASURE[one-screen-usage]: do students use the one-screen checklist at the top of the
  node guide? Not asked yet; a candidate question.
- MEASURE[device-to-building]: question 3's "have one, not building" (9) and question 8's
  "still thinking" (12), at the next run.
- MEASURE[azure-pivot]: did the rejected students get a working machine from the free
  cloud guide, and what did sign-up ask them for?
- MEASURE[help-channel]: what would students actually use to ask for help? A candidate
  question, since zero issues is itself the answer about issues.
- MEASURE[lost-three]: question 1's "feeling lost" (3). Anonymous, so the only instrument
  is the next run and office hours.

## 6. Re-running it

Suggested points: **Week 7** (after pitches), **Week 10** (work-in-progress), **Week 13**.
Same eleven questions, verbatim, plus at most two new ones per run, added at the end so
the first eleven stay comparable. Record n for every question; two questions here had 11
and 13 of 15. Add each run to this file as a new dated results column rather than a new
file, so the series reads across. Keep it anonymous, and keep paraphrasing the free text.
