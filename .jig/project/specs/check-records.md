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
Source: the owner, 2026-12-30, on this spec rerunning a complete check whole after a failure, and a job's whole list after a sync: "wait why? we specifically designed against this"; "this feels fucking backwards from what i've been asking for". Then, asked whether a narrow rerun also clears a release: "Full run for a release, everything else should be minimized thats the whole point of this work. DO NOT try to add that back in again."

Build after `empty-check`

## Intent
A check records what ran, at which commit, passed or failed. A job's gate runs the tests its change touches, by the systems map and by what each test imports, on the merged checkout. The complete suite runs on trunk, once per batch of merges, on every core it is given. After a failure, a fix or a sync, only what failed and what the new code touches runs again. A release alone needs a run of everything. A change that can't break a test spends no check, and the owner's word is a record of its own.

## Done when

**The record.**
- [ ] jig remembers each test by its name: its path, or its entry in a system's `tests`. Two commands run tests and save what happened: `jig queue --part <name>… -- <command>` runs the named systems' or files' tests, and `jig queue --full`, which takes no command, runs the repo's `check.sh --full`. A `tests` glob names test files: a helper needs no entry, since the tests that import it are found, and a file that isn't code is an input, like a page. `rules-systems.md` says so. A part's command is the repo's own, named in its `AGENTS.md`, until `system-check` has jig run the files itself.
- [ ] Each run is in `.git/jig/checks.log`, which every worktree shares: its start and end, the exit code, the seconds, the date, the command, the tests it ran, those that passed, each optional step skipped with its reason, the cores it held and used, and the tree it ran on. Its output and its passed file are kept under `.git/jig/checks/`, never overwritten. A run with a start and no end didn't pass, and of those only a complete check's passed file is read (smoke, one case each: a pass, a failure, a run killed half way).
- [ ] The tree is a git tree: every file git would commit from the checkout, untracked ones included, as the stop hook already reads it. The record holds the value of each `JIG_` variable too, except those jig sets or reads itself (the queue's, `JIG_SKIPPED`, `JIG_PASSED`, `JIG_PYTHON`, `JIG_PATHS`, `JIG_CONFIG`), and a pass with another value doesn't count (smoke, one case each: an untracked file, a mode, a variable).
- [ ] The test runner says what passed. Both commands give their command a file, named in `JIG_PASSED`: the runner leaves out each test the file holds, and adds each test as it passes. A test that failed, was never reached or isn't written there didn't pass, so a run that stops at its first failure is safe. What the file holds at a run's start is what that run carried, and it stays passed whatever the run adds. The file starts only with passes written to such a file, by a runner or by `jig check`, so for a runner that never writes it always starts empty. A run whose file starts and ends empty passes all its tests when it exits 0 and none when it doesn't. In a run that exits 0, a test the runner didn't name, having named others, has no result: neither a pass nor a failure (smoke, one case each).
- [ ] `jig checked` reads the newest run and records its result; it never takes a caller's word for one, and refuses when no run is there. A test that a change made during the run touches didn't pass, and a complete run whose files changed while it ran is no pass (smoke, one case each).
- [ ] A complete check counts at a commit when the newest complete run on the same files, paths that spend no check aside, passed, and no test's newest run on those files is a failure (smoke, one case each: a failure at the same commit, one at a later docs-only commit, and one that passed again).
- [ ] `jig queue --full` runs only in the trunk check's own worktree (`check-<name>`), refuses to start where a file is changed or untracked, naming it, and names the checker where it refuses (smoke).
- [ ] `jig checked --owner "<the owner's words>"` records the owner accepting a partial check at HEAD. `jig status` shows it as partial, never as the last complete check, and a release still needs a real one. `jig mark <job> gated` accepts it at that commit, naming the tests not run and those that failed, which the trunk check then owes (smoke, one case each).

**What's owed.**
- [ ] `jig next` and `jig gate <job>` name one list: the tests the job's change touches (below), less those with a pass that counts. `system-check` adds the test files no system names. What is reached only through another file or system is left to a later complete check (smoke).
- [ ] Imports only add to that list, so a system that writes no `depends` still gets the tests that import what changed, and `jig gate` says the list holds only what the map and the imports show. jig keeps the one import reader it has (`import_edges`: Python, relative JS and TS, quoted C includes), moved to where the list and the survey may both call it, and reads the test files only. It gains one thing: a `.js` name that stands for a `.ts` file. A test counts as importing each `conftest.py` above it; what the `conftest.py` imports is left to a later complete check. A deleted file's importers are read at trunk, less any test the job deleted. An import it can't read adds nothing and stops nothing (smoke, one case each: a test in an untouched system with no `depends` anywhere, in each language; a `.js` name for a `.ts` file; a `conftest.py`; a deleted file; a file that doesn't parse).
- [ ] `rules-systems.md` says what the imports don't show, so a repo writes `depends` where it matters: a shortened path a build tool resolves (`@/x`), a name loaded while running, a program the test starts, a C source file behind a header, and a language jig doesn't read.
- [ ] `jig gate <job>` prints the quick `check.sh` and that list, to run on the merged checkout, and `jig mark <job> gated` accepts their records. `jig queue` on the quick `check.sh` saves its result with the tree it ran on, in `.git/jig`, which every worktree shares: the newest result for each tree, which the stop hook reads and writes too. The hook's `check-failed`, which decides whether a turn may end, stays its own. `jig mark <job> gated` refuses without a pass on the gate checkout's tree; a complete check on the same tree counts as the quick one (smoke, one case each). The list goes by a system's `code` and `tests`, not its page. A system's subsystems, when only its own code changed, are named as left to a later complete check.
- [ ] A gate never owes the complete check. It owes the quick `check.sh` and the list, however short, and names what the list has no test for, as left to the next complete check that starts empty, or to the release: a changed system that names no tests, and a changed file in no system that no test imports. A run that names no tests is never started or recorded. A repo with no `check.sh` owes no check at all, as `empty-check` has it, and the gate says so only when trunk has none either: a job that removes trunk's `check.sh` is refused at the gate, naming the file (smoke, one case each).
- [ ] The complete suite runs on trunk: `jig next` names the trunk check as the hubnode's step while any merge since the last complete check is owed one. `jig release` refuses until there is a complete check that ran everything (below) (smoke).
- [ ] That step says how many merges the one check covers. Every merge shares it, so no repo has to choose batching or be nudged to: `--batch` goes, with its mark, its `Check: batch` line and its text (smoke).
- [ ] A change that can't break a test spends no check. Its paths are this list, except a file some system's `code` or `tests` claims:
  - jig's own records: everything under `.jig/project/`, handoff notes, deferred files, decision records and ideas, retros;
  - pages and pictures: `.md` files and images under `docs/`, the root `README.md` and `CHANGELOG.md`. Any other file under `docs/` counts, a schema a test reads among them.

  A page a test reads is listed in its system's `tests`, so a change to it runs that system's tests. It is an input, never printed as a test to run, and a system that lists only pages names no tests. `rules-systems.md` says so to every repo; here they are `docs/grants.md` and `docs/glossary.md`.

  A tip that differs from a checked commit only in those keeps the check, needing only the quick `check.sh`. `jig gate`, `jig mark gated`, `jig merge` and `jig release` all accept it, so a job gated before such a commit merges on the owner's word with no re-check but the quick one, and no `gated --same-as`. Where the tip adds more to the gated commit than its handoff note and deferred file, `jig merge` refuses until the quick check has passed on the tip's tree, and prints the command and where to run it (smoke, each: a tip that adds only the note merges).
- [ ] `jig merge` takes the job's tip when it differs from the gated commit only in such paths. A gated commit behind the tip carrying a reserved number is credited to its job, so R6 never refuses the job's own merge (smoke).
- [ ] `jig release` alone asks for a run of everything: the newest complete check, passed, that carried no test over and skipped no step, at trunk's tip or at a tip changed since only in such paths. The batch's own trunk check is that run when it passed first time. This repo's `release.sh` runs no suite (smoke, one case each: a complete check that carried some tests over, one whose file held every test at its start, one that skipped a step, and one that ran everything; `release.sh` reviewed). `--force`, on the owner's word, still releases past an owed check and says so in the commit, as now.

**Only what failed or was touched runs again.**
- [ ] One function says which tests a change touches, and everything here asks it: a job's list, a kept pass, and what a complete check carries. A change touches:
  - for a system's code, a subsystem's included: that system's tests, the tests of each system whose `depends` names it, and each test file that imports the changed file directly;
  - for a code file in no system: each test file that imports it directly;
  - for a test file or a test helper: itself where it is a test, and each test file that imports it;
  - for any other file in a system's `tests` (a page, a fixture): that system's tests;
  - for a moved pin: what a change to the files its row's `guards` name in `.jig/product/cites.json` would. A row with no `guards` touches none.

  (smoke, one case each)
- [ ] A test's pass counts on the files in front of jig unless what changed between the two trees touches it, and its newest run that isn't touched decides, so a failure ends an earlier pass until the test passes again. A failure on another job's code that touches the test says nothing here. A pass whose tree git has cleaned away counts for nothing; a failure still ends what came before it (smoke, one case each).
- [ ] So, in whichever checkout: on the same files nothing runs again; after a sync, a gate runs only those of the job's tests the incoming code touches; after a fix, it runs what failed and what the fix touches. `jig queue --part` starts its passed file with the tests that count, so one failure among ten runs one. A test added to a system's `tests` later has no pass until it runs (smoke, one case each).
- [ ] A complete check starts with an empty passed file, so it runs everything, in parallel. The one exception is after one that doesn't count: it failed, it never finished, or a test has failed on its files since. Then it starts with the tests that check's own file held at its end, what it carried included, that still count by the rule above. It adds each test whose newest run since on trunk's very files, paths that spend no check aside, is a pass in a run that skipped no step: a fix's own gate, most often. No other pass from a job's worktree is carried, nor a name that is neither a file, an entry in a system's `tests` nor a system's `check`. `--again` starts it empty all the same, for a release whose check failed (smoke, one case each: a failure and its fix; a second failure in which nothing new passes; a fix that touches a test that had passed; a fix whose test passed at its gate; a failure at the checked commit and a fix that touches no test; a pass in another job's worktree, with the fix unmerged and with the break unsynced; a check killed half way; `--again`).
- [ ] What `check.sh` does beside its tests runs again. A slow step the repo names in a system's `tests`, a firmware build say, is left out like a test (smoke).
- [ ] A complete check that carried tests clears its batch like any other. Its record says which tests it carried and from which commit, `jig status` shows that, and only `jig release` asks for more.
- [ ] A runner that never writes to the file costs its repo a whole rerun. When such a check fails, jig says so in one line and points at `docs/queue.md`, which shows the few lines it takes in a shell loop and in pytest, side by side runs included. The template's `check.sh` has the loop, and this repo's `tests/smoke.sh` does it by section (smoke).
- [ ] A skipped optional step holds up nothing but a release. The quick check, a gate and the trunk check count without it, the merge and the stop hook too, and each says what was skipped and why. `jig mark <job> gated` no longer refuses such a run (smoke, one case each).
- [ ] The quick `check.sh` is kept by its tree: every file git would commit from the checkout, pages and jig's records included, since the quick part is where a page is checked. A run on an unchanged tree reads that record, the newest result there decides, and a pass is saved only when the tree is the same at the end as at the start. A complete check that passes saves its tree the same way, since it runs the quick part (smoke, one case each: a commit that changes only a page, and breaks the quick check, is refused at the gate; an edit made during the run).
- [ ] jig names what is still to run and the checker runs it. `jig gate`, `jig next` and evidence for a note leave out each test that counts, naming the commit it passed at, and `jig mark <job> gated` accepts it (smoke).
- [ ] jig's docs say what a kept pass can't see: a tie between a test and the code that neither the map nor an import shows, a file git ignores, an environment variable but for a `JIG_` one that jig neither sets nor reads, and anything outside the repo, such as a tool's version. The next complete check that starts empty catches the first, and a release always runs everything.

**A run says how many cores it used.**
- [ ] `jig queue` measures the processor time of the command and what it started, over the time it took, from the standard library's `os.times()`. Held is the `JIG_QUEUE_WIDTH` the run was given at its start. At the end of a run of a minute or more it prints one line, "held 10 cores, used 1.0 on average", and the record keeps both numbers; a section inside a run (`--token`) prints none. Where the system reports no such time, it says nothing (smoke: a busy command reports more than one that sleeps, the minute shortened by a test setting).
- [ ] `jig status` shows both numbers on the last complete check. `jig survey` says when the newest two complete checks each held three cores or more and used under 1.2: "jig saw about one core in use in the last two complete checks: if the test runner can run side by side, pass it `$JIG_QUEUE_WIDTH`". It is a line to read, and stops nothing (smoke, one case each: two slow runs, one slow and one not).
- [ ] The template's `check.sh` and `rules-workflow.md` (The queue) show the runner's own option taking `$JIG_QUEUE_WIDTH`. jig splits no suite itself. `docs/queue.md` says what the number leaves out: work in a container, a build daemon or a server, and a program its parent didn't wait for.

**Every part.**
- [ ] `rules-workflow.md` (Two levels of check, the Workflow table), `rules-release.md`, the hubnode, worker and checker skills, `docs/workflows.md`, `docs/reviews.md`, `docs/release.md` and `docs/commands.md` describe the above. FLOWS: Job is `spec ⇢ work ⇢ review-work → handoff → gate → merge`, and Batch triggers on any merge owed a check.
- [ ] `marketing/FEATURES.md` has rows for part records and the trunk check, the list read from imports, reruns of only what failed or was touched, and the cores a run used, before the code.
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
- `.jig/process/scripts/release.sh`, `check.sh`, and the template's `plugin/templates/jig/process/templates/check.sh`
- `.jig/product/systems.json`
- `AGENTS.md`, and the template's `plugin/templates/AGENTS.md`
- `docs/workflows.md`, `docs/reviews.md`, `docs/release.md`, `docs/commands.md`, `docs/jobs.md`, `docs/queue.md`, `docs/systems.md`, `docs/glossary.md` (Batch), `marketing/FEATURES.md`
- `plugin/skills/release`
- `tests/` (the systems' test files, and the passed list, by section, in `tests/smoke.sh`)

## Alternatives considered
- A complete check at every gate, as today: rejected by the owner's fork 1, check-on-trunk's way. [seen]
- Exempt small changes by line count: rejected, since size doesn't predict breakage. A 3-line regex change was what lint caught. [seen: the evidence-strikes report]
- Rerun the complete suite on trunk before every release regardless of records: rejected by the owner, 2026-12-01, asking that "every case of over-checking and over-testing" be caught. One complete check at trunk's tip stands for the release. [seen: the 33-minute pre-release check after three batch-gated merges]
- Leave out of a batch's first complete check each test whose inputs haven't changed, by the map or by what each test imports: rejected by the owner, 2026-12-30, "Yes, in parallel", on a replay of four repos' recent merges. The map can't say it: three of the four leave `depends` unwritten in most systems or all, so a stale pass would be reused. Imports can't either: with files that aren't code and tests that start programs counted, a batch of five merges still reran 92 to 100% of the tests, and one merge 54 to 90%, on average. [seen: the replay]
- Read the `paths` of a `tsconfig.json`: rejected, since in the one repo that leans on them they would have added a test in at most 3 of 54 merges, for a reader of comments, `extends` and `baseUrl`. [seen: the same replay]
- The list from `depends` alone: rejected, since in the largest repo, which writes none, it missed a test that imports a changed file in 121 of 136 merges. With imports read, a job there runs a median 48% of the test files, for 23% without. [seen: the same replay]
- jig splits the tests over the cores itself: rejected, since each runner has its own option for it and only the repo knows whether its tests can run side by side. [the hubnode's reasoning]
- Rerun a failed complete check whole, and a job's whole list after a sync: rejected by the owner, 2026-12-30: "we specifically designed against this", and of the sync, "backwards from what i've been asking for". On the replay, a fix of three files or fewer touches a median 7% of the largest repo's tests, and a sync that brings one merge has a job there run 23% of them, for 48% with its whole list. [seen: the replay]
- A gate owes the complete check where the map has a hole (a code file in no system, a system with no tests, an empty list): rejected on the owner's "everything else should be minimized". It would have sent 32 of the largest repo's 136 merges to a complete check of their own, and 10 of another's 21. [seen: the same replay]
- Keep a list of the tests that failed: rejected for a list of those that passed. A run that stops early leaves what it never reached off a failed list, and one repo has its runner's own failed list turned off. [seen]
- Keep the owner's word as a forced complete record: rejected, because `checked.log` then claims a complete check that didn't run. [seen: the 0-second records of 2026-11-26 and 2026-11-29]

## Decisions
- The owner, 2026-11-30, fork 1: "yes, adopt check on trunk's way."
- The owner, fork 2: "yes, docs can't break a test."
- The owner, on A: "agreed, settled."
- The owner, 2026-12-01, asked whether a record of tests passing could apply to other stages ("Can the record of test passing be applied similarly to review, gate, other stages to reduce redundancies?"), what other changes could skip review and need a catch, and where clean-sync-like redundancies remain; then: "yes, write them all." This job takes the result cache; `handoff-review-flow` takes reviews keyed by content, the catches and the release's review of waived changes; `tests-by-module` takes the constants lint.
- Interpreted: the paths that spend no check are a fixed list, not whatever no system claims, since a lockfile or a shared test helper is in no system and can break every test. No separate `paperwork_paths` key. The owner's "docs can't break a test" holds for each page no test reads.
- Interpreted: `.git/jig/checks.log` is JSON Lines, one object per run, appended and never rewritten: the format the greenfield table gives a check-run log (jig-?formats-1.0.0-greenfield, row 5), proposed there and not yet ruled, and the cheapest to read with the standard library.
- The owner, 2026-12-30, on a wave of the work that speeds up checks, ahead of the build wave: "it's goal is to build everything that could speed up checks". It is built before `tests-by-module`, which the owner left in the build wave the same day: "I think we can leave this in the build wave". So it takes that spec's item on which tests a change runs.
- The owner, 2026-12-30, agreed that this spec and `system-check` keep one way to remember results, not two. Interpreted: that way is this spec's, and `system-check` adds a command to it.
- The owner, 2026-12-30, shown that skipping saves almost nothing once it is safe, that one repo's complete check runs its server tests on one core of ten, and that "an unchanged copy of the code would still never be checked twice" while leaving some tests out of a complete check on changed code goes; asked "Shorten complete checks by running tests in parallel instead of skipping them?": "Yes, in parallel".
- Interpreted: the batching nudge is not built as its own piece. It would teach `jig gate` to offer a choice this job removes, since every merge here shares the one trunk check. Its config key goes with it.
- The owner, 2026-12-30, on a job's list rerun whole after a sync: "this feels fucking backwards from what i've been asking for"; asked whether a narrow rerun also clears a release: "Full run for a release, everything else should be minimized thats the whole point of this work. DO NOT try to add that back in again."
- The owner, 2026-12-30, on "Each job tests only what it touched": "yes".
- The owner, 2026-12-30, asked whether to build this wave without reusing old results: "Keep reuse in". Interpreted: a test's pass is kept until something touches it.
- Interpreted: `jig checked --rerun`, which counted a failed complete run and a rerun of its failed parts as one pass, is built as the passed list instead. It named what failed, so a check that stops at its first failure could have been called complete with the rest never run.
- Interpreted: results are kept by test and not by system, so one failing test in ten reruns one, and one function says what a change touches wherever that is asked.
- Interpreted: a complete check carries only what trunk's own checks passed, and what passed on trunk's very files. A pass from another job's worktree could come from code without the break, or with a fix trunk hasn't got.
- Interpreted: until `tests-by-module` gives this repo a file per test, a change to `tests/smoke.sh` itself touches no section, so a section edited after it passed is carried until the next complete check that starts empty. Its worker runs it by hand, as now.
- Interpreted: a gate that has only the quick check to run passes on it. A later complete check covers the rest, since the owner's fork 1 puts the complete suite on trunk.
- Interpreted: a skipped optional step holds up only a release, on the owner's "everything else should be minimized". This replaces, at the gate, `empty-check`'s refusal of such a run.
- Interpreted: this repo's tests are sections of one shell suite that import nothing, so its list comes from `depends`, which its map writes in full. Its suite already runs its sections side by side.
- Interpreted: a crowded machine gives a run fewer cores than it could use, so jig prints the numbers for every long run and calls out a repo only on two in a row under 1.2. [seen: four busy programs averaged 1.3 on a loaded machine]
- Interpreted: the release's review of waived changes moved to `handoff-review-flow`, whose routes write the waived list it reads; here it would have had nothing to read.
- Interpreted: the hubnode starts a checker for the gate's list, inside the gate step; it runs no tests itself.
- Interpreted: a change to a subsystem's file runs that subsystem's tests and its parent's, never its siblings'.
- Interpreted: two pairs of this repo's smoke sections share state (`metarepo` with `staging`, `r6_takes` with `r6_ints`), so a failure in one reruns its pair: the one place a section that passed runs again.
- Interpreted: each smoke section checks that it wrote nothing outside its own folder before it is written as passed, since that check belongs to no section.
- Interpreted: the `decide` section's search of `docs/` moves to the quick `check.sh`, where a page is checked. Its search of `plugin/` stays.
- Interpreted: a run is two lines of `checks.log`, one as it starts and one as it ends, and `jig checked` adds a third, since a run killed half way must show a start and no end. jig reads them as one record.
- Interpreted: `jig queue --part` also takes an entry of a system's `tests` by its own name, since a test is remembered by that name.
- Interpreted: `jig checked` takes no `--tier`, `--effort` or `--seconds`, since the run it reads holds its own seconds and what a checker ran at changes no result.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": a record covers a system; skill and rule text is never waived; the files it was missing; the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
