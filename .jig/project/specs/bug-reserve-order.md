---
id: 01MARFYH9X957D40V5C0T35PN2
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-reserve-order.md
source: /jig:fix, 2026-12-25, from section 1 of one report by a repo on jig
split-from: 01MARJ6XB9T7C7MZQF73KT9855
---
# bug-reserve-order: jobs with reserved numbers merge as they are ready, and a number trunk has passed is refused

Source: a repo on jig, 2026-12-25: "`--reserve` at open fixes the merge order before any job is built"
Rests on: none

## Why
1. Why does a finished job wait on unfinished ones? The rule has jobs merge in the order of their numbers (`rules-jobs.md:197`).
2. Why is that the wrong order? The numbers go out when jobs open, before anyone knows which will be ready first.
3. Why keep the order at all? A runner past a number never runs a step of that number that lands later. Nothing in jig checks this, so the rule asks for it by hand.

## Givens
Lines are `plugin/templates/jig/` at 237162b7. History is the reporting repo's and a second repo's, the two here that have held more than one migration number: 77, of which 35 were held while another job held one.
- [seen] In the reporting repo a job holding 83 handed off at 19:43 and was still unmerged four hours later, behind 81 (gated 17:50, merged 21:54) and 82 (not merged).
- [seen] **The order has no check.** In a throwaway repo, job A held step 3 and B step 4, and B merged first. `jig merge` said nothing of A. A's sync, rules, gate and merge all passed, and a runner at 4 never ran 3. R6 asks only whether the job holds the number (`jig.py:1557-1564`), and `jig merge` names only later numbers (`jig.py:3225-3236`).
- [seen] The hand-kept `after` isn't kept. None of the five numbers the reporting repo opened last names the job below it. `jig reserve` can't set it, and no command changes `after` on an open job.
- [seen] The second repo merged past a lower number three times. Twice the job left behind took a new number and renumbered, one of them within 11 minutes; the gaps, 11 and 26, needed nothing. The third time the lower number landed 13 minutes after the higher, and its handoff says a database that had run the higher "would never get" it.
- [seen] The report's "[assumed] Most jobs that hold a number add its step late in the build" is wrong. For 61 of the 67 numbers that merged, the step was committed in the first half of the job's life, at a median of a tenth of it. The latest, by days, were two jobs opened to wait on others.
- [seen] So the report's correction would not have helped it. The dropped job had committed both its steps a day before the next job wrote one: numbered at the commit, it would have left two gaps, not one.
- [seen] Taking a number late works today: the hook refuses the step with "ask the hubnode to reserve one", and passes it once `jig reserve` is committed on trunk.
- [seen] A dropped job's number is handed out again unless a higher one is held or on trunk; then it is a gap. Both repos' runners run what is newer than the last one run, and neither counts, so a gap costs the runners nothing. It costs the reporting repo a hand edit, since its own test lists every missing step.
- [seen] Replayed, the last sync of each waiting job conflicted in the step table, the version line and that test's step lists; their earlier syncs were clean. Two jobs that each add a step meet there once, whichever merges second.

## One layer up
Decision records get their number at the merge, and only prose cites it. A step's number is code: one of the reporting repo's is named in 2 code files, 2 test files and 4 pages.

## Correction
Number order stops deciding merge order. A ready job merges, and the job it passed takes another number and renumbers in its own branch. R6 refuses a passed number, so the skipped step can't land.

R6 compares a number with the highest at the point the hook already judges from (`since_trunk`):
- **a commit on the job's branch:** where the branch left trunk, so a job that hasn't synced keeps building;
- **a sync, and the gate's scratch merge:** the trunk being merged in;
- **`jig merge`:** trunk's tip, whatever the job last synced with.

[seen] Tried on a patched copy: A gated, B merged, then A merged with no sync, and the merge was refused ("step 3 is passed: main has 4"). A third job, never synced, committed its step and was refused at its gate.

The report calls renumbering "worse: it edits migrations across branches". This overrules that. There, a hand renumbers steps in several branches at the merge, after their checks. Here one job edits only its own unmerged step, in its own branch, and its checks, review and gate then run on the new number. The second repo did this twice.

## Intent
A job that is ready merges, whatever number it holds, and no step lands on trunk below one already there.

