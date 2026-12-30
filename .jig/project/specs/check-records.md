---
id: 01MA26XHVKCRXGWP2V3DKH2164
kind: spec
target: this
change: new
destination: .jig/project/specs/check-records.md
source: the owner, jig hubnode session, 2026-11-30 (staged as check-records.md)
joined-from: 01MA2X43RCJDBZ51PVZGJG2XGJ, 01MA2X443Z41BN435ZTQQ8584X, 01MA2X44FMK8RE2XDW7RF3YZSJ
---
# check-records: a check records what ran, and a gate, a merge or a release asks only for what's owed

Source: the owner, jig hubnode session, 2026-11-30 (staged as check-records.md)

Source: the owner, 2026-11-30, in jig's hubnode session, reviewing every waiting item on what checks cost against the five staged specs: "Spec A: agreed, settled." On the forks: "1. yes, adopt check on trunk's way", and "2. yes, docs can't break a test".
Source: the owner, 2026-11-26, in jig's hubnode session (jig-?feedback-jig-2026-11-26-double-smoke-broad-checks): "Omg would we really have run smoke back to back on the same code then, if we did check and then release?"
Source: jig's hubnode session / 2026-11-26 (staged as feedback-jig-2026-11-26-double-smoke-broad-checks.md)
Source: the owner, 2026-11-26, in jig's hubnode session (jig-?feedback-jig-2026-11-26-narrow-gate-failure-full-recheck), issue 1: "file a /jig:feedback on the rule(s) that asked you to waste this much time and resource over such a narrow failure."
Source: jig's hubnode session / 2026-11-26 (staged as feedback-jig-2026-11-26-narrow-gate-failure-full-recheck.md)
Source: the owner, 2026-11-25, in a repo on jig (jig-?feedback-2026-11-25-evidence-strikes-and-full-recheck), issue 2: "the unnecessary full recheck".
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-evidence-strikes-and-full-recheck.md)
Source: the owner, 2026-11-26, in a repo on jig (jig-?feedback-2026-11-26-proportional-checks), issues 1, 2 and 5: "dont waste time on checks and tests we dont need just to satisfy jig".
Source: a repo on jig / 2026-11-26 (staged as feedback-2026-11-26-proportional-checks.md)
Source: a repo on jig, 2026-11-25 (jig-?feedback-2026-11-25-doc-edit-regate), issues 3 and 4: "A one-line doc edit after a gated commit cost a third handoff and most of a third full check".
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-doc-edit-regate.md)
Source: a repo on jig, 2026-11-25 (jig-?feedback-2026-11-25-handoff-churn), issue 4: "no way to merge on the owner's word without a re-check, except `--batch`".
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-handoff-churn.md)
Source: the owner, 2026-11-24, on a staged request since resolved: "I definitely dont think we need the whole suite every time. What process could we use to narrow it down to a minimum?"
Source: the owner, 2026-11-25 and 2026-11-28, on a staged request since resolved: "I'm pretty fucking pissed that you did full smokes before reviews when gate runs full suite anyway"; "go ahead and pull "no full suite mid-build" out and into group 1".

Build after `empty-check`

## Intent
A check records what ran, at which commit, passed or failed. A job's gate runs the tests of the systems its change touches, on the merged checkout. The complete suite runs on trunk, once per batch of merges and before a release. A change that can't break a test spends no check, and the owner's word is a record of its own.

## Done when

**The record.**
- [ ] `jig checked` records what ran at HEAD: `--part <name>…` for parts (a system's test files, per `systems.json`), or the complete suite. It records a pass or a failure, the seconds jig measured, the date, and each step that did not run with its reason (`empty-check` records those in today's log), in `.git/jig/checks.log`, failed runs included. Each run's output is kept as `.git/jig/checks/<short sha>-<n>.out` and never overwritten (smoke).
- [ ] A failed run records its failed parts. After a fix whose change touches only those parts' tests, `jig checked --rerun <parts>` records them passing, and the pair counts as that part set's pass at the new commit (smoke).
- [ ] `jig checked --owner "<the owner's words>"` records the owner accepting a partial check at HEAD. `jig status` shows it as partial, never as the last complete check, and a release still needs a real one (smoke).

**What's owed.**
- [ ] `jig gate <job>` prints the touched systems' tests to run on the merged checkout, from the systems map (`tests-by-module`'s list), and `jig mark <job> gated` accepts their part records at that commit (smoke).
- [ ] The complete suite runs on trunk: `jig next` names the trunk check as the hubnode's step while any merge since the last complete check is owed one, and `jig release` refuses until trunk's tip has it (as `batch_merges` does today, now for every merge) (smoke).
- [ ] A change that can't break a test spends no check. Its paths are those the systems map lists as no system's code:
  - jig's own records: handoff notes, deferred files, specs, decision records, retros;
  - doc pages.

  A tip that differs from a checked commit only in those keeps the check, needing only the quick `check.sh`. `jig gate`, `jig mark gated`, `jig merge` and `jig release` all accept it, so a job gated before such a commit merges on the owner's word with no re-check and no `gated --same-as` (smoke).
- [ ] `jig merge` takes the job's tip when it differs from the gated commit only in such paths. A gated commit behind the tip carrying a reserved number is credited to its job, so R6 never refuses the job's own merge (smoke).
- [ ] `jig release` reads the record: a complete check at trunk's tip, or at a tip changed only in such paths, is enough. This repo's `release.sh` runs no suite (smoke; `release.sh` reviewed).
- [ ] `jig queue --full` refuses outside a gate checkout (`gate-<job>`) or a detached check worktree (`check-<name>`), naming the checker (smoke).

