---
id: 01MA26XHVKCRXGWP2V3DKH2164
kind: spec
target: this
change: new
destination: .jig/project/specs/check-records.md
source: the owner, jig hubnode session, 2026-11-30 (staged as check-records.md)
joined-from: 01MA2X43RCJDBZ51PVZGJG2XGJ, 01MA2X443Z41BN435ZTQQ8584X, 01MA2X44FMK8RE2XDW7RF3YZSJ, 01MB4KDVZXC1D8AJHZ5WN73BCR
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
Source: the owner, 2026-12-30: "/jig:stage a spec to `jig` for nudging the batch choice" (staged as nudge-batch-at-gate.md)

Build after `empty-check`

## Intent
A check records what ran, at which commit, passed or failed. A job's gate runs the tests of the systems its change touches, on the merged checkout. The complete suite runs on trunk, once per batch of merges and before a release. A change that can't break a test spends no check, and the owner's word is a record of its own.

## Done when

**The record.**
- [ ] `jig checked` records what ran at HEAD: `--part <system>…` for parts (a system's `tests`, per `systems.json`), or the complete suite. It records a pass or a failure, the seconds jig measured, the date, and each step that did not run with its reason (`empty-check` records those in today's log), in `.git/jig/checks.log`, failed runs included. Each run's output is kept as `.git/jig/checks/<short sha>-<n>.out` and never overwritten (smoke).
- [ ] What is recorded is what ran. `jig queue --part <system>… -- <command>` runs a part's tests; `jig queue --full` takes no command and runs the repo's `check.sh --full`, and refuses to start where a file is changed or untracked, naming it. Each saves the start and end, the exit code, the output, the command, each step skipped and the hash of the inputs as the run starts. `jig checked` reads that: the exit code decides pass or fail, and it refuses when no finished run is there or the tree has changed since it started (smoke, one case each). A part's command is the repo's own, named in its `AGENTS.md`, until `system-check` has jig run the files itself, and wherever jig reuses a part it prints that command beside the commit.
- [ ] A record counts for a commit only when the tree that ran is that commit's. `jig mark <job> gated` accepts a part by its inputs' hash on the merged checkout, never by the commit alone, and `jig checked` refuses a complete run that started with a changed or untracked file (smoke: a part passed with an uncommitted fix is not accepted at the commit without it; a complete run in a dirty checkout is refused).
- [ ] A complete check counts only when the newest complete record, among that commit and every commit that differs from it only in paths that spend no check, is a pass with no step skipped (smoke, one case each: a failure at the same commit, and one at a later docs-only commit).
- [ ] `jig checked --owner "<the owner's words>"` records the owner accepting a partial check at HEAD. `jig status` shows it as partial, never as the last complete check, and a release still needs a real one. `jig mark <job> gated` accepts it at that commit, naming the parts not run, which the trunk check then owes (smoke).

**What's owed.**
- [ ] `jig next` and `jig gate <job>` name one list, from the systems map: the changed systems' tests, then those of the systems that depend on them directly. A system reached only through another is left to the trunk check (smoke).
- [ ] `jig gate <job>` prints the quick `check.sh` and that list, to run on the merged checkout, and `jig mark <job> gated` accepts the parts' records. `jig queue` on the quick `check.sh` saves its result with the tree it ran on, where the stop hook's is kept, and `jig mark <job> gated` refuses without a pass on the gate checkout's tree; a complete check recorded there counts as the quick one (smoke, one case each). The list goes by a system's `code` and `tests`, not its page. A system's subsystems, when only its own code changed, are named as left to the trunk check.
- [ ] No gate passes on nothing. The gate owes the complete check instead, and says which file or system is why, when a changed system names no tests, when a changed code file is in no system, or when the list is empty and the change isn't only in paths that spend no check. Any other changed file in no system is named as left to the trunk check. A part that names no tests is never started or recorded. A repo with no `check.sh` owes no check at all, as `empty-check` has it, and the gate says so only when trunk has none either: a job that removes trunk's `check.sh` is refused at the gate, naming the file (smoke, one case each).
- [ ] The complete suite runs on trunk: `jig next` names the trunk check as the hubnode's step while any merge since the last complete check is owed one, and `jig release` refuses until trunk's tip has it (as `batch_merges` does today, now for every merge) (smoke).
- [ ] That step says how many merges the one check covers. Every merge shares it, so no repo has to choose batching or be nudged to: `--batch` goes, with its mark, its `Check: batch` line and its text (smoke).
- [ ] A change that can't break a test spends no check. Its paths are this list, except a file some system's `code` or `tests` claims:
  - jig's own records: everything under `.jig/project/`, handoff notes, deferred files, decision records and ideas, retros;
  - pages and pictures: `.md` files and images under `docs/`, the root `README.md` and `CHANGELOG.md`. Any other file under `docs/` counts, a schema a test reads among them.

  A page a test reads is listed in its system's `tests`, so a change to it runs that system's part. It is an input, never printed as a test to run, and a system that lists only pages names no tests. `rules-systems.md` says so to every repo; here they are `docs/grants.md` and `docs/glossary.md`.

  A tip that differs from a checked commit only in those keeps the check, needing only the quick `check.sh`. `jig gate`, `jig mark gated`, `jig merge` and `jig release` all accept it, so a job gated before such a commit merges on the owner's word with no re-check and no `gated --same-as` (smoke).
