# Handoff: queue-slot-env

Commit: e9a156a006487e519582760e55e256a93419e641
Date: 2026-12-24
Spec: .jig/project/specs/queue-slot-env.md
Id: 01MANGJAXKD26V2174ES9DC9A6
Deferred: .jig/process/deferred/queue-slot-env.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`jig queue` exports the slot its run holds as `JIG_QUEUE_SLOT`, the number in the `slot-<i>.lock` it locked (0 to the width less one), beside `JIG_QUEUE_RUN` and `JIG_QUEUE_WIDTH`. Sections under `--token` inherit it. A repo's own check script can name a build cache by it; jig makes no directory and knows no build tool.

## Done-when evidence
All at e9a156a0, through `python3 .jig/jig.py queue --`.
- A command finds the number of the slot lock its run holds: `bash tests/smoke.sh queue`, PASS "queue: two runs at once are told two different slots, each the number of the slot lock its run holds". The case alone, 24 runs beside other queue work: 24 PASS.
- A `--token` section sees the same value: PASS "queue: a section under --token is told its run's slot".
- Unset outside `jig queue`: PASS "queue: outside a run no slot is told".
- `rules-workflow.md`, The queue: names the three variables, says slots are the machine's and what to add to a cache's name (a hash of the shared git dir). 315 lines before this job's edit and after it.
- `marketing/FEATURES.md`: the row is in the trunk checkout, sent to the hubnode as text before the code; the file is untracked, so it isn't in this diff.
- `.jig/process/scripts/check.sh`: exit 0.
- Sections run: queue merge_after_sync inbox spaces autostart (106 PASS, 0 FAIL), the last four being those the sync changed. The complete suite is the gate's.

## Review
Round 1, review-work 88af7827..54c0cdec: 1 blocking (the two-slots smoke case could hang when its second run arrived first), fixed by starting the second run once the first's section has run; taken: 2 should-fix (the cache name uses the shared git dir, the token rule says "that waits for one" again), 0 optional; deferred: 2.
Round 2, review-change 54c0cdec..e9a156a0: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1.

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
- [x] docs/commands.md — updated: the `queue` line names `JIG_QUEUE_SLOT`   (1 file)
- [x] docs/data.md — no change because it says nothing of the machine's check queue, the only code changed   (1 file)
- [x] docs/hooks.md — no change because it says nothing of the machine's check queue, the only code changed   (1 file)
- [x] docs/jobs.md — no change because it says nothing of the machine's check queue, the only code changed   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of the machine's check queue, the only code changed   (1 file)
- [x] docs/records.md — no change because it says nothing of the machine's check queue, the only code changed   (1 file)
- [x] docs/workflows.md — no change because it says nothing of the machine's check queue, the only code changed   (2 files)

## Shared files changed
- plugin/templates/jig/jig.py: `cmd_queue` builds the command's environment.
- tests/smoke.sh: three cases in the `queue` section, and the runner clears the new variable as it does the other two.
- plugin/templates/jig/process/rules/rules-workflow.md: The queue states the contract; sentences there were tightened so the file grew by no line.
- docs/commands.md: the `queue` line.
- CHANGELOG.md: one Added line under Unreleased.
- marketing/FEATURES.md: its row, written in the trunk checkout by the hubnode.

## Test by hand
With the plugin's `jig.py`, `jig queue -- sh -c 'echo $JIG_QUEUE_SLOT'` prints 0 on an idle machine; started while another run holds slot 0, it prints 1.

## Left
Nothing. The installed `.jig/` copy meets this at the next `/jig:update`.
