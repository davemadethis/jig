# Handoff: bug-mark-gated-board

Commit: bc343a56b56c63baedab9cb35c9809be524d1239
Date: 2026-12-24
Spec: .jig/project/specs/bug-mark-gated-board.md
Id: 01MA26XHVJDM356ZFFD7SB21ZM
Source: a repo on jig, 2026-12-14 (01MA26XHW35H986V4AC3JPFV8M), issue 2: "`jig mark <job> gated` leaves the board uncommitted, and `jig merge` refuses it". The owner, 2026-12-14, there: "that's a problem"
Replaces: .jig/process/handoffs/bug-mark-gated-board-2026-12-23.md
Deferred: .jig/process/deferred/bug-mark-gated-board.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
`jig mark <job> <state>` on trunk commits `jobs.json` alone as `board: <job> <state>` (`BOARD: board: …` in a metarepo, through `item_subject`), so `jig merge` runs next with no hand step. Other staged files stay staged and out of it; an uncommitted board edit (a `jig share`'s) is folded in. Marking a job its own state commits nothing and says so. Off trunk's branch mark refuses and writes nothing. The hubnode skill's "and commit `jobs.json`" is gone; `docs/commands.md` and `CHANGELOG.md` say mark commits.

## Done-when evidence
- Gate, check, `jig checked`, `jig mark kt gated`, then `jig merge kt` with nothing between: smoke next, "mark gated and merge: … jig merge runs next with nothing between" PASS.
- One commit `board: K gated` holding only jobs.json, a staged file staying staged: smoke merge_after_sync, "mark: jig mark K gated commits the board alone as board: K gated; a file staged before stays staged and out of it" PASS.
- `ready` and `--batch` commit the same way: smoke next "mark: jig mark ks ready commits the board as board: ks ready" PASS; check_levels "mark: gated --batch commits the board as board: L gated" PASS.
- Off trunk mark refuses naming trunk and writes nothing: merge_after_sync "mark: off trunk's branch jig mark refuses, naming trunk, and writes nothing" PASS.
- Hubnode skill Gating step 5 drops "and commit `jobs.json`"; `docs/commands.md`'s mark line says mark commits: in the diff.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0; metarepo "meta: jig mark commits the board with a subject led by BOARD: (M6)" PASS.
- Sections run: merge_after_sync, next, check_levels, stubnode, board_split (231 PASS, 0 FAIL), then after round 1 metarepo, next, merge_after_sync, check_levels (242 PASS, 0 FAIL); after the sync merge 6a4c0534, next, merge_after_sync, check_levels, metarepo, stubnode, board_split (348 PASS, 0 FAIL), check rc=0.

## Review
Round 1, review-work 6c944035: 1 blocking, taken: 2 should-fix, 1 optional; deferred: 0
Round 2, review-change 5bec96ac: 0 blocking, taken: 0 should-fix, 0 optional; deferred: 1
Round 3, review-change 5bec96ac..bc343a56: 0 blocking, taken: 0 should-fix, 0 optional; deferred: 0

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
- [x] docs/commands.md — updated: the mark line says it commits the board, its metarepo lead, the folded board edit, the no-op and the off-trunk refusal   (2 files)
- [x] docs/data.md — no change because it says nothing of mark or of jig's commit subjects   (1 file)
- [x] docs/hooks.md — no change because M6 is unchanged; mark's subject passes it   (1 file)
- [x] docs/jobs.md — no change because its gating paragraph already says mark removes the scratch checkout and commits jobs.json on trunk, which is now what the code does   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of jig's own commit subjects   (1 file)
- [x] docs/records.md — no change because it says nothing of mark or the board's commits   (1 file)
- [x] docs/workflows.md — no change because it names no hand commit after mark   (2 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `cmd_mark` (the fix), `item_subject` (takes a lead word), the handoff guard's comment.
- `tests/smoke.sh`: the gate, merge, check_levels, stubnode and metarepo sections' mark lines.
- `docs/commands.md`: the mark line.
- `plugin/skills/hubnode/SKILL.md`: Gating step 5.
- `CHANGELOG.md`: one Unreleased line.

## Test by hand
On trunk, `jig mark <job> gated` after a recorded check, then `git log -1 --stat`: one commit `board: <job> gated` with only jobs.json; then `jig merge <job>` straight away.

## Left
Nothing.