- [ ] `jig merge` takes the job's tip when it differs from the gated commit only in such paths. A gated commit behind the tip carrying a reserved number is credited to its job, so R6 never refuses the job's own merge (smoke).
- [ ] `jig release` reads the record: a complete check at trunk's tip, or at a tip changed only in such paths, is enough. This repo's `release.sh` runs no suite (smoke; `release.sh` reviewed).
- [ ] `jig queue --full` refuses outside a gate checkout (`gate-<job>`) or a detached check worktree (`check-<name>`), naming the checker (smoke).

**Results reused by their inputs.**
- [ ] A part's pass is recorded with a hash of its inputs, taken from the checkout it runs in. The inputs are the path, mode and content of every file git would commit from that checkout, untracked ones included, as the stop hook already reads the tree, less two kinds: the paths above that spend no check, and a file claimed only by systems this part can't reach. What a part reaches starts with its own system, then adds the parent, the subsystems and the `depends` of every system reached, until nothing is added. Claimed is by `code` or by `tests`, so a dependency's shared test helper counts. `systems.json` counts by its keys outside `systems` and the entries of the systems reached: a change to any other entry matters only by which files it claims, which the hash shows already. `cites.json` counts by the rows `system-check` names, once it is built (smoke, one case each: a file of the system, its parent, a subsystem, a dependency, a dependency's parent, a dependency's tests and no system changes the hash, as do a mode change, an untracked file and a reached system's own entry; a file of an unreached system, or its entry, doesn't).
- [ ] So any changed file that puts a part on the gate's list changes that part's hash (smoke, over every file and part of a small map).
- [ ] A part with a `tests` entry that matches no file, a section of a larger suite, reaches every system. A `JIG_` variable other than the queue's own is an input too (smoke).
- [ ] A part is reused only when its newest record on the same inputs is a pass with no step skipped. A newer failure, or a pass that skipped a step, ends the reuse of every older one (smoke, one case each).
- [ ] That hash is one function. A later spec may add an input to it, and none writes a second.
- [ ] jig names the parts still to run and the checker runs them: `jig checked` records, and never runs a check. `jig gate`, `jig next`, a rerun after a sync and evidence for a note leave out each part that may be reused, naming it and the commit it passed at, and `jig mark <job> gated` accepts it (smoke).
- [ ] jig's docs say what the hash can't see: a dependency the map leaves out, a file git ignores, an environment variable other than jig's, and anything outside the repo, such as a tool's version. A part is run again whenever someone asks for it, whatever is recorded.
- [ ] The quick `check.sh` is kept by the whole working tree, the way the stop hook already keeps it, so a worker's run on an unchanged tree reads that record (smoke).
- [ ] The complete check on trunk runs the whole of `check.sh --full`, after a failure too. `system-check`, built next, lets a repo's own `check.sh` leave out what already passed on the same inputs.

**Every part.**
- [ ] `rules-workflow.md` (Two levels of check, the Workflow table), `rules-release.md`, the hubnode, worker and checker skills, `docs/workflows.md`, `docs/reviews.md`, `docs/release.md` and `docs/commands.md` describe the above. FLOWS: Job is `spec ⇢ work ⇢ review-work → handoff → gate → merge`, and Batch triggers on any merge owed a check.
- [ ] `marketing/FEATURES.md` has rows for part records and the trunk check, and results reused by their inputs, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The gate runs the tests the change touches, and the complete suite runs once per batch. Both follow today's rules, since this job changes them.

**From the 0.20.0 retro** (the owner, 2026-12-05: "take the triage's recommendations"):
- [ ] The batch paragraph in `rules-workflow.md` and the `AGENTS.md` template run the complete check through `jig queue`, never a bare `check.sh --full`.

