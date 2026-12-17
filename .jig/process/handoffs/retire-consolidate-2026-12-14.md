# Handoff: retire-consolidate

Commit: d6794ad4dfacf5fb88fbd5ae3c90bc4773beeacf
Date: 2026-12-14
Spec: .jig/project/specs/retire-consolidate.md
Id: 01MA26XHYRPEPYDM2ATG87NWYW
Scope: 1.0.0/release-0-21-1
Deferred: .jig/process/deferred/retire-consolidate.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
`jig consolidate` is gone, with its overlap helpers (`overlap_groups`, `group_of`, `group_refusal`, `kept_separate`, `touches_meet`, `labelled`).
`jig open` and `jig staging resolve` no longer refuse a spec whose Touches meet another waiting spec's; open's warning on Touches paths outside owns and shares stays.
`jig rig` groups items only by dependency: no `opens: answer`, no overlap pairs, no group question; the released label stays.
The drafter's Consolidate is now Merge (one spec from several that build one thing); its steps are spec and group, and Feedback is `group ⇢ bug + spec ⇢ Job`.
The rig, stage, hubnode and fix skills, rules-jobs, rules-workflow, rules-staging, docs/commands.md, docs/workflows.md and the roles drawing say the same.
`Kept separate from` lines are deleted from the 10 waiting specs on trunk; open jobs' specs keep theirs until their merges delete them.

## Done-when evidence
- consolidate gone, unknown command: `PASS  consolidate: retired, jig consolidate is an unknown command`; no `cmd_consolidate`, `overlap_groups`, `group_of`, `group_refusal` or `kept_separate` in jig.py (grep prints nothing)
- open with meeting Touches: `PASS  open: a spec whose Touches meet another waiting spec's opens, with no refusal and no overlap warning`; the uncovered-Touches warning stays: `PASS  open: a Touches path in neither owns, shares nor common is warned about, by name; a § term counts as its page`
- staging resolve: `PASS  staging resolve: a report whose spec's Touches meet another waiting spec's resolves, carried by that spec`. The 33 reports on this repo are resolved by the hubnode after the merge, in the trunk checkout
- rig by dependency only: `PASS  rig: specs whose Touches meet are separate groups, each opening now, with no overlap line; ...`, `PASS  rig: no item's opens is answer, and a spec meeting a waiting one is counted as starting`, `PASS  rig batch, round 1: the batch groups by dependency only: ...`; the label stays: `PASS  rig: after a release, the spec it holds is under Can start now and an item, its line ending with the label; ...`
- no Kept separate lines: `grep -rn 'Kept separate' plugin/ docs/ tests/` prints nothing; `.jig/project/specs/` keeps them only in open jobs' specs (retire-consolidate, scrub-public-history, superseded-records, bug-trunk-records, waves)
- drafter Merge, rig/stage/hubnode/fix skills, rules-jobs, rules-workflow, docs: `git grep -n -i consolidat -- plugin docs` prints nothing
- smoke: `sec_consolidate` is `sec_waiting`, the overlap rig cases rewritten; queue-experiment.sh names `waiting`
- FEATURES.md (gitignored): rows applied by the hubnode on trunk from the shared notes
- CHANGELOG.md: `### Removed` under Unreleased, both lines
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0 at d6794ad
- Sections run: `python3 .jig/jig.py queue -- bash tests/smoke.sh waiting rig rig_batch rules svg workflow` → 187 PASS, 0 FAIL, rc=0 at d6794ad

## Review
Round 1, review-work 5512aa2..c1b12fd: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 5 (the sixth, FEATURES wording, fixed by the hubnode on trunk)
Round 2, c1b12fd..c2aae9e: the deferred rows alone, waived as docs-only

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
- [x] docs/commands.md — updated: the `jig consolidate` line is removed   (6 files)
- [x] docs/data.md — no change because it says nothing of specs, overlap or rig   (1 file)
- [x] docs/hooks.md — no change because no hook read overlap or Kept separate lines   (1 file)
- [x] docs/jobs.md — no change because it states no overlap refusal or consolidate step; owns, shares and sync are as before   (2 files)
- [x] docs/metarepos.md — no change because a merged spec's `## Proposals` reads as before, and the page names no overlap check   (1 file)
- [x] docs/records.md — no change because its staging and spec sentences name no overlap refusal   (3 files)
- [x] docs/workflows.md — updated: the drafter row (spec, group), the Feedback row (group ⇢ bug + spec ⇢ Job, one bug + spec per root cause) and the drawing's alt text   (7 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: consolidate and the overlap helpers removed; open, staging resolve, rig_items, rig_state, rig_text; ROLES' drafter steps, FLOWS' Feedback; the subcommand table
- `plugin/skills/{drafter,rig,stage,hubnode,fix}/SKILL.md`: Merge, and the overlap steps dropped
- `plugin/templates/jig/process/rules/rules-jobs.md`, `rules-workflow.md`, `rules-staging.md` (shared during the job): the board, the drafter row, Feedback, rig's grouping, resolve
- `docs/commands.md`, `docs/workflows.md` (shared after pairs merged), `assets/roles-and-flows-{light,dark}.svg` (redrawn by scripts/roles_svg.py)
- `tests/smoke.sh`, `tests/queue-experiment.sh`: sec_waiting and the rig cases
- `CHANGELOG.md`: Removed
- `.jig/project/specs/` (common): Kept separate lines out of 10 waiting specs; this spec's Interpreted line on the `group` name

## Test by hand
In the trunk checkout after the merge: `python3 .jig/jig.py consolidate` fails as an unknown command; `python3 .jig/jig.py rig` shows no overlap lines and no "one job for" question; `jig staging resolve` of a carried report prints `carried by <spec>`.

## Left
Nothing on the job. The hubnode's after the merge: `.jig/process/systems.json` line 63 `consolidate` → `waiting` (R5 keeps it on main), and `jig staging resolve` of the 33 carried reports.
