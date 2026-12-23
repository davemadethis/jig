# Handoff: bug-foldin-unticked

Commit: dcead69f616cfef2ac4ad1559061d0f639943d80
Date: 2026-12-23
Spec: .jig/project/specs/bug-foldin-unticked.md
Id: 01MA26XHVJJ89S1QNNW02TRGCR
Deferred: .jig/process/deferred/bug-foldin-unticked.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
`jig gate` gives every open fold-in line its reason, under "the fold-in in <note> has open lines:". In order: the answer's own problem, a blank, a board page covering an UNOWNED "no page needed" file, and for an answered line with an empty box, `not ticked: answered lines read "- [x]"`. A line open for another reason with its box empty adds ", and tick the box". `rules-handoff.md` Fold-in states that every answered line is ticked.

## Done-when evidence
- Unticked answered pair line refused, naming it "not ticked", no "unanswered": `python3 .jig/jig.py queue -- bash tests/smoke.sh touches` printed `PASS  touches gate: an answered pair line left unticked is refused as not ticked, never as unanswered`.
- Ticked blank line keeps its answer's reason: same run printed `PASS  touches gate: a ticked pair line left blank is refused with its answer's reason`.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` exited 0, and `python3 .jig/jig.py queue -- bash tests/smoke.sh touches hardware page_contract` exited 0 with 138 PASS, 0 FAIL (including `PASS  board rule: an unticked 'no page needed' line under a board page names the board page and the tick, in one read`).
- Sections run: touches, hardware, page_contract.

## Review
Round 1, review-work 02b891d0: 1 blocking (board-page reason hidden behind "not ticked"), fixed; taken: 1 should-fix (rules-handoff sentence), 1 optional (", and tick the box"); deferred: 0
Round 2, review-change 283ea88a: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 3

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
- [x] docs/commands.md — no change because it says nothing of the fold-in check or its messages   (1 file)
- [x] docs/data.md — no change because it says nothing of the fold-in check or its messages   (1 file)
- [x] docs/hooks.md — no change because it says nothing of the fold-in check or its messages   (1 file)
- [x] docs/jobs.md — no change because it says nothing of the fold-in check or its messages   (2 files)
- [x] docs/metarepos.md — no change because it says nothing of the fold-in check or its messages   (1 file)
- [x] docs/records.md — no change because it says nothing of the fold-in check or its messages   (1 file)
- [x] docs/workflows.md — no change because it says nothing of the fold-in check or its messages   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: `cmd_gate`'s fold-in check is the fix.
- `tests/smoke.sh`: the gate's fold-in cases (touches, hardware) and one assertion on the old heading (page_contract).
- `CHANGELOG.md`: the Fixed line under Unreleased.
- `plugin/templates/jig/process/rules/rules-handoff.md`: the rule that every answered line is ticked (review round 1).

## Test by hand
In a throwaway repo, hand off a job, answer one fold-in line but leave its box `- [ ]`, and run `jig gate <job>`: the line prints with `<- not ticked`, under "has open lines".

## Left
Nothing.