## Done when
- [ ] Jobs A and B hold steps 3 and 4, and B is ready first: B merges, and `jig merge` prints that A's 3 is passed and the `jig reserve A <counter>` to run (smoke). Source: the report's symptom
- [ ] A, its step 3 committed, is then refused by R6 at its sync, at its gate, and at its merge when it was gated before B merged and never synced. Each refusal names trunk's highest number. With another number reserved and the step renumbered, the sync commits and A merges (smoke). Source: Givens, the order has no check
- [ ] A job holding two numbers commits them in either order, and a job that hasn't synced keeps committing its step (the smoke case `reserve: R6 accepts either number R holds on its branch` passes unchanged). Source: Correction
- [ ] `rules-jobs.md` (Reserved numbers) says: jobs merge as they are ready, and of two gated the lower number first; R6 refuses a number below trunk's highest, and the job takes another from `jig reserve` and renumbers in its sync; the gap is harmless to a runner, which compares numbers and doesn't count them; a job waiting in `after` reserves when it starts. "A job holding step N lists the job holding N−1 in `after`…" goes. Source: Correction
- [ ] R6's row there, `rules-handoff.md` (step 3), the hubnode skill (Opening a job, Merging) and `docs/jobs.md` (Reserved numbers) agree with it, and the hubnode skill has no more lines than before. Source: the owner, 2026-12-21, "Be lean."
- [ ] The worker sends the hubnode the new text of R6's row in `marketing/FEATURES.md`, which is gitignored and so in no branch. Source: `AGENTS.md`
- [ ] `check` and `python3 .jig/jig.py queue -- bash tests/smoke.sh merge_after_sync cheaper_rounds r6_takes r6_ints` pass. Source: `AGENTS.md`

## Open questions
Answered. The owner, 2026-12-26: "reserved numbers: the ready job merges and the overtaken one renumbers". The first option, which this spec builds.

**When a later number is ready first, who pays?** The owner's to settle: today's rule says merge in order, and no words of theirs on it were found.
- **The job left behind renumbers (recommended, and what this spec builds).** Finished work never waits on unfinished. The cost: that job edits its step, its tests and its pages, which is a review-change if it was reviewed, and a new gate if it was gated. Every overtaking leaves a gap, and in the reporting repo each gap is a hand edit of its test's list. A new number goes above every held one, so one overtaking can lead to another. It doesn't reduce the sync conflicts in the step lists: there are as many, but they move from the finished job, where each costs a review-change, to one still building, where it costs one only after its review.
- **The later job waits, and jig keeps the order.** `jig open --reserve` and `jig reserve` write the `after` themselves, and R8 holds the later job. No renumbering. The cost: the wait the report describes, the conflicts and their review-changes falling on the finished job, and a stalled job holds up every number above it. Correction and the first, second and fourth Done when lines would change.

## Out of scope
- The report's second section, `/jig:rig`'s stored judgments: another spec.
- Changing a repo's test that lists its missing steps: that repo's own. A test that steps only rise needs no list.

## Touches
- `plugin/templates/jig/jig.py`: `reserved_refusals`, and the `later` lines of `cmd_merge`
- `plugin/templates/jig/process/rules/rules-jobs.md`, `rules-handoff.md`
- `plugin/skills/hubnode/SKILL.md`, `docs/jobs.md`
- `tests/smoke.sh`: `merge_after_sync`
- `CHANGELOG.md`

## Alternatives considered
- Number the step at its first commit, by the hook (the report's) — rejected because steps are written early, so the order is still fixed before the work is done, and two worktrees committing at once would read one board and take one number — this reason is [seen].
- Number it at the handoff — rejected because the step can't be written, tested or reviewed without it — this reason is [seen].
- Number it at the merge, as `new-<slug>.md` records are — rejected because jig would rewrite code and tests after the complete check passed on the old number — this reason is [seen].
- Text alone — rejected because the order is already text alone, and it was not kept — this reason is [seen].

## Decisions
- R6's refusal covers every counter, with no setting: the rule's counters are numbers "a runner stores and compares". Every counter in use here is a migration's. A late lower number in some other counter would be renumbered for nothing.
- `jig reserve` still adds to the job's list. The passed number stays in it and R6 refuses it, so nothing needs removing.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
