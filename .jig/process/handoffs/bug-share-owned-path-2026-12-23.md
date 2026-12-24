# Handoff: bug-share-owned-path

Commit: 2f7abdb9325f416bcc50e1f50a0938c823052c1d
Date: 2026-12-23
Spec: .jig/project/specs/bug-share-owned-path.md
Id: 01MA26XHVJ82H72A02RT234JSM
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
`jig share <job> <path>` on the job that owns the path moves it from that job's `owns` to its `shares`, so a second job can share it. The refusal for another job's path names the owns entry and the command that frees it, `jig share <owner> <entry>`, adding "shares the whole glob" only when the entry is a glob. A path the job holds through one of its own owns globs is refused the same way, naming the glob: a glob is never split.

## Done-when evidence
- Owning job moves the path, jobs.json lists it under shares only: smoke `share: on the job that owns a path, moves it from its owns to its shares, and says so` PASS (the owns entry is `lib/**` shared as itself; the move is a string test, the same branch as a plain `x.ts`).
- Second job then shares it: smoke `share: a second job then shares the path` PASS.
- Owner holds `lib/**`, `jig share G lib/a.py` refused naming `lib/**` and `jig share H 'lib/**'`: smoke `share: the refusal names the glob that owns the path and the command that shares it whole` PASS.
- Refusal names `jig share <owner> <path>`: smoke `share: a plain owned file is refused naming its owner's command, with no word of a glob` PASS.
- rules-jobs.md (Owns is narrow on purpose) and docs/commands.md say `share` on the owning job moves the path: see the diff.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh waiting` → rc=0, 32 PASS, 0 FAIL.
- Test sections run: waiting (holds every `share` case).

## Review
Round 1, review-work main..92cd4ca7: 1 blocking (the spec's glob reason tagged [assumed]), 2 should-fix (a path only an own glob covers reads as shared; "whole glob" printed for a plain entry), 1 optional (assert the plain-entry refusal); taken: 1 blocking, 2 should-fix, 1 optional; deferred: 0
Round 2, review-change 92cd4ca7..f40c827f: 0 blocking, 1 should-fix (a path both owned and covered by an own glob reads as moved); taken: 1 should-fix; deferred: 0
Round 3, review-change f40c827f..c8a2654b: 0 blocking, no findings; deferred: 0
Round 4, c8a2654b..2f7abdb9: no review: docs-only change (docs/jobs.md), waived by the owner; deferred: 0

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
- [x] docs/commands.md — updated: the `share` line says it moves a path from owns to shares on the owning job   (1 file)
- [x] docs/data.md — no change because it describes the board's file format, which this leaves as it was   (1 file)
- [x] docs/hooks.md — no change because no hook changed   (1 file)
- [x] docs/jobs.md — updated: Owns and shares now says "It refuses one that another open job owns, naming the command that frees it" (`cmd_share`'s `taken` refusal, `jig share <owner> <entry>`), "On the job that owns a plain path, `share` moves it from that job's owns to its shares" (the `moved` branch), and "a glob moves only whole" (the `covered` refusal for a path one of the job's own owns globs covers)   (2 files)
- [x] docs/metarepos.md — no change because a metarepo's jobs share paths the same way   (1 file)
- [x] docs/records.md — no change because no record type changed   (1 file)
- [x] docs/workflows.md — no change because no step or role changed   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: `cmd_share` only, where the fix lives.
- tests/smoke.sh: the `share` cases in sec_waiting.
- docs/commands.md: the `share` line.
- plugin/templates/jig/process/rules/rules-jobs.md: Owns is narrow on purpose, the `share` sentence.
- CHANGELOG.md: one line under Unreleased, Fixed.
- docs/jobs.md: Owns and shares, the `share` sentence (added to shares for the fold-in).

## Test by hand
On a board where job A owns `x.ts`: `jig share B x.ts` is refused naming `jig share A x.ts`; run that, then `jig share B x.ts` passes and `jobs.json` lists `x.ts` under both jobs' shares.

## Left
Nothing.
