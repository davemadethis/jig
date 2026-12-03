# Handoff: smoke-any-folder

Commit: 4474feaa9ff6fd0b64797facd15bea641b321e71
Date: 2026-12-02
Spec: .jig/specs/smoke-any-folder.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high (reviewer C, who had reviewed c36d2ca)

## Built
`tests/smoke.sh` runs from a folder, and with a temp folder, whose paths have spaces. The commands held in variables (RMAP, JREL, UP, IJ, PJ, Jq) name no path: a one-line `smoke_run.sh`, found on PATH in the run's own folder, starts the checkout's files with `exec`. The token line, `tests/jrel.sh` and the remaining paths are quoted. A `spaces` section fails when this stops working. No `jig.py` change and no new Windows branch.

## Done-when evidence
- Sections from a spaced folder and temp folder: at c36d2ca, `spaces queue python init_old_board sweep designer roadmap` through `jig queue`: 265 PASS, 0 FAIL. An earlier build of the same change, 8fb80c5, ran 58 sections there: 1934 PASS, 0 FAIL. The full suite from a spaced checkout is the gate's. Run straight, without the queue: not run.
- Normal folder at c36d2ca, 58 sections: 1932 PASS, 0 FAIL.
- One way for every system: read from the diff. Suite time: not compared. Windows and Linux: not run.
- The `spaces` case: unbroken, 2 PASS from a normal folder and 4 PASS from a spaced one. It fails (4 FAIL lines) when the spaced run's bin is off PATH, when the outer bin is also respelled `./bin`, and when the spaced run sets no SMOKE_ROOT. At c36d2ca's code it also failed with RMAP, JREL, IJ, PJ, UP or the token line put back. It runs only itself, 11 s at 8fb80c5.
- `check.sh` through the queue: exit 0 at 4474fea from a normal and a spaced folder.
- The normal-folder run at 8fb80c5: 1931 PASS, 1 FAIL, the isolation case. The hubnode edited the real repos list during that run; isolation passed in the later run at c36d2ca.

## Review
- review-work at 13245f8: 0 blocking, 2 should-fix, 2 optional. S1, about 500 call lines changed with a trap for a case written the old way: settled by the smaller rebuild the owner chose. S2, the spaces section missed IJ and PJ: settled, it fails for each. O1, quoting inside other sections is caught only by a full spaced run: that is the gate's complete check. O2, a path with an apostrophe still fails: deferred, with a row in deferred.md.
- review-change at 8fb80c5: 0 blocking, 2 should-fix, 1 optional; all taken, in c36d2ca.
- review-change at c36d2ca: 0 blocking, 1 should-fix; taken in 47e2454.
- review-change at 47e2454: 0 blocking, 1 should-fix, 1 optional; both taken in fc65749.
- review-change at 4474fea: no findings.
Five rounds by three reviewer sessions (A, B, C); A and C each reviewed the job twice.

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
- tests/smoke.sh, tests/jrel.sh: the files the spec is about.
- .jig/ledgers/deferred.md: the row for O2.

## Test by hand
Clone the repo (with history) into a folder with a space; run `python3 plugin/templates/jig/jig.py queue -- bash tests/smoke.sh spaces`.

## Left
The gate's complete check, from a checkout whose path has a space.
