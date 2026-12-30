# Handoff: tuneup-advisory-trigger

Commit: 649dfd6cb540c96610ac17ae06f4df19ca5edbc1
Date: 2026-12-30
Spec: .jig/project/specs/tuneup-advisory-trigger.md
Id: 01MANGKAJY1SDH5X46V5FEAGVM
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`jig rig`, `jig status` and `jig survey` print one tune-up line when a repo has drifted, naming which of
six signals hold; `rig --json` and `survey --json` carry it as `tuneup_advisory`. `tuneup_snooze_until`
in the config quiets it for up to 60 days, and the commit hook refuses a later or malformed date.
`/jig:rig` draws what `jig rig` prints above its count, and the hubnode's start passes the line on.

## Done-when evidence
All on 649dfd6cb540, one run: `python3 .jig/jig.py queue -- sh -c ".jig/process/scripts/check.sh; … bash tests/smoke.sh"`
printed `check rc 0, smoke rc 0`; `grep -c '^ *PASS'` on its output gives 2549, `grep FAIL` nothing.
- Under 200 ms, no network, one line, exit codes unchanged: "tuneup: the helper alone takes under 200 ms of CPU over 1,140 files and a map of 600 globs, the best of five runs" and the section's one-line cases pass. The case's repo made by hand, best of five, two rounds: 90 and 90 ms; without `glob_re`'s cache 450 and 440; with the old folder set 340 and 330; as first reviewed 3310 and 3290. So the case fails without the cache, and without the folder fix. The new order alone is worth 20 ms once globs are cached, and no test fails without it. In the largest repo on jig here the reviewer read 170 ms of CPU on a process's first call, then 120 to 140, and 289 ms by the clock with the machine heavily loaded.
- Never in the hooks: "tuneup: the pre-commit and pre-push hooks never work the advice out" passes.
- Waits while a job is open: "tuneup: with three open jobs on one file, the line says so and waits until no job is open; an append file never counts" passes.
- Snooze: the cases for today and 60 days on, for 61 days, malformed and non-date values, and for an expired date pass.
- Documented: `docs/commands.md` § The tune-up line. The `marketing/FEATURES.md` row is in the message to the hubnode, since that folder isn't tracked.
- Smoke covers each listed case, in the section `tuneup`.
- Sections run: the complete suite. Only named sections were meant: the shell passed the list as one word, and smoke ran everything. It is the worker's run, not a recorded check.
- `tests/smoke.sh` § homes, "flat: a page in a folder no page owns…": its count skips the tune-up line ← spec, Anti-Nag Guardrails 1 (rig and status print the line in their opening block)
- `tests/smoke.sh` § homes, "homes: rig lists a note…": reads past the tune-up line ← the same
- `tests/smoke.sh` § rig, "the ready spec can start…": reads past it ← the same
- `tests/smoke.sh` § rig, "a dependency cycle counts once…": reads past it ← the same
- `tests/smoke.sh` § rig_batch, "rig feedback: a report /jig:fix ended…": reads past it ← the same

## Review
Round 1, review-work cf6e052cc29b..9ed66169b2b3: 1 blocking, the helper took seconds in a repo with 517 code globs. Fixed: `glob_re` keeps every compiled glob, `doc_homes` builds its folder set once, and length is asked before the globs. taken: 1 should-fix (the rig and hubnode skills draw the line), 0 optional; deferred: 0
Round 2, review-change 9ed66169b2b3..649dfd6cb540: 0 blocking. taken: 0 should-fix, 0 optional; deferred: 0

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/base.md — no change because it names neither how globs are compiled nor how fast matching is   (1 file)
- [x] docs/board.md — no change because it lists no optional config keys   (1 file)
- [x] docs/commands.md — updated   (3 files)
- [x] docs/hooks.md — no change because it says which hook does what, not each config value refused; `docs/commands.md` says the snooze is refused   (1 file)
- [x] docs/pages.md — updated   (2 files)
- [x] docs/rig.md — no change because its account of the picture and its commands still holds; the line is described once, in `docs/commands.md` § The tune-up line   (2 files)
- [x] docs/survey.md — no change because what the survey lists is unchanged; the line is described in `docs/commands.md`   (1 file)
- [x] docs/workflows.md — no change because no workflow, role or step changed   (2 files)

## Shared files changed
- `src/jig/base/git.py`, `src/jig/pages/checks.py`: the budget in a large repo.
- `src/jig/rig/rig.py`, `src/jig/commands/main.py`, `src/jig/survey/survey.py`: each prints the line.
- `src/jig/hooks/rules.py`, `src/jig/board/board.py`: the snooze is checked, and is a known key.
- `scripts/build_jig.py`, `plugin/templates/jig/jig.py`: the new module's line, and the build.
- `plugin/skills/rig/SKILL.md`, `plugin/skills/hubnode/SKILL.md`: the owner sees the line.
- `rules-workflow.md`, `docs/commands.md`, `docs/interoperability.md`, `docs/pages.md`, `CHANGELOG.md`: the text.
- `tests/smoke.sh`: the section `tuneup`, and the five cases above.

## Test by hand
Run `jig status` in a repo with a source file over 2,000 lines: one `Tune-up` line. Set
`tuneup_snooze_until` to tomorrow and run it again: no line. Then `/jig:rig`, whose picture opens with it.

## Left
On trunk after the merge: add `"tuneup"` to the pages system's `tests` in `.jig/product/systems.json`.
Add the feature's row to `marketing/FEATURES.md`.