**Results reused by their inputs.**
- [ ] A part's pass is recorded with a hash of its inputs: its system and the systems it depends on (`systems.json`), its test file, and the test harness (the runner, `tests/smoke.sh`'s shared helpers, the stock setups, and `jig.py`'s build). Any later run that needs that part on the same inputs reads the record instead of running it. That covers a gate, the trunk check, the pre-release check, a rerun after a sync, and evidence for a note. `jig checked` prints which parts it reused and which it ran (smoke).
- [ ] The hash errs toward running: an input the record can't name (an unlisted file in a test's directory, a changed environment variable the harness reads) counts as changed. A harness change invalidates every part (smoke).
- [ ] `check.sh`'s quick checks are reused the same way, keyed by the files they read, so a worker rerunning them on unchanged code reads the record (smoke).
- [ ] The complete check on trunk reruns only the parts whose inputs changed since their last recorded pass, and `jig release` accepts that as complete (smoke).

**The release's catch for skipped steps.**
- [ ] Before a release, one review reads only the changes that skipped a step under `handoff-review-flow`'s routes: docs, tests, comments and formatting. Skill and rule text is never on that list, since it always gets its lighter review. `jig release` lists them from the waived records since the last release, and refuses until that review is recorded (`jig reviewed --release`). It reads the waived list, not the release's whole diff (smoke).

**Every part.**
- [ ] `rules-workflow.md` (Two levels of check, the Workflow table), `rules-release.md`, the hubnode, worker and checker skills, `docs/workflows.md`, `docs/reviews.md`, `docs/release.md` and `docs/commands.md` describe the above. FLOWS: Job is `spec ⇢ work ⇢ review-work → handoff → gate → merge`, and Batch triggers on any merge owed a check.
- [ ] `marketing/FEATURES.md` has rows for part records and the trunk check, results reused by their inputs, and the release's review of waived changes, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The gate runs the tests the change touches, and the complete suite runs once per batch. Both follow today's rules, since this job changes them.

**From the 0.20.0 retro** (the owner, 2026-12-05: "take the triage's recommendations"):
- [ ] The batch paragraph in `rules-workflow.md` and the `AGENTS.md` template run the complete check through `jig queue`, never a bare `check.sh --full`.

## Out of scope
- Making the suite itself faster: `tests-by-module`'s stock setups.
- Reviews and the handoff: `handoff-review-flow`.
- The machine's queue: `queue-machine-wide`.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: `cmd_checked`, `cmd_gate`, `cmd_mark`, `cmd_merge`, `cmd_release`, `cmd_queue`, `jig status`, `jig next`, FLOWS, R6
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-release.md`, `rules-jobs.md`, `rules-systems.md`
- `plugin/skills/hubnode`, `worker`, `checker` (their `SKILL.md`)
- `.jig/process/scripts/release.sh`, `check.sh`, and the template's `plugin/templates/jig/process/scripts/check.sh`
- `.jig/product/systems.json`
- `AGENTS.md`, and the template's `plugin/templates/AGENTS.md`
- `tests/` (the systems' test files)
- `docs/workflows.md`, `docs/reviews.md`, `docs/release.md`, `docs/commands.md`, `marketing/FEATURES.md`
- `plugin/skills/release`, `reviewer` (the release review)

## Alternatives considered
- A complete check at every gate, as today: rejected by the owner's fork 1, check-on-trunk's way. [seen]
- Exempt small changes by line count: rejected, since size doesn't predict breakage. A 3-line regex change was what lint caught. [seen: the evidence-strikes report]
- Rerun the complete suite on trunk before every release regardless of records: rejected by the owner, 2026-12-01, asking that "every case of over-checking and over-testing" be caught. Nearly every part had already passed on its job's branch, and only inputs that changed need rerunning. [seen: the 33-minute pre-release check after three batch-gated merges]
- A full review of the release's whole diff as the catch for skipped steps: rejected, since one job alone changed 46 files. The waived list is small and targeted. [seen]
- Keep the owner's word as a forced complete record: rejected, because `checked.log` then claims a complete check that didn't run. [seen: the 0-second records of 2026-11-26 and 2026-11-29]

## Decisions
- The owner, 2026-11-30, fork 1: "yes, adopt check on trunk's way."
- The owner, fork 2: "yes, docs can't break a test."
- The owner, on A: "agreed, settled."
- The owner, 2026-12-01, asked whether a record of tests passing could apply to other stages ("Can the record of test passing be applied similarly to review, gate, other stages to reduce redundancies?"), what other changes could skip review and need a catch, and where clean-sync-like redundancies remain; then: "yes, write them all." This job takes the result cache and the release's review of waived changes; `handoff-review-flow` takes reviews keyed by content and the catches; `tests-by-module` takes the constants lint. The cache builds on `tests-by-module`'s test file per system, which this job already follows.
- Interpreted: the paths that spend no check are those the systems map lists as no system's code, so each repo's map decides, with no separate `paperwork_paths` key.
- Interpreted: `.git/jig/checks.log` is JSON Lines, one object per run, appended and never rewritten: the format the greenfield table gives a check-run log (jig-?formats-1.0.0-greenfield, row 5), proposed there and not yet ruled, and the cheapest to read with the standard library.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": a record covers a system; skill and rule text is never waived; the files it was missing; the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
