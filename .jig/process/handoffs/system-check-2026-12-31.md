# Handoff: system-check

Commit: e6612b2ba549bce2ceb9f3f11ae918797ea1fc75
Date: 2026-12-31
Spec: .jig/project/specs/system-check.md
Id: 01MANGKA4AVQ01Y89VKYW1ZH1V
Deferred: .jig/process/deferred/system-check.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
- A gate's list is the parts the job changed. A system that only depends on them is named and left to trunk's check; `depends` still ends kept passes and limits what a complete check carries.
- The systems map takes `test_files` (each runner's globs and command) and a system's own `check`, and `jig check` runs them: `--changed`, `--system <name>…`, `--full`, `--again`. Each command has a time limit, two hours unless the map sets one, and each run is recorded.
- The gate prints `jig check --changed` where the map says what runs a test, and the entries to run by hand beside it. `jig survey` lists what the map leaves open; `/jig:init` and `/jig:update` offer the keys.

## Done-when evidence
Runs, all through `python3 .jig/jig.py queue --`:
- 97fae964: `check.sh`, then `bash tests/smoke.sh check check_gate systems owed queue check_levels cheaper_rounds next survey`: both exit 0, 376 PASS, 0 FAIL.
- 011ef14a, after the review's fixes: `check.sh`, then `bash tests/smoke.sh check check_gate owed survey`: both exit 0, 122 PASS, 0 FAIL.
- e6612b2b: `check.sh`: exit 0. Since 011ef14a only a spec line and `docs/board.md` changed.

By item:
- Gate, next and mark leave off a depends-only test and name its system: smoke `owed`, `systems`, `check_gate`.
- A pass still ends through `depends`, after a sync and in a complete check after a failure: smoke `owed`.
- The gate's count over the same 14 recent merges, by each built `jig.py`'s own `Ties.change`, average per merge: 67.9 before, 26.0 after. The spec's 68 of 92 was counted when the map named one test fewer.
- Rules, docs and worker skill in the new form: read. `CHANGELOG.md` is open until trunk's edit (Left, 2): the hook refuses a job that rewrites a changelog line.
- The keys accepted, each bad form and no `check.sh` refused: smoke `check`.
- `jig check --system`; a second run, a touch, a moved pin, a failure, `--again`, one of three failed; a newer failure; an edit while it runs; no second slot; inside `check.sh --full`; a timeout: smoke `check`.
- `jig check --changed`; a test file no system names; the survey's list; what the gate prints: smoke `check_gate`.
- `jig check` and `--full`, and a repo with no `check.sh`: smoke `check`, `check_gate`. Differences in `docs/interoperability.md`: read.
- The init and update skills' offers: text, read by the reviewer.
- Ruleset sizes, `wc -lc`: `rules-systems.md` 122 lines and 7352 bytes before, 114 and 7349 after; `rules-workflow.md` 420 and 34094 before, 419 and 34081 after.
- `marketing/FEATURES.md` is git-ignored: its three rows are in `system-check-features-rows.md`, in the shared notes folder, for the hubnode to paste in.
- The spec names a smoke section `gate`, which doesn't exist: `owed`, `check_levels`, `cheaper_rounds` and `next` ran for it.

Test sections run: check, check_gate, systems, owed, queue, check_levels, cheaper_rounds, next, survey. The gate's list names more, which haven't run on this branch. `check` and `check_gate` are new, and the map doesn't name them yet: run them by name at this gate, or count the run at 011ef14a.

Existing tests changed, all from the spec's "A gate's list is the parts the job changed":
- tests/smoke.sh § systems, `next names a job's tests in one list`: the depending system's test is off the list ← A gate's list
- tests/smoke.sh § systems, `a change inside a subsystem runs its system's tests too`: the same ← A gate's list
- tests/smoke.sh § owed (touched.py), a system's code and a subsystem's code: the depending system's test is off the list, its name checked as `users` ← A gate's list
- tests/smoke.sh § owed (touched.py), the `kept:` cases: the job's fixture also changes `src/web/w.py`, so its test stays on the list; a line records passes again after a new case clears the log ← A gate's list
- tests/smoke.sh § owed, job A's gate, mark, next and `queue --part` cases: the list is `tests/a.py` and `firmware`, and the failing test is `firmware` where it was `tests/b.py` ← A gate's list

## Review
Round 1, review-work main...fc26a812: 0 blocking. taken: 1 should-fix, 1 optional (its first half); two should-fixes are trunk's (Left); deferred: 2 optional. Its scope question was ruled by the hubnode, 2026-12-31: the spec's line gives way to the owner's "test only the parts a job changed before it merges".
Round 2, review-change fc26a812..c371248c: 0 blocking. taken: 0; deferred: 0 new.
Round 3, c371248c..e6612b2b, a docs-only change: 0 blocking, nothing new. Recorded as a review-change, but no earlier finding named `docs/board.md`, and the reviewer read its three changed lines and nothing else. Accepted on the owner's standing ruling, 2026-12-01: "Skip the review for a docs change. Just make the change." What it changed in `docs/board.md`, and the code each states:
- the `check` row, "a command that guards it and isn't a test file": `SYSTEM_FIELDS`, `src/jig/board/map.py:53`, and `check_problems`, `src/jig/board/map.py:268`
- `test_files` among the keys beside `systems`: `SYSTEMS_KEYS`, `src/jig/board/map.py:47`
- the hook refuses "`test_files` or `check` in a repo with no `check.sh`": `src/jig/hooks/rules.py:146`, which calls `checks_need_script`, `src/jig/board/map.py:278`

## Fold-in
- [x] docs/board.md — updated: the two new keys, and what the hook refuses   (1 file)
- [x] docs/commands.md — updated: the command and its four flags   (3 files)
- [x] docs/hooks.md — no change because the page names no systems-map rule, and the map's page, docs/board.md, says what the hook refuses   (1 file)
- [x] docs/jobs.md — no change because it says nothing of what a gate runs   (1 file)
- [x] docs/pages.md — no change because it says nothing of the new keys   (1 file)
- [x] docs/queue.md — updated: `jig check` saves records too, and how it reads `JIG_PASSED`   (1 file)
- [x] docs/reviews.md — updated: the gate's list, and a section on `jig check`   (6 files)
- [x] docs/survey.md — updated: the new lists   (2 files)
- [x] docs/systems.md — updated: what runs the tests, and what the survey lists   (2 files)
- [x] docs/update.md — no change because what `jig update` writes didn't change; only the skill offers more   (2 files)
- [x] docs/workflows.md — no change because the checker still runs a job's own tests at its gate   (1 file)

## Shared files changed
- `src/jig/board/map.py`: the validator of `systems.json` lives there.
- `src/jig/reviews/`, `src/jig/queue/queue.py`, `src/jig/hooks/rules.py`, `src/jig/survey/survey.py`, `src/jig/systems/owners.py`, `src/jig/commands/main.py`, `scripts/build_jig.py` and the built `jig.py`: the command, its records, and the gate's and survey's lists.
- The rules, skills, `plugin/templates/AGENTS.md`, docs, `CHANGELOG.md` and `tests/smoke.sh` the spec names.
- `docs/board.md`, asked for after the edit: it lists the map's keys and said the hook refuses any other.

## Test by hand
In a repo with a `check.sh`, add `test_files` to `.jig/product/systems.json`, change a file on a branch and run `python3 .jig/jig.py check --changed` twice: the second starts nothing.

## Left
Two edits on trunk, which the hubnode makes right after this job's merge:
1. `.jig/product/systems.json`: add the new smoke sections "check" and "check_gate" to the `reviews` system's `tests`, or the gate won't ask for them.
2. `CHANGELOG.md`, Unreleased, Changed: the line "**Breaking:** a job's gate no longer runs the complete suite" still says a gate runs the tests "of the systems that depend on them". The hook refuses a job that rewrites a changelog line, so this branch adds a correct line beside it. Cut ", of the systems that depend on them," from the old one.
