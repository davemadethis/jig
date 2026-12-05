# Handoff: bug-old-handoff-notes

Commit: 232013ceb63787ab60d82df8b38fb6826b9d9c4c
Date: 2026-12-05
Spec: .jig/project/specs/bug-old-handoff-notes.md
Source: another repo hubnode session / 2026-12-04 / the owner (owner), running /jig:feedback: "the push check refuses reviewed merges because it ignores notes in the old .jig/handoffs folder" (staged as feedback-another repo-2026-12-04-old-handoff-notes-block-push.md)
Deferred: .jig/process/deferred/bug-old-handoff-notes.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high

## Built
A metarepo updated from 0.18 or earlier pushes and releases its reviewed merges again. `changed_since`
excuses a handoff note at `flat_paths(HANDOFFS)` (both layouts) and a deferred row in every ledger
jig kept (`OLD_DEFERRED_LEDGERS`: 0.18's, 0.17's, 0.16's), and `deferred_deleted` reads those same
files. A replayed sync is judged by the append files of the trunk it merged (`config_at`) plus
`REVIEWED_LOGS`, beside today's.

## Done-when evidence
- (fix fires): smoke `folders old notes: a 0.17.1 metarepo's merges whose note, deferred row or sync came after the review push once updated` PASS at d779c5e; with jig.py from 823535f the same fixture FAILS, the push refusing merge J, K, A and B "has no review on record".
- (sync): the same case; B synced over a `.jig/decisions.md` conflict jig resolved (merge 08a3481, two parents). The reviewer's mutation `then = appends` refuses B.
- (gate still works): `folders old notes: the push is still refused for a log edit after the review and a hand edit in a sync, naming those merges alone` PASS: exactly two refusals, L's and H's merges.
- (deletion still counts): `folders old notes: an unmerged job whose note commit deletes the old ledger's row still changed something since its review` PASS.
- (each old ledger): `folders old notes: the deferred ledger counts as bookkeeping at every path it had, and no other ledger does` PASS.
- CHANGELOG: the Fixed line under Unreleased.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0.
- Sections run: `python3 .jig/jig.py queue -- bash tests/smoke.sh folders metarepo release merge_after_sync report_fixes ledger_rows`: 250 PASS, 0 FAIL, rc=0.

## Review
Round 1, review-work main...d779c5e: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 3 (1 should-fix, 2 optional, on the hubnode's ruling).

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
- [x] docs/commands.md — no change because no command's behavior changes for the current layout; the fix reads history only   (1 file)
- [x] docs/hooks.md — no change because pre-push still refuses an unreviewed merge; what counts as bookkeeping at old paths is history, which docs don't describe   (1 file)
- [x] docs/jobs.md — no change because the Sync paragraph describes today's append files, still true; the change judges syncs already in history   (1 file)
- [x] docs/metarepos.md — no change because M5 and the push check work as described; only old-layout history is now read correctly   (1 file)
- [x] docs/records.md — no change because the deferred file's path and use are unchanged   (1 file)
- [x] docs/workflows.md — no change because the review, handoff and gate flow is unchanged   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: the fix, in `changed_since`, `is_deferred`, `deferred_deleted`, and the `OLD_DEFERRED_LEDGERS` constant.
- `tests/smoke.sh`: the `folders` section's old-notes cases.
- `CHANGELOG.md`: the Fixed line.

## Test by hand
Nothing to click: in a metarepo set up by 0.17.1 with reviewed merges whose note came after the review, run `/jig:update`, commit, and `git push`: it passes.

## Left
Nothing on this job.
