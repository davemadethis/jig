# Handoff: fix-triage

Commit: 64cf7322051fd7800d571bcf3612b6b39f7181c2
Date: 2026-12-24
Spec: .jig/project/specs/fix-triage.md
Id: 01MAHGVD2QRR98FV8KT248FR0X
Replaces: .jig/process/handoffs/fix-triage-2026-12-23.md
Deferred: .jig/process/deferred/fix-triage.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
After grouping, `/jig:fix` sorts each feedback group as an obvious flaw, needing an investigator, already fixed, or too specific. An obvious flaw goes straight into an unopened spec whose Touches cover it, or into the round's fix spec (`fix-<date>.md`, or `-2` and up when that name is taken). Only a group that needs it gets an investigator. `jig flows` and both workflow tables show `group + sort ⇢ bug + spec ⇢ Job`. The drafter owns the sort step. This chunk also commits the two redrawn flow drawings in assets/, which the svg test checks on the branch.

## Done-when evidence
- The sort: plugin/skills/fix/SKILL.md, Sorting: the four sorts, each defined as the spec says, with "Not sure a group is obvious? It needs an investigator."
- Where an obvious flaw goes: fix/SKILL.md, Sorting, "Where each goes": an unopened spec whose Touches cover it, else the round's fix spec, then `jig item join`. An open job's spec takes nothing.
- What the owner sees: fix/SKILL.md, Showing: each group's sort with its reason. An obvious flaw the owner doubts goes to an investigator.
- One home each: /jig:fix states the sorts. /jig:drafter Merge points to /jig:fix (Sorting). `python3 plugin/templates/jig/jig.py flows` prints `Feedback: group (drafter) + sort (drafter) ⇢ bug (investigator) + spec (drafter) ⇢ Job`.
- Smoke: `python3 .jig/jig.py queue -- bash tests/smoke.sh workflow`: rc=0, 47 PASS, 0 FAIL, including `PASS  flows: Feedback sorts each group right after grouping, by the drafter, and an obvious flaw skips bug`.
- Docs and records: docs/workflows.md has the sort paragraph, the Feedback row and the drafter's steps. CHANGELOG Unreleased has a Changed line. The FEATURES row is added on trunk by the hubnode.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: rc=0, at 94588511 and again at e6240f10.
- At 64cf7322: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh svg` rc=0, 4 PASS, 0 FAIL, including `PASS  svg: the committed drawings are what roles_svg.py draws from jig.py`.
- Test sections run: workflow (it holds the flows tests), svg.

## Review
Round 1, review-work at 58be88cd: 1 blocking (rules-workflow.md's Feedback row), taken. Taken: 2 should-fix (a fresh name for a second round's fix spec, plus its Interpreted: line in the spec; docs/commands.md's /jig:fix row) and 2 optional (General? names the drafter too; investigator "once per group that needs one"). Deferred: 1.
Round 2, review-change at 94588511: 0 blocking. Taken: 0 should-fix, 0 optional. Deferred: 1.
Round 3, 94588511..64cf7322: redrawn by roles_svg.py, waived. No findings; the only change of this job's own is the two regenerated drawings, and the rest is main's merges.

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
- [x] docs/commands.md — updated: the /jig:fix row matches the skill's new description   (4 files)
- [x] docs/data.md — no change because it describes no workflow step or role; the change touches only FLOWS' Feedback row and the drafter's steps   (1 file)
- [x] docs/hooks.md — no change because no hook reads FLOWS or the drafter's steps differently   (1 file)
- [x] docs/jobs.md — no change because its draft-job and investigator lines stay true: a feedback group's bug still runs as a draft job, and the investigator still runs only when a workflow calls it   (2 files)
- [x] docs/metarepos.md — no change because Feedback runs only in the jig repo, and that page names no Feedback step   (1 file)
- [x] docs/records.md — no change because the records and joins it describes are unchanged; an obvious flaw is joined with `jig item join` as before   (1 file)
- [x] docs/workflows.md — updated: the drafter's steps, the Feedback row, and a paragraph on the sort   (6 files)

## Shared files changed
- plugin/templates/jig/jig.py: "sort" added to the drafter's steps in ROLES, and the Feedback row of FLOWS. Nothing else.
- tests/smoke.sh: one new flows line in the workflow section.
- CHANGELOG.md: one Changed line under Unreleased.
- docs/workflows.md: the role table's drafter row, the Feedback row, one paragraph under the workflow table.
- plugin/skills/drafter/SKILL.md: one paragraph in Merge pointing to /jig:fix Sorting.
- plugin/skills/fix/SKILL.md: the Sorting step, Showing, General?'s label, and the description.
- plugin/templates/jig/process/rules/rules-workflow.md: the drafter's line in the role table and the Feedback row of the Workflows table only (rewrite-steps edits another paragraph).
- docs/commands.md: the /jig:fix row.
- plugin/skills/investigator/SKILL.md: "once per group that needs one".
- assets/roles-and-flows-light.svg, assets/roles-and-flows-dark.svg: redrawn by scripts/roles_svg.py for the drafter's new sort step; the svg test checks them on the branch.

## Test by hand
In the jig repo, run `python3 .jig/jig.py flows` and read the Feedback row. On the next `/jig:fix`, watch the drafter show each group's sort with its reason, and check that an obvious flaw lands in a spec with no investigator session.

## Left
Nothing.
