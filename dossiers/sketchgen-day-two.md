# sketchgen — day two: the operator's day

**Instructor research note · PSAM 5600 B, Fall 2026 · written 2026-09-14**

<!--
STATUS: RECORD of the second session, 2026-09-14 ~14:15 to ~18:45 UTC, plus an
analysis of everything the system generated from its first job at 05:26 UTC to 18:39
UTC. Numbers are measured from the node's database and the worker's journal at 18:39
UTC. MEASURE[...] marks what is still not. Companion to
dossiers/sketchgen-build-day.md (the night it was built), dossiers/sketchgen-gallery.md
(the spec) and dossiers/sketchgen-build-plan.md (the packets).
-->

The build day ended with the system running unattended. Day two is what happened when
the instructor sat down and used it: seventeen pull requests in four and a half hours,
every one of them either a thing the instructor saw wrong on screen or a design the
instructor chose from mockups. The worker ran through all of it; the queue never
stopped.

## 1. What changed, in one table

| area | before | after | PRs |
|---|---|---|---|
| gallery grid | oldest first, filters as a row of links, two lines of score text per card | newest first, sort (newest · oldest · random · most liked), filters folded away, a search box over prompts and briefs, standing bars and an agreement chip per card | #35 #39 #43 |
| gallery compare | strips only; a rejection's link landed on a random pair | click a thumbnail to run that sketch in place, one at a time; a rejection is judged against a random published entry; honest status text | #36 #42 #49 |
| gallery entry page | two score boxes | a compass of look against brief above them | #48 |
| gallery footer | one provenance line | the AI disclosure, on every page | #37 |
| rejections page | listed every kept rejection, published or not, with 404s behind the unpublished | public only once a person publishes it; the Held page offers the rest | #33 |
| console header | five links and the pill | a load meter and a tokens gauge on Console, live counts on Queue, badges on Held and Gallery, all repainted every two seconds | #44 #46 |
| console pages | "Entry 48 — job 49" | the entry number alone, the job named in words, every button naming what it acts on, an entry column on the queue | #47 |
| lineage | a line grew from published or kept entries only | a held entry can be revised too; only a rejected one is closed; a refusal flashes as a warning | #38 |
| critic | a parent with any child was never critiqued again | a dead child (failed or rejected) frees the parent for one more critique per critic version | #40 |
| executor repair | the gate's console error, verbatim | a pre-flight sentence above it when the sketch shadows a p5 name: "your variable `line` hides p5's `line()`; rename it" | #34 |
| worker restarts | a job in flight was orphaned for thirty minutes | SIGTERM re-queues it; start sweeps every orphan at once | #41 |
| publisher | a failed index render deleted files it had overwritten | undo restores them; the checkout is reset and cleaned; templates are read once per process | #45 |
| tests | 361 | 459 | |

Two mockup pages drove the design choices: the score marks (four options for the card;
A plus the agreement chip chosen, C for the entry page) and the header marks (four
options for the nav; B chosen, its sparkline saved for the tokens gauge). Both were
built from the node's real numbers rather than invented ones, which is why the choice
took the instructor one look each.

## 2. The order things happened

**14:15.** "The service died overnight." It had not; the SSH tunnel on the laptop
had. Every unit was up, the sweep had freed job 5 at 08:55 after 31 minutes (the first
real case, `MEASURE[sweep-first-case]` closed: it works), the idle judge had finished
all 78 pairs of the 13 entries then published, and the critic had spawned 10 children.

**14:38.** A publish refused for a dirty checkout: an empty `sketchgen.db` that a
status query of mine had created in the gallery directory with a relative path.
Removed; a rule for me, not the code.

**14:40.** Rejections page: cards without thumbnails, links to 404s. The generator
listed every kept rejection whether or not a person had published it. PR #33.

**14:45, job 33.** A solid red rectangle held as "a self-portrait in three-point
perspective with a chromatic gradient". The executor's code had the head, hidden
behind its own background planes, in RGB with hue values. The gate passed it: WebGL,
no motion, both true. The critic had asked for the gradient without ever seeing the
parent, because the critic reads the prompt, the brief, the executor's own statement
and the assertions, and nothing else. The judge is handed the strips; the critic, the
one agent that writes the next prompt, is the one agent that cannot see. Rejected with
the reason "critic failed to enforce the brief". §4 counts how often that reason
recurs.

**14:50, job 16.** Three attempts, three crashes on frame one. `for (let line of
lines)` then `line(x1, y1, x2, y2)`: the loop variable hides p5's function. The gate
said "line is not a function" twice and the model renamed nothing. Seven of the eleven
crashing attempts to that point were this one bug. PR #34, a pre-flight scan, dispatched
and merged within the hour.

