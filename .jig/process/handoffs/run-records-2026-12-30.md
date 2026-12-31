# Handoff: run-records

Commit: 0f7a4fe8032ad14daaceeb0c6f2c466aa9a6f2b0
Date: 2026-12-30
Spec: .jig/project/specs/check-records.md
Id: 01MA26XHVKCRXGWP2V3DKH2164
Partial: yes
Deferred: .jig/process/deferred/run-records.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Part 1 of the spec, the record. `jig queue --full` takes no command and runs `check.sh --full`; `jig queue --part <name>… -- <command>` runs some of the tests. Each adds its start and its end to `.git/jig/checks.log` and keeps its output. A runner says which tests passed through the file `JIG_PASSED` names. `jig checked` reads that record and takes no flags but `--trace`. The quick check's result is kept by its tree, for every worktree. A run of a minute or more says how many cores it held and used.

Behaviour that changes with this part alone:
- Each repo with a `check.sh` owes one complete run after updating: the old log isn't read, so a job gated before the update is checked again.
- A repo whose own text runs `jig queue --full -- ./.jig/process/scripts/check.sh --full`, or passes `--tier`, `--effort` or `--seconds` to `jig checked`, is refused until it drops them.
- `queue --full` still takes a gate's checkout, and `mark <job> gated --batch` still works, until part 2. A job gated without `--batch` needs the first. A gate still refuses a run that skipped an optional step.
- This repo's `release.sh` runs no suite. Until part 2 makes `jig release` ask for a run of everything, a release after merges with no `Check: batch` line runs no tests on trunk's tip. Run a trunk check before a release made in between.

Two readings: a run whose files changed while it ran passes no test at all, since the function that says which tests a change touches is part 2's; and a failure at a later docs-only commit is part 2's for the same reason. The spec's Touches named a template path that had gone stale; it is corrected.

## Done-when evidence
- Runs recorded, `--part`, `--full`, refusals, a run killed half way, files changed while it ran: `python3 .jig/jig.py queue -- bash tests/smoke.sh queue check_levels` at 0f7a4fe8: exit 0, 112 PASS, no FAIL.
- `jig checked` reads the run, and a failure on the same files ends a pass until the test or a complete check passes again: the `record:` and `counts:` cases of the same run.
- Quick result by tree, shared by the stop hook and `jig queue`: the `quick:` and `stop hook:` cases of the same run.
- Cores held and used, in the run's last line, `jig status` and `jig survey`: the `cores:`, `status:` and `survey:` cases of the same run.
- `docs/queue.md`'s shell loop, side-by-side loop and pytest example were each run by hand on a passing and a failing test, pytest with and without `-n2`: only the passing file was named, and a named file was left out.
- Quick check: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at 0f7a4fe8: exit 0.
- Sections run: queue, check_levels, workflow, role_line, rules, boundary, removals, slash_names, versioning, merge_derived, python with 0f7a4fe8's code; decide, firmware, merge_after_sync, next, no_check, report_fixes, worktrees, release, survey, help, modules, worktree_setup, cheaper_rounds, utf8, git_env before the review's fixes: no FAIL. The complete suite was not run.
- systems: one FAIL, `systems: next names a job's tests: its changed systems' first…`. Trunk fails it too, run on an export of trunk: the fixture has no `check.sh`, and the case still expects `the complete suite is the gate's`. This job left it; trunk's next complete check fails until it is fixed.
- No gate was timed. By the map, a gate for one system would run, of 91 sections: base 91, board 83, family 70, reviews 30, jobs 16, queue about 15, release 6; `commands`' 4 are always in, since the built `jig.py` changes.

Existing tests changed, all from this spec:
- tests/smoke.sh § worktrees and the checkout cases: the check runs before an untracked file is added, since `queue --full` refuses one ← The record
- tests/smoke.sh § the append-conflict gate, next, merge_after_sync: records come from a run, and the gate prints `queue --full)` ← The record
- tests/smoke.sh § check_levels, gate prints: an executable `check.sh` and one that isn't are both run by `queue --full`, so the printed command no longer differs ← The record
- tests/smoke.sh § check_levels, checked: the flags' record and the numbers warning are gone with the flags; the `--ci` and CI-URL cases are gone with the old log ← The record
- tests/smoke.sh § check_levels, status and release: the new status line, and a release after a recorded run ← A run says how many cores it used; The record
- tests/smoke.sh § check_levels, stop hook: the pass is by tree and shared by worktrees, no longer per worktree ← the quick check is kept by its tree
- tests/smoke.sh § no_check: the record's name, the skipped-step cases, the status line and the mark's message ← The record
- tests/smoke.sh § queue: `--full` with no command is no usage error; the second complete check runs from `jig checkout check two` ← The record
- tests/smoke.sh § decide: the half that searched `docs/` is now in this repo's `check.sh`, so the section reads no page ← only what was touched runs again
- tests/smoke.sh § isolation: checked at the end of each unit, no longer once at the end ← only what was touched runs again

## Review
Round 1, review-work main...de32cb6a: 2 blocking, both fixed: an old failure outlived a passing complete check whose runner didn't name the test; a queue case had been weakened. taken: 1 should-fix, 0 optional; deferred: 2 optional
Round 2, review-change de32cb6a..0f7a4fe8: 0 blocking. taken: 1 should-fix (the two rows of the Deferred file), 0 optional; deferred: 0

## Fold-in
- [x] docs/base.md — no change because it describes none of what moved: the tree helper added and the skipped-step path removed   (2 files)
- [x] docs/commands.md — updated   (3 files)
- [x] docs/hooks.md — updated   (1 file)
- [x] docs/jobs.md — no change because it says a batch gets one complete check, which still holds   (2 files)
- [x] docs/queue.md — updated   (1 file)
- [x] docs/release.md — no change because it says a batch owes a complete check and a skipped step makes it none, which still holds   (2 files)
- [x] docs/reviews.md — updated   (7 files)
- [x] docs/survey.md — updated   (1 file)
- [x] docs/systems.md — updated   (1 file)
- [x] docs/workflows.md — no change because the steps and their order are the same; it names no command that changed   (2 files)

## Shared files changed
- `tests/smoke.sh`: the cases above, and the runner names the sections that passed.
- `src/jig/reviews/steps.py`, `src/jig/reviews/gate.py`: they ask the new record; two lines in steps.py.
- `src/jig/commands/main.py`, `scripts/build_jig.py`, `plugin/templates/jig/jig.py`: the new flag, the new module, the build. After a sync, rebuild `jig.py`.
- `CHANGELOG.md`, `docs/commands.md`, `rules-workflow.md`: what the commands now are.
- `metarepo` with `staging`, and `r6_takes` with `r6_ints`, share state, so each pair stays one unit of the suite.

## Test by hand
In a repo with a `check.sh`: `jig checkout check`, then `jig queue --full` and `jig checked` there. The last line says passed, the seconds and the cores, and `jig status` repeats them.

## Left
Part 2: the function that says which tests a change touches, the gate's list, kept passes, `--again`, `checked --owner`, paths that spend no check, `--batch` gone, a release that asks for a run of everything, `queue --full` refusing a gate's checkout, and a skipped step holding only a release. A change to `tests/roadmap.py`, `roadmap_form.py`, `systems_form.py`, `records.py` or `tests/smoke.sh` itself names no section, so its worker runs the section by hand.
