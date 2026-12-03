# Handoff: portable-record-names

Commit: c2009db92756887559c9417497e89503d6722013
Date: 2026-12-02
Spec: .jig/specs/portable-record-names.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- A job's new decision, idea or workaround is a file named `new-<slug>.md` on every system. Windows
  allows no `?` in a file name. The `?` forms in text stay: `D-?<slug>`, `# ?. <title>`, `?-<slug>`.
- A `new-` file counts as cited by its path, or by a relative link from the citing file, so an
  ordinary page with the same name isn't taken for it. A numbered file still matches by bare name.
- The test script keeps `TU` in the `/tmp/…` form on Windows, and two cases ask jig for its command.
- `jig move` and a staged update's refusal print paths with forward slashes.

## Done-when evidence
All runs were on a Mac, through the queue, unless the line says PC. No full suite was run.

- New name everywhere: `smoke.sh decisions`: rc 0, 42 PASS (at 4bfaefa). `smoke.sh rules metarepo
  staging pararepo ideas ideas_fold ideas_meta supersede moves move movein close folders
  cheaper_rounds check_levels merge_after_sync python hardware`: rc 0, 687 PASS (at 75501b3).
  `smoke.sh r6_ints report_fixes spaces`: rc 0, 75 PASS (at 75501b3). After the review's fixes,
  `smoke.sh decisions rules staging ideas supersede move findings cheaper_rounds check_levels
  merge_after_sync ideas_fold spaces`: rc 0, 425 PASS (at 3973ecc).
- The merge numbers it and rewrites citations: `decisions` ("names: jig merge numbers all three,
  and rewrites each citation of a path and of an id") and `folders` pass.
- Text unchanged: `supersede` passes.
- A slug starting with `new-`: `decisions` ("names: 0006-new-cache.md is read as numbered") passes.
- No name Windows forbids: `decisions` ("names: a job commits new-new-cache.md …") passes.
- Docs: `git grep -nF '?-<slug>.md' -- plugin docs` prints nothing.
- `TU` and jig's own command: `check_levels`, `merge_after_sync` and `spaces` pass on the Mac.
  The Windows side is the PC's run below.
- The symptom (PC, the 22 sections at 4bfaefa, as the hubnode reported it): 809 passed, 3 failed.
  131 of the 134 earlier failures pass, with no `OSError: [Errno 22]` naming a record.
- The last three cases: e869e82 fixes them. At c2009db `smoke.sh repos move staging`: rc 0,
  230 PASS. The PC reruns them after the merge, by the owner's word.
- `.jig/scripts/check.sh`: rc 0 at c2009db.

## Review
- 75501b3: 0 blocking, 2 should-fix, 1 optional. All taken, in 3973ecc: a page or record whose name
  ends the same no longer counts as a citation; the test script asks jig for its command; the
  refusal says the file is `new`.
- 3973ecc: 0 blocking, 1 should-fix. Taken, in 4bfaefa: relative links count again.
- 4bfaefa: 0, 0, 0.
- c2009db: 0, 0, 0.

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
- [x] docs/commands.md — no change because it doesn't name a new record's file, or how a citation is matched   (5 files)
- [x] docs/hooks.md — no change because it doesn't name a new record's file   (1 file)
- [x] docs/jobs.md — no change because it doesn't name a new record's file   (5 files)
- [x] docs/metarepos.md — no change because it doesn't name a new record's file   (2 files)
- [x] docs/records.md — updated   (4 files)
- [x] docs/workflows.md — no change because it doesn't name a new record's file   (4 files)
- [x] UNOWNED tests/records.py — no page needed because it is the test suite's own helper

## Shared files changed
All are in the spec's Touches; `tests/records.py` was added to them while building.

- `plugin/templates/jig/jig.py`: where the name is written, read, moved, staged, numbered or refused,
  and the two printed paths.
- The rulesets, templates, skills and `docs/records.md`: they name the file.
- `tests/smoke.sh`, `tests/records.py`: the new name, the new cases and the Windows fixes.

## Test by hand
Nothing to click. On Windows: the PC's rerun of the last three cases, after the merge.

## Left
The PC's rerun of the three cases e869e82 fixes, after the merge. Nothing else.