**15:00–15:50.** The gallery's grid, compare toggle, footer and search, four packets to
four agents in parallel worktrees, each accepted after a click-through in the browser
(a static server on the laptop over a rendered fixture gallery, which is the only way
the browser pane will run a page's script).

**16:00.** "Not seeing every child spawn." Every critique had spawned, 27 of 27; what
the instructor saw was the pace (one critique per idle round, and the worker claims
the child within thirty seconds) and four dead ends: entries 2, 10, 14 and 35, each
with one child that had failed or been rejected, and a rule that counted any child as
"this line is running". PR #40.

**16:13.** "Spawned children of #48 and #50, not seeing them." Two spawns refused,
quietly, because both parents were held and a line grew only from published or kept
entries. The two numbers were job numbers; the entries were 47 and 49. The instructor's
decision: a revision is how you find out whether a held parent is worth publishing, a
primary use, not an edge case. PR #38, and PR #47 for the numbering.

**16:47.** A restart mid-attempt left job 58 showing as executing beside job 59. PR
#41; the next restart at 16:57 swept jobs 58 and 61 within the first second.

**17:20–18:35.** The score marks, the header meters, the tokens gauge, the compass:
mockups, a choice, a packet, a browser check, a merge, in that order, four times.

**17:43 and 18:38, twice the same break.** The web process publishes from inside
itself, and twice today it was one version behind the templates on disk: entry 71's
index render died on a placeholder the old code did not know, and the rollback deleted
three files it had only overwritten; entry 86's publish was refused on `'compass'`.
PR #45 makes the rollback safe and reads templates once per process. The rule that
remains is operational: restart the web service before publishing after any change
to the generator or its templates. §6 has the structural fix.

## 3. What broke, and what each break taught

- **The tunnel, not the service.** A dead `ssh -f -N` looks exactly like a dead unit
  from the browser. Check the unit before the code.
- **A relative path in the wrong directory.** `sqlite3 sketchgen.db` creates the file
  on open. Absolute paths on the node, always.
- **"Kept" is not "published".** The worker marks a rejection `failed-kept` the moment
  the gate gives up; only a person's publish makes it public. Two functions had read the
  state and not the timestamp. The timestamp is the truth.
- **The critic is blind.** Not a bug: a design that has now been measured. The
  sighted-critic packet was built to the point of tests and then parked by the
  instructor as a distraction from more urgent work; its worktree is on the laptop,
  uncommitted. `MEASURE[critic-quality]` now has its first evidence: the operator's
  rejection reasons.
- **The repair loop cannot read its own error.** "X is not a function" where X is a p5
  name is deterministic; it deserved a deterministic check, not a fourth model call.
- **A quiet refusal is a lie by omission.** The spawn form was on every Held card; the
  rule refused it every time; the flash box for the refusal looked like the one for a
  success. Refusals now render as warnings.
- **Two numberings on one card.** Jobs and entries are numbered separately (job 49
  made entry 48). The Held card showed both without saying which was which, and the
  wrong one was carried to the next action twice in an hour.
- **A running process holds old code.** Four times today a change in the gallery
  generator or a template was live on disk while the web process still had the previous
  version in memory. The publisher runs inside that process. The template cache limits
  the damage; the restart rule prevents it; running the publisher as a subprocess would
  remove it.
- **Rollback must know what it created.** An undo that unlinks everything it wrote will
  unlink files that were there before. Remember the previous bytes.
- **Screenshots after a scroll come back blank** in the desktop app's browser pane.
  Verify by reading the DOM; screenshot only the first paint.

## 4. What has been generated since the first job

Thirteen hours from the first job at 05:26 UTC to 18:39 UTC, one node, one instructor.

**The funnel.**

| | count |
|---|---|
| jobs | 89 (29 root prompts, 60 children) |
| children asked for by the critic / by the instructor | 47 / 13 |
| attempts | 115 |
| entries | 86: 63 published, 9 rejected by the instructor, 7 held, 7 kept by the gate (3 of them published to the rejections page) |
| public entries in the gallery | 66 |
| in the queue at 18:39 | 2 queued, 0 in flight |

Every root prompt was the instructor's; the system has not yet had a prompt from
anyone else. The critic wrote 46 sentences under critic-v2 and every one became a job.

**The gate and the repair loop.**

| | value |
|---|---|
| attempts passed / failed | 79 / 36 (69%) |
| first attempt passed | 70 of 86 (81%) |
| second attempt passed | 5 of 16 (31%) |
| third attempt passed | 4 of 11 (36%) |
| entries that needed 1 / 2 / 3 attempts | 62 / 5 / 3 |
| attempts that crashed on load (a page error) | 15 |
| of those, a p5 name shadowed | 7 |
| pre-flight sentences issued since PR #34 | 4 |

The first attempt carries the system. A repair is worth about one in three, and by the
third attempt the model is usually rewriting rather than fixing. The seven shadowing
crashes cost two whole jobs; the pre-flight has fired four times since, and
`MEASURE[preflight-saves]` is whether those four attempts then passed.

**The executor, one model throughout.**

| | value |
|---|---|
| model | qwen3-coder 30B-A3B, q4_K_M, every attempt |
| tokens in / out | 137,042 / 91,510 |
| executor wall time | 2.07 h across 115 attempts, 65 s each on average |
| decode rate | 24.8 tok/s, flat across the day |
| output per attempt | 796 tokens on average, a 60–100 line sketch |
| prompt / brief / statement, average length | 316 / 530 / 622 characters |

The decode rate never moved; this is why the tokens gauge plots throughput rather
than rate. Over the day the node spent about two of thirteen hours generating sketch
code; the rest was planning, judging, critiquing, gating and idling.

**The A/B that the spec measures: control against treatment.**

| rules file | entries | published | kept | rejected | attempts per entry |
|---|---|---|---|---|---|
| control | 16 | 9 | 3 | 0 | 1.56 |
| treatment | 70 | 54 | 4 | 9 | 1.29 |

The arms are not balanced: 53 jobs were submitted with `treatment` set outright, 33
with `random`, 3 with `control`. The New job form's default is treatment, and children
inherit the parent's setting, so the control arm has a fifth of the data. Read the
attempt counts as a hint, not a finding: `MEASURE[control-arm]` needs the default set
to random for a day.

**Lineage.**

| generation | entries |
|---|---|
| 1 | 23 |
| 2 | 15 |
| 3 | 7 |
| 4 | 6 |
| 5 | 3 |
| 6 | 3 |

Fifty-two entries have been parents. The two longest lines both reach generation six:
the cityscape at sunrise (root 11, seven descendants, six published, two held) and the
tide of translucent circles (root 1, six descendants, all published). Six of the
twenty-nine roots have no children yet. The depth limit of three from the spec is
enforced as a hold, not a stop; the instructor kept publishing past it.

**Judgment.**

| | agent (gemma4:e4b) | human (the instructor) |
|---|---|---|
| pairs judged | 111 | 47 |
| verdicts | 222 | 98 |
| ties on "rather look at it" | 1 of 111 | 6 of 49 |
| ties on "closer to its brief" | 39 of 111 | 10 of 49 |

The agent will not call a tie on looks and calls one on the brief a third of the time.
On the six pairs both populations have answered, they agree four times in six on the
brief and two times in six on looks; the other four times on looks they chose opposite
sides. Six pairs is not a measurement. `MEASURE[agent-human-correlation]` needs the
instructor to answer pairs the agent has already answered, which the compare page's
balanced offer does not prefer; that is the next lever.

**The person at the gate.** Nine entries rejected by the instructor, with reasons:
twice "critic failed to enforce the brief", "prompt drift", "added interactivity
without being asked, drifted far from the prompt", "prompt failed to indicate a surface
to place objects upon", "needs collision detection", "lacks cohesion", "go back to
type class", and one without a reason. Six of nine are the sketch drifting from what
was asked. The gate cannot see that and the critic cannot see the sketch; the person
is the only reader of the brief against the pixels, and the rejection reasons are the
record of it. Seven entries were kept by the gate: three sound sketches that could not
load the sound library, two "still" sketches that moved, one WebGL sketch that was not,
one that crashed.

**Engagement.** 28 likes, all from one user. Views: none recorded.
`MEASURE[views]`: either nobody but the instructor has opened the gallery, or the view
beacon is not reaching the write path. Check the Worker's log before reading it as
the former.

**The node.** Up 38 hours; 109 of 140 GB used, models included; 88 MB of jobs, 136 MB
of gallery checkout. Nine worker restarts today, all deploys. Three sweeps, all correct.

## 5. Numbers worth keeping

| | value |
|---|---|
| first-attempt gate pass rate, 86 jobs | 81% |
| repair pass rate, attempts 2 and 3 | 31%, 36% |
| decode, all day | 24.8 tok/s |
| executor time per attempt | 65 s |
| publishes per hour with the instructor reviewing | 10–12 |
| idle round, one judged pair plus one critique and its child | 4–5 min |
| agent tie rate, looks / brief | 1% / 35% |
| operator rejections that are prompt drift | 6 of 9 |
| PRs merged, session / lifetime | 17 / 49 |
| tests, session start / end | 361 / 459 |

## 6. What is open

- **The sighted critic.** Built to the tests, parked on the laptop. When it is resumed,
  set `SKETCHGEN_IDLE_CRITIQUE=0` on the worker unit before merging: a new prompt
  version re-critiques every published entry, one per idle round, and that burst is a
  decision, not a side effect.
- **The publisher inside the web process.** Run it as a subprocess of the CLI, so the
  on-disk code is always the code that publishes and a deploy never needs the restart
  rule. Twice today was twice too many.
- **The control arm.** Default the New job form to `random` and let a day run.
- **Agent–human overlap.** Offer the instructor pairs the agent has already judged.
- **Views.** Zero is suspicious.
- **Asset versioning.** Still `MEASURE[asset-versioning]`; Pages caches ten minutes.
- **The queue's red number** counts every gate failure since the worker started, kept
  rejections included. If that reads as alarm rather than information, count only the
  ones not kept.
- The spec needs today's two decisions written into it: a line grows from a held entry
  (§8.1), and a kept rejection is public only once published (§9). A separate PR.
