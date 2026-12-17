# Handoff: fix-close-smoke

Commit: 338059824f1902316d0eef5d2c466e43a9ed8200
Date: 2026-12-01
Spec: .jig/specs/fix-close-smoke.md
Id: 01MA26XHYJM9CA0GA664MW7B3E
Scope: 1.0.0/release-0-19
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high

## Built
- `tests/smoke.sh`, the `close` section: the two cases that still named `.jig/product/decisions.md` and `.jig/product/ideas.md` now name the records and the ideas folder that records-and-ledgers (65d8f44) put in their place.
- "jig rig --close resolves the request…": counts `Use d1` in the record files, `.jig/product/decisions/[0-9]*.md` (the README index left out), once.
- "by hand, the title-only match…": expects resolve to print `.jig/product/ideas/?-use-sqlite.md written`, and counts `Use SQLite` twice across the records and `.jig/product/ideas/*.md`. Its cleanup removes that idea file in place of `git checkout` of the two old files.
- One fixture line changed beyond a path, the dc.md stage line: its destination is `.jig/product/decisions/` and its body an `srec 'Use SQLite' proposed 'none — storage choice'` record, in place of `.jig/product/decisions.md` and a `### D-?sqlite` log entry. Resolve refuses the old destination ("not .jig/product/decisions/") and finds no `# ?. <title>` record in the old shape, so a change of paths alone can't pass.

## Done-when evidence
- The two cases name the paths jig uses now: `git diff dc94bdd 3380598 -- tests/smoke.sh` shows `.jig/product/decisions/[0-9]*.md`, `.jig/product/decisions/` and `.jig/product/ideas/` in them, and neither old file.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh close` at 3380598 → exit 0, PASS 47, FAIL 0, among them `PASS  close: jig rig --close resolves the request, leaves the decisions file staged, and the log holds the entry once` and `PASS  close: by hand, the title-only match isn't taken for the log's entry: resolve adds the new one, a proposal, as an idea`.
- `python3 .jig/jig.py queue -- .jig/scripts/check.sh` at 3380598 → exit 0.

## Review
review-work of 3380598 (tier 2, effort 2), recorded by the hubnode: 0 blocking, 0 should-fix, 2 optional.
- O1 (optional): the "once" count's `[0-9]*` glob misses a `?-` record. Deferred: a row in `.jig/ledgers/deferred.md`; the same case's `! grep d1.md` and clean status catch that copy.
- O2 (optional): the dc.md stage line changed beyond a path. Taken: named under Built and Shared files changed, with why.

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
- [x] no code changed — nothing to fold in: the diff is two smoke cases and one fixture line in `tests/smoke.sh`; no page describes them

## Shared files changed
- `tests/smoke.sh` (shared): the two `close` cases' paths, their cleanup line, and the dc.md stage line (destination and body moved to the records shape, since resolve refuses the old destination: O2). Nothing else in the file moved.

## Test by hand
- Nothing to click: `python3 .jig/jig.py queue -- bash tests/smoke.sh close` prints 47 PASS, 0 FAIL.

## Left
- Nothing on this job.