## Out of scope
- Making the suite itself faster: `tests-by-module`'s stock setups.
- Reviews and the handoff, and the release's review of skipped steps: `handoff-review-flow`.
- Running one system's tests by a command jig knows, and the complete check reusing parts: `system-check`.
- The machine's queue: `queue-machine-wide`.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: `cmd_checked`, `cmd_gate`, `cmd_mark`, `cmd_merge`, `cmd_release`, `cmd_queue`, `jig status`, `jig next`, FLOWS, R6
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-release.md`, `rules-jobs.md`, `rules-handoff.md`, `rules-systems.md`
- `plugin/skills/hubnode`, `worker`, `checker` (their `SKILL.md`)
- `.jig/process/scripts/release.sh`, `check.sh`, and the template's `plugin/templates/jig/process/scripts/check.sh`
- `.jig/product/systems.json`
- `AGENTS.md`, and the template's `plugin/templates/AGENTS.md`
- `tests/` (the systems' test files)
- `docs/workflows.md`, `docs/reviews.md`, `docs/release.md`, `docs/commands.md`, `docs/jobs.md`, `docs/queue.md`, `docs/systems.md`, `docs/glossary.md` (Batch), `marketing/FEATURES.md`
- `plugin/skills/release`

## Alternatives considered
- A complete check at every gate, as today: rejected by the owner's fork 1, check-on-trunk's way. [seen]
- Exempt small changes by line count: rejected, since size doesn't predict breakage. A 3-line regex change was what lint caught. [seen: the evidence-strikes report]
- Rerun the complete suite on trunk before every release regardless of records (one complete check at trunk's tip stands for the release here, and `system-check` lets it reuse parts): rejected by the owner, 2026-12-01, asking that "every case of over-checking and over-testing" be caught. Nearly every part had already passed on its job's branch, and only inputs that changed need rerunning. [seen: the 33-minute pre-release check after three batch-gated merges]
- Keep the owner's word as a forced complete record: rejected, because `checked.log` then claims a complete check that didn't run. [seen: the 0-second records of 2026-11-26 and 2026-11-29]

## Decisions
- The owner, 2026-11-30, fork 1: "yes, adopt check on trunk's way."
- The owner, fork 2: "yes, docs can't break a test."
- The owner, on A: "agreed, settled."
- The owner, 2026-12-01, asked whether a record of tests passing could apply to other stages ("Can the record of test passing be applied similarly to review, gate, other stages to reduce redundancies?"), what other changes could skip review and need a catch, and where clean-sync-like redundancies remain; then: "yes, write them all." This job takes the result cache; `handoff-review-flow` takes reviews keyed by content, the catches and the release's review of waived changes; `tests-by-module` takes the constants lint.
- Interpreted: the paths that spend no check are a fixed list, not whatever no system claims, since a lockfile or a shared test helper is in no system and can break every test. No separate `paperwork_paths` key. The owner's "docs can't break a test" holds for each page no test reads.
- Interpreted: `.git/jig/checks.log` is JSON Lines, one object per run, appended and never rewritten: the format the greenfield table gives a check-run log (jig-?formats-1.0.0-greenfield, row 5), proposed there and not yet ruled, and the cheapest to read with the standard library.
- The owner, 2026-12-30, on a wave of the work that speeds up checks, ahead of the build wave: "it's goal is to build everything that could speed up checks". It is built before `tests-by-module`, which the owner left in the build wave the same day: "I think we can leave this in the build wave". So it takes that spec's item on which tests a change runs.
- The owner, 2026-12-30, agreed that this spec and `system-check` keep one way to remember results, not two. It is this spec's: one log, one hash. `system-check` adds a command to it.
- Interpreted: the batching nudge is not built as its own piece. It would teach `jig gate` to offer a choice this job removes, since every merge here shares the one trunk check. Its config key goes with it.
- Interpreted: every file counts in a part's hash unless the map shows it can't matter, so a mistake in the rule or a gap in the map costs a rerun, not a missed failure, and a repo lists nothing new for its runner and shared helpers. What stays unseen is a dependency the map leaves out between two claimed files.
- The owner, 2026-12-30, on "Each job tests only what it touched": "yes".
- The owner, 2026-12-30, asked whether to build this wave without reusing old results: "Keep reuse in".
- Interpreted: `jig checked --rerun`, which counted a failed complete run and a rerun of its failed parts as one pass, is dropped. A check that stops at its first failure never ran what came after, so the pair could call complete a suite that didn't finish. The narrow-failure report it answered is answered by `system-check`: running the complete check again leaves out each system that has passed on the same inputs, and a failure two or more systems shared is sorted out on the next run.
- Interpreted: a changed file in no system, beside code the gate does test, is left to the trunk check, as the owner's fork 1 leaves a system reached only through another.
- Interpreted: this repo gains the shorter gate and the one trunk check, and little reuse: its tests are sections of one suite that runs the whole built `jig.py`, so any code change reruns every part. Repos whose tests are separate files gain the reuse.
- Interpreted: the release's review of waived changes moved to `handoff-review-flow`, whose routes write the waived list it reads; here it would have had nothing to read.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": a record covers a system; skill and rule text is never waived; the files it was missing; the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
