# Handoff: frozen-systems

Commit: 4075a5e1cd1ef7ea496a4d4e43d05fd7dc5704cf
Date: 2026-12-25
Spec: .jig/project/specs/frozen-systems.md
Id: 01MANGK7AH55BMXJH9D9976A9C
Replaces: .jig/process/handoffs/frozen-systems-2026-12-25.md
Deferred: .jig/process/deferred/frozen-systems.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
A system in the map may carry `"frozen": true`, its subsystems with it. The hook refuses a change to its code (R9), in a job, on trunk or on a branch, and `jig gate` refuses a job holding one, unless trunk holds the job's waiver: `Allow-Frozen: <system>` in its spec, or `jig open --allow-frozen "<system>: <owner's words>"`. `jig open`, `jig rig` and `jig survey` name frozen systems. A merge into trunk may rewrite a derived file inside one.
Also: `changed_paths` reads git's names with `-z`, so a quoted name no longer slips past R3 to R5, and `jig sync` names the way out of a merge left open.

## Done-when evidence
After the sync, at the merge 7cc76902: `check.sh; tests/smoke.sh frozen firmware rules`: check rc 0, smoke rc 0, 131 PASS, 0 FAIL. At 4075a5e1, one test line later: `tests/smoke.sh removals`, rc 0, 18 PASS, 0 FAIL.
Before it, one queued run at 403d80c1: `bash -c '.jig/process/scripts/check.sh; bash tests/smoke.sh frozen rules systems merge_derived merge_after_sync r6_takes r6_ints cites metarepo pararepo'`: check rc 0, smoke rc 0, 465 PASS, 0 FAIL. Cases below are the `frozen` section's.
- `frozen: true` only: "`frozen` set to false is refused", and to "yes".
- Commit refused, waived by either form, refused for another system: "a job's change to a frozen system's code is refused", "the same commit passes once trunk's spec holds the line", "a waiver for a subsystem opens it", "that waiver doesn't open another frozen system".
- A branch's own waiver: "a waiver line only on the job's branch is not honored", "a waiver only in the branch's board file is not honored".
- Gate: "jig gate refuses a job whose commits, hooks off, changed a frozen system without a waiver", "jig gate passes a job with its waiver".
- `--allow-frozen`: "with no words is refused", "naming a system that isn't frozen is refused", "records the system and the owner's words".
- Notices: the `jig open`, `jig rig` and `jig survey` cases.
- Map only: "a commit that only freezes systems passes", "a commit that only unfreezes a system passes".
- Rulesets: `rules-jobs.md` 210 lines, 14598 bytes (trunk 210, 14606); `rules-systems.md` 100 lines, 5925 bytes (trunk 100, 6008).
- `marketing/FEATURES.md`: the row went to the hubnode before the code and is in the Rules table, "R9 frozen systems".
- Check and sections: the runs above. The spec named `jobs` and `gate` sections, which don't exist; it now names `frozen`, `systems` and `rules`.
Sections run since the sync: frozen, firmware, rules, removals. Before it, at 403d80c1: frozen, rules, systems, merge_derived, merge_after_sync, r6_takes, r6_ints, cites, metarepo, pararepo. Before the first review, at the first build: worktrees, rig, board_split, slash_names and help (rc 0). `survey`, new on trunk, was not run here.

## Review
Round 1, review-work ..17b094b4: 0 blocking. taken: 2 should-fix, 5 optional; deferred: 0
Round 2, review-change 17b094b4..9382178e: 1 blocking (R9 read nothing where a folder is named as trunk is; fixed, with a smoke case). taken: 1 should-fix, 2 optional; deferred: 1
Round 3, review-change 9382178e..403d80c1: 0 blocking. taken: 0 should-fix, 0 optional; deferred: 2
Round 4, review-change 403d80c1..7cc76902 (the sync): 1 blocking (the `removals` section still expected the rename sentence without R9; the test line is fixed). taken: 0 should-fix, 0 optional; deferred: 0
Round 5, review-change 7cc76902..4075a5e1: 0 blocking. taken: 0 should-fix, 0 optional; deferred: 0

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: `--allow-frozen` in the text and the inventory   (4 files)
- [x] docs/data.md — no change because it names the map only for `tables`, which is as it was   (1 file)
- [x] docs/hooks.md — no change because it states no rule of the commit hook that R9 alters   (1 file)
- [x] docs/jobs.md — updated: nine rules, R9 with its derived-file exception, and the `allow_frozen` key   (3 files)
- [x] docs/metarepos.md — no change because it names the map only for `genres`   (1 file)
- [x] docs/records.md — no change because what it says survey lists and the hook refuses is still true; frozen is in docs/jobs.md   (2 files)
- [x] docs/workflows.md — no change because no step, role or order changed   (4 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: the rule, the notices, the flag; R6's search for the job a commit carries became `jobs_carried`, which R9 shares.
- `tests/smoke.sh`: the section `frozen` and its place in `UNITS`; one line of `removals`, for the sentence that now names R9.
- `CHANGELOG.md`: one line under Unreleased, Added.
- `docs/commands.md`, `docs/jobs.md`: the flag, R9 and the board's key.
- `rules-jobs.md`, `rules-systems.md`: R9, the `frozen` key, and repeats cut to make room.
- The hubnode, drafter and reviewer skills: who writes a waiver, and the check that its words are the owner's.

## Test by hand
Nothing: every behavior is a command's output, and the smoke section covers it.

## Left
Nothing on this job.
