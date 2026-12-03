# Handoff: windows-test

Commit: 81520d6b5dbcd36b034fcd13181e45c99f8b838e
Date: 2026-12-02
Spec: .jig/specs/windows-test.md
Review: tier and effort not recorded
Ran: no review: docs-only change, waived by the owner

## Built
The results of testing jig 0.19.0 on one native Windows PC, one row per step, in the spec's Results table. Only the spec changed; no code.

## Done-when evidence
Every step has a pushed result row. Each step's last result:
- Step 1, set up: pass. Windows 11, Python 3.14.10.
- Step 2, the quick check: pass, after its first failure. The Claude Code command-line tool wasn't found then; the rerun had it.
- Step 3, the 11 chosen sections: 335 passed, 8 failed. Those 8 cases passed later, in the runs on the fix.
- Step 4, the whole suite: 2476 passed, 135 failed. The 22 sections with a failure were rerun: 134 cases failed again, and 1 passed (guess: the PC was too busy the first time).
- Step 5, the queue by hand: pass.
- Step 6, a real repo: pass.
- Step 7, updating an older repo: skipped on the owner's word. Its first try was blocked: 0.17.1 can't commit on this PC.
- Step 8, the installed plugin: pass.

Failures have their failing lines or case names, whether they happened again, and guesses marked as guesses. In the long step 4 rows, some failing cases are only counted by section and weren't looked into one by one.
- First cause: the test script failed in a folder whose path has a space. Fixed by smoke-any-folder.
- Main cause: jig named a job's new record `?-<slug>.md`, and Windows doesn't allow `?` in a file name. Fixed, along with the test script's own Windows mistakes, by portable-record-names, merged at 7a34a38.
- The 22 sections on that fix, before it merged: 809 passed, 3 failed. After it merged, with the last 3 cases fixed, `repos` and `move` passed: 133 passed, 0 failed.

The README on trunk says what the results show; the owner approved the wording. The published 0.19.0 notes stay as released. A later release's notes and changelog say what the fix changed, on the owner's word.

## Review
Waived: a docs-only change, by the owner's standing rule. No review was run. `jig reviewed` recorded the waiver.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] no code changed — nothing to fold in

## Shared files changed
None.

## Test by hand
Nothing on this branch to run. Read the Results table in the spec.

## Left
Two limits on what was tested:
- After the fix, the whole suite wasn't rerun on Windows, only its failing sections. Before the merge that was all 22; on the merged fix, only `repos` and `move`.
- Step 7, updating an older repo on Windows, was skipped on the owner's word and stays untested.

No tests were run for this handoff. The complete check is shared with the next batch.
