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
Source: the owner, 2026-12-30, asked "Shorten complete checks by running tests in parallel instead of skipping them?": "Yes, in parallel".

Build after `empty-check`

## Intent
A check records what ran, at which commit, passed or failed. A job's gate runs the tests its change touches, by the systems map and by what each test imports, on the merged checkout. The complete suite runs on trunk, once per batch of merges and before a release, whole, on every core it is given. The same files are never checked twice, a change that can't break a test spends no check, and the owner's word is a record of its own.

## Done when

**The record.**
- [ ] `jig checked` records what ran at HEAD: `--part <name>…` for parts, or the complete suite. A part is a system's `tests`, per `systems.json`, or one test file the gate's list names by itself. It records a pass or a failure, the seconds jig measured, the date, and each step that did not run with its reason (`empty-check` records those in today's log), in `.git/jig/checks.log`, failed runs included. Each run's output is kept as `.git/jig/checks/<short sha>-<n>.out` and never overwritten (smoke).
- [ ] What is recorded is what ran. `jig queue --part <name>… -- <command>` runs a part's tests; `jig queue --full` takes no command and runs the repo's `check.sh --full`, and refuses to start where a file is changed or untracked, naming it. Each saves the start and end, the exit code, the output, the command, each step skipped, the cores it held and used, and the tree's hash (below) as the run starts. `jig checked` reads that: the exit code decides pass or fail, and it refuses when no finished run is there or the tree has changed since it started (smoke, one case each). A part's command is the repo's own, named in its `AGENTS.md`, until `system-check` has jig run the files itself, and wherever jig reuses a part it prints that command beside the commit.
- [ ] A record counts for a commit only when the files that ran are that commit's. `jig mark <job> gated` accepts a part by the merged checkout's hash, never by the commit alone, and `jig checked` refuses a complete run that started with a changed or untracked file (smoke: a part passed with an uncommitted fix is not accepted at the commit without it; a complete run in a dirty checkout is refused).
- [ ] A complete check counts only when the newest complete record on the same hash is a pass with no step skipped, and no part's newest result since is a failure (smoke, one case each: a failure at the same commit, and one at a later docs-only commit).
- [ ] `jig checked --owner "<the owner's words>"` records the owner accepting a partial check at HEAD. `jig status` shows it as partial, never as the last complete check, and a release still needs a real one. `jig mark <job> gated` accepts it at that commit, naming the parts not run and the parts that failed, which the trunk check then owes (smoke, one case each).

**What's owed.**
- [ ] `jig next` and `jig gate <job>` name one list: the changed systems' tests; the tests of each system whose `depends` names one of them; and each other test file a system names that imports a changed file directly (`system-check` adds those no system names). What is reached only through another file or system is left to the trunk check (smoke).
- [ ] Imports only add to that list, so a system that writes no `depends` still gets the tests that import what changed, and `jig gate` says the list holds only what the map and the imports show. jig keeps the one import reader it has (`import_edges`: Python, relative JS and TS, quoted C includes), moved to where the list and the survey may both call it, and reads the test files only. It gains one thing: a `.js` name that stands for a `.ts` file. A test counts as importing each `conftest.py` above it; what the `conftest.py` imports is left to the trunk check. A deleted file's importers are read at trunk, less any test the job deleted. An import it can't read adds nothing and stops nothing (smoke, one case each: a test in an untouched system with no `depends` anywhere, in each language; a `.js` name for a `.ts` file; a `conftest.py`; a deleted file; a file that doesn't parse).
- [ ] `rules-systems.md` says what the imports don't show, so a repo writes `depends` where it matters: a shortened path a build tool resolves (`@/x`), a name loaded while running, a program the test starts, a C source file behind a header, and a language jig doesn't read.
- [ ] `jig gate <job>` prints the quick `check.sh` and that list, to run on the merged checkout, and `jig mark <job> gated` accepts the parts' records. `jig queue` on the quick `check.sh` saves its result with the tree it ran on, in `.git/jig`, which every worktree shares: the newest result for each tree, which the stop hook reads and writes too. The hook's `check-failed`, which decides whether a turn may end, stays its own. `jig mark <job> gated` refuses without a pass on the gate checkout's tree; a complete check recorded there counts as the quick one on the same tree (smoke, one case each). The list goes by a system's `code` and `tests`, not its page. A system's subsystems, when only its own code changed, are named as left to the trunk check.
- [ ] No gate passes on nothing. The gate owes the complete check instead, and says which file or system is why, when a changed system names no tests, when a changed code file is in no system, or when the list is empty and the change isn't only in paths that spend no check. Any other changed file in no system is named as left to the trunk check. A part that names no tests is never started or recorded. A repo with no `check.sh` owes no check at all, as `empty-check` has it, and the gate says so only when trunk has none either: a job that removes trunk's `check.sh` is refused at the gate, naming the file (smoke, one case each).
- [ ] The complete suite runs on trunk: `jig next` names the trunk check as the hubnode's step while any merge since the last complete check is owed one, and `jig release` refuses until trunk's tip has it (as `batch_merges` does today, now for every merge) (smoke).
- [ ] That step says how many merges the one check covers. Every merge shares it, so no repo has to choose batching or be nudged to: `--batch` goes, with its mark, its `Check: batch` line and its text (smoke).
- [ ] A change that can't break a test spends no check. Its paths are this list, except a file some system's `code` or `tests` claims:
  - jig's own records: everything under `.jig/project/`, handoff notes, deferred files, decision records and ideas, retros;
  - pages and pictures: `.md` files and images under `docs/`, the root `README.md` and `CHANGELOG.md`. Any other file under `docs/` counts, a schema a test reads among them.

  A page a test reads is listed in its system's `tests`, so a change to it runs that system's part. It is an input, never printed as a test to run, and a system that lists only pages names no tests. `rules-systems.md` says so to every repo; here they are `docs/grants.md` and `docs/glossary.md`.

  A tip that differs from a checked commit only in those keeps the check, needing only the quick `check.sh`. `jig gate`, `jig mark gated`, `jig merge` and `jig release` all accept it, so a job gated before such a commit merges on the owner's word with no re-check but the quick one, and no `gated --same-as`. Where the tip adds more to the gated commit than its handoff note and deferred file, `jig merge` refuses until the quick check has passed on the tip's tree, and prints the command and where to run it (smoke, each: a tip that adds only the note merges).
- [ ] `jig merge` takes the job's tip when it differs from the gated commit only in such paths. A gated commit behind the tip carrying a reserved number is credited to its job, so R6 never refuses the job's own merge (smoke).
- [ ] `jig release` reads the record: a complete check at trunk's tip, or at a tip changed only in such paths, is enough. This repo's `release.sh` runs no suite (smoke; `release.sh` reviewed).
- [ ] `jig queue --full` refuses outside a gate checkout (`gate-<job>`) or a detached check worktree (`check-<name>`), naming the checker (smoke).

**The same files are never checked twice.**
- [ ] The record of every part and every complete check carries one hash, taken from the checkout it ran in: the path, mode and content of every file git would commit from there, untracked ones included, as the stop hook already reads the tree, less the paths above that spend no check. A `JIG_` variable is in it too, except those jig sets or reads itself (the queue's, `JIG_SKIPPED`, `JIG_PYTHON`, `JIG_PATHS`, `JIG_CONFIG`), which differ from one session to the next. It asks the map nothing about what depends on what (smoke, one case each: a code file, a mode, an untracked file, `systems.json`, `cites.json` and a page a system's `tests` names change it; a page nothing names, jig's own records and another `JIG_PYTHON` don't).
- [ ] A part or a complete check that has passed on a hash isn't asked for again on it, in whichever checkout: a worker's run counts at the gate when trunk hasn't moved, and a complete run at a gate counts for trunk once that job merges, unless the merge writes a file the hash counts, as `derive.sh` may (smoke, both).
- [ ] The quick `check.sh` is kept by its tree instead: every file git would commit from the checkout, pages and jig's records included, as the stop hook already keeps it, since the quick part is where a page is checked. A worker's run on an unchanged tree reads that record. A complete check runs the quick part, so it saves its tree the same way and counts as the quick one on that tree only (smoke: a commit that changes only a page, and breaks the quick check, is refused at the gate, after a complete pass there too).
- [ ] The newest result wins, for all three: a part or a complete check on its hash, and the quick check on its tree. Each counts only when its newest result there is a pass with no step skipped, whoever ran it, the stop hook included, which gives `check.sh` a `JIG_SKIPPED` file of its own. Where a tool is missing for an optional step, `jig checked --owner` accepts the quick check without it, at the gate and at the tip a merge asks about. A part's failure ends a complete pass on that hash too, until the part or the complete check passes there again (smoke, one case each: a newer failure and a newer skipped step, for a part, a complete check and the quick check through `jig queue`; after either on a tree that had passed, the next stop runs the check again; a stop whose check fails or skips a step leaves no pass; a failure saved in one worktree ends a pass on the same tree from another; and a part's failure after a complete pass).
- [ ] That hash is one function. A later spec may add to the paths or changes that spend no check, and none writes a second hash.
- [ ] jig names what is still to run and the checker runs it: `jig checked` records, and never runs a check. `jig gate`, `jig next` and evidence for a note leave out each part that has passed, naming it and the commit it passed at, and `jig mark <job> gated` accepts it (smoke).
- [ ] jig's docs say what the hash can't see: a file git ignores, an environment variable but for a `JIG_` one that jig neither sets nor reads, and anything outside the repo, such as a tool's version. A part is run again whenever someone asks for it, whatever is recorded.
- [ ] The complete check runs the whole of `check.sh --full`, after a failure too. Nothing in it is left out for having passed on other files.

**A run says how many cores it used.**
- [ ] `jig queue` measures the processor time of the command and what it started, over the time it took, from the standard library's `os.times()`. Held is the `JIG_QUEUE_WIDTH` the run was given at its start. At the end of a run of a minute or more it prints one line, "held 10 cores, used 1.0 on average", and the record keeps both numbers; a section inside a run (`--token`) prints none. Where the system reports no such time, it says nothing (smoke: a busy command reports more than one that sleeps, the minute shortened by a test setting).
- [ ] `jig status` shows both numbers on the last complete check. `jig survey` says when the newest two complete checks each held three cores or more and used under 1.2: "jig saw about one core in use in the last two complete checks: if the test runner can run side by side, pass it `$JIG_QUEUE_WIDTH`". It is a line to read, and stops nothing (smoke, one case each: two slow runs, one slow and one not).
- [ ] The template's `check.sh` and `rules-workflow.md` (The queue) show the runner's own option taking `$JIG_QUEUE_WIDTH`. jig splits no suite itself. `docs/queue.md` says what the number leaves out: work in a container, a build daemon or a server, and a program its parent didn't wait for.

**Every part.**
- [ ] `rules-workflow.md` (Two levels of check, the Workflow table), `rules-release.md`, the hubnode, worker and checker skills, `docs/workflows.md`, `docs/reviews.md`, `docs/release.md` and `docs/commands.md` describe the above. FLOWS: Job is `spec ⇢ work ⇢ review-work → handoff → gate → merge`, and Batch triggers on any merge owed a check.
- [ ] `marketing/FEATURES.md` has rows for part records and the trunk check, the list read from imports, no second check of the same files, and the cores a run used, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The gate runs the tests the change touches, and the complete suite runs once per batch. Both follow today's rules, since this job changes them.

**From the 0.20.0 retro** (the owner, 2026-12-05: "take the triage's recommendations"):
- [ ] The batch paragraph in `rules-workflow.md` and the `AGENTS.md` template run the complete check through `jig queue`, never a bare `check.sh --full`.

## Out of scope
- Making this repo's suite itself faster: `tests-by-module`'s stock setups.
- Making another repo's tests run side by side: that repo's own job. jig shows it the need.
- Reviews and the handoff, and the release's review of skipped steps: `handoff-review-flow`.
- Running the list by a command jig knows: `system-check`.
- The machine's queue: `queue-machine-wide`.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: `cmd_checked`, `cmd_gate`, `cmd_mark`, `cmd_merge`, `cmd_release`, `cmd_queue`, `import_edges`, `jig status`, `jig survey`, `jig next`, FLOWS, R6
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-release.md`, `rules-jobs.md`, `rules-handoff.md`, `rules-systems.md`
- `plugin/scripts/check.sh` (the stop hook: what it saves)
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
- Rerun the complete suite on trunk before every release regardless of records: rejected by the owner, 2026-12-01, asking that "every case of over-checking and over-testing" be caught. One complete check at trunk's tip stands for the release. [seen: the 33-minute pre-release check after three batch-gated merges]
- Leave out of a complete check each test whose inputs haven't changed, by the map or by what each test imports: rejected by the owner, 2026-12-30, "Yes, in parallel", on a replay of four repos' recent merges. The map can't say it: three of the four leave `depends` unwritten in most systems or all, so a stale pass would be reused. Imports can't either: with files that aren't code and tests that start programs counted, a batch of five merges still reran 92 to 100% of the tests, and one merge 54 to 90%, on average. [seen: the replay]
- Read the `paths` of a `tsconfig.json`: rejected, since in the one repo that leans on them they would have added a test in at most 3 of 54 merges, for a reader of comments, `extends` and `baseUrl`. [seen: the same replay]
- The list from `depends` alone: rejected, since in the largest repo, which writes none, it missed a test that imports a changed file in 121 of 136 merges. With imports read, a job there runs a median 48% of the test files, for 23% without. [seen: the same replay]
- jig splits the tests over the cores itself: rejected, since each runner has its own option for it and only the repo knows whether its tests can run side by side. [the hubnode's reasoning]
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
- The owner, 2026-12-30, shown that skipping saves almost nothing once it is safe, that one repo's complete check runs its server tests on one core of ten, and that "an unchanged copy of the code would still never be checked twice" while leaving some tests out of a complete check on changed code goes; asked "Shorten complete checks by running tests in parallel instead of skipping them?": "Yes, in parallel".
- Interpreted: the batching nudge is not built as its own piece. It would teach `jig gate` to offer a choice this job removes, since every merge here shares the one trunk check. Its config key goes with it.
- Interpreted: every file counts in the hash but the paths that spend no check, so no gap in the map can reuse a stale pass. The cost: after a sync that brings code in, a gate runs the job's whole list again. The owner's answer was about complete checks; this follows it at the gate, since the map and the imports are no surer there.
- The owner, 2026-12-30, on "Each job tests only what it touched": "yes".
- The owner, 2026-12-30, asked whether to build this wave without reusing old results: "Keep reuse in". What is kept is reuse on the same files. The owner's later answer, above, ends the rest for complete checks; ending it at the gate is interpreted, above.
- Interpreted: `jig checked --rerun`, which counted a failed complete run and a rerun of its failed parts as one pass, is dropped. A check that stops at its first failure never ran what came after, so the pair could call complete a suite that didn't finish. The narrow-failure report it answered is answered by where the complete check runs: a gate's failure costs a rerun of the job's list, not of the whole suite, unless that gate owes the complete check. A failed trunk check runs whole again, on every core it is given.
- Interpreted: a changed file in no system, beside code the gate does test, is left to the trunk check, as the owner's fork 1 leaves a system reached only through another.
- Interpreted: this repo's tests are sections of one shell suite that import nothing, so its list comes from `depends`, which its map writes in full. Its suite already runs its sections side by side.
- Interpreted: a crowded machine gives a run fewer cores than it could use, so jig prints the numbers for every long run and calls out a repo only on two in a row under 1.2. [seen: four busy programs averaged 1.3 on a loaded machine]
- Interpreted: the release's review of waived changes moved to `handoff-review-flow`, whose routes write the waived list it reads; here it would have had nothing to read.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": a record covers a system; skill and rule text is never waived; the files it was missing; the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
