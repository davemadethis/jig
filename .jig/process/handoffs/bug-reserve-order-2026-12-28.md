# Handoff: bug-reserve-order

Commit: 8b3dbdb33b99f724955b16ac19925f18e20fb43e
Date: 2026-12-28
Spec: .jig/project/specs/bug-reserve-order.md
Id: 01MARFYH9X957D40V5C0T35PN2
Deferred: .jig/process/deferred/bug-reserve-order.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
Jobs holding reserved numbers merge as they are ready. R6 refuses a number below trunk's highest, even to the
job that holds it: at the job's sync, at its gate, and at its merge when it never synced. `jig merge` names
each open job's number it passed, with the `jig reserve` to run. The rules, the hubnode skill and
`docs/jobs.md` say so, and the rule that jobs merge in number order is gone.

## Done-when evidence
- The ready job merges, and the merge names the passed number: `python3 .jig/jig.py queue -- bash tests/smoke.sh reserve_order` at 8b3dbdb3: `PASS reserve order: the ready job merges past a lower number, and the merge names it passed with the jig reserve to run`.
- The passed step is refused at merge, gate and sync, each naming trunk's highest; renumbered, the sync commits and the job merges: the same run, its other four `reserve order:` cases PASS, exit 0.
- Two numbers in either order, and a job that hasn't synced: `reserve: R6 accepts either number R holds on its branch` PASS, unchanged, in `merge_after_sync`.
- `rules-jobs.md` (Reserved numbers) says each point the spec lists, and "A job holding step N lists the job holding N−1" is gone: read in the diff.
- R6's row, `rules-handoff.md` step 3, the hubnode skill and `docs/jobs.md` agree; `wc -l plugin/skills/hubnode/SKILL.md` prints 508, as before.
- The new text of R6's row in `marketing/FEATURES.md` is under Left, and goes to the hubnode with this handoff.
- Checks: `check.sh` at 8b3dbdb3, exit 0. `smoke.sh cheaper_rounds r6_takes r6_ints` at 8b3dbdb3, exit 0, 38 PASS (`grep -c '^PASS'` on its output), no FAIL. `smoke.sh merge_after_sync`, exit 0, no FAIL, ran on the working tree just before 9a157ebb, with the `jig.py` of 8b3dbdb3 and the new cases still inside that section.
- Test sections run: reserve_order, merge_after_sync, cheaper_rounds, r6_takes, r6_ints. The other sections `jig next` names were not run: the complete suite is the gate's.
- Existing tests changed: none.

## Review
Round 1, review-work main...8b3dbdb33b99: 0 blocking, 1 should-fix, 2 optional; taken: 1 should-fix, 0 optional; deferred: 2
- Taken: the text of R6's row in `marketing/FEATURES.md` was missing from the report. It is under Left.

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
- [x] docs/commands.md — no change because it lists `reserve`, `open` and `merge` by what they do, and says nothing of merge order   (2 files)
- [x] docs/data.md — no change because it is about databases a repo builds, and names neither R6 nor reserved numbers   (1 file)
- [x] docs/hooks.md — no change because its list of what the commit hook refuses, "a scarce number the branch doesn't hold" among them, is still true; the passed number is a detail of R6, described in docs/jobs.md   (1 file)
- [x] docs/interoperability.md — no change because nothing it describes reads a reserved number   (1 file)
- [x] docs/jobs.md — updated: R6, and Reserved numbers   (3 files)
- [x] docs/metarepos.md — no change because nothing it describes reads a reserved number   (1 file)
- [x] docs/records.md — no change because records are numbered at the merge, which is unchanged   (1 file)
- [x] docs/workflows.md — no change because no step or role changes   (2 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `reserved_refusals` and `cmd_merge`, as the spec names, and `highest_on_trunk`, which takes a commit so the merge can read the job's branch.
- `tests/smoke.sh`: the new section `reserve_order` and its line in UNITS.
- `CHANGELOG.md`: one line under Unreleased, Changed.

## Test by hand
Nothing: the smoke section runs the whole case.

## Left
Nothing of the spec. Two steps are the hubnode's, on trunk or outside git:
- `.jig/product/systems.json`: add `reserve_order` after `merge_after_sync` in the tests of `jobs`. Interpreted: the spec's Touches put the new cases in `merge_after_sync`; they have a repo of their own, so they are a section of their own, which runs beside it.
- `marketing/FEATURES.md`: R6's row becomes:

| R6 reserved numbers | Pattern+files; a number is taken when where the branch left trunk had no match (on trunk, the base) for it and the branch adds one, compared as ints (`D-002` is 2); refuses a take the branch doesn't hold, and one it holds that is below the highest there: at the job's sync, its gate and its merge that is trunk's highest of then. Jobs merge as they are ready; `jig merge` names each open job's number it passed, with the `jig reserve` to run, and that job renumbers in its own branch. Always on jobs, on trunk only while jobs are open. | claude-lane; state-not-lines first-run report item 5; the owner, 2026-12-26 (spec `bug-reserve-order`) | A number is taken when the branch makes it exist where trunk had none. Reading added diff lines flagged every edited or moved heading. A runner past a number never runs a step that lands below it, and merging in number order made finished jobs wait on unfinished ones. | A per-line regex. A merge order. |
