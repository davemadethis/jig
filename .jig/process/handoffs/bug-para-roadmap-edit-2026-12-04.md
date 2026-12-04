# Handoff: bug-para-roadmap-edit

Commit: 78dc48d1368dbbfff54b9ead1535d5456644d4c1
Date: 2026-12-04
Spec: .jig/project/specs/bug-para-roadmap-edit.md
Deferred: .jig/process/deferred/bug-para-roadmap-edit.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high

## Built
A pararepo's `jig roadmap --edit` prints the id of the buffer claim it wrote (`record_roadmap_row` returns it, where it returned None). It also runs only in the pararepo's trunk checkout on trunk: the R5 check in `roadmap_edit`, which skipped pararepos, now applies to every repo kind. It is refused with the metarepo's message before anything is written. `rules-roadmap.md` (Edits) and `CHANGELOG.md` (a Fixed line, and a Breaking line for the refusal) say so.

## Done-when evidence
- `record_roadmap_row` returns the id: smoke "roadmap edit: --edit in pa prints the claim's id, B1, the one the buffer holds" PASS at 78dc48d. With 61755cb's jig.py it FAILs.
- Refused in a job worktree or on another branch, writing nothing: smoke "roadmap edit: in pa, --edit in a job worktree or in the trunk checkout on another branch is refused (R5), writing nothing" PASS at 78dc48d. With 61755cb's jig.py it FAILs.
- Works on trunk as before: every existing roadmap_edit case passes unchanged (53 PASS, 0 FAIL). With 61755cb's jig.py: 51 PASS, and only the two new cases FAIL.
- rules-roadmap.md Edits and CHANGELOG.md: the sentence and both lines are in the diff.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh roadmap_edit` → rc 0, 53 PASS, 0 FAIL.
- Sections run: roadmap_edit, the section this change touches. The pararepo commands' other sections don't reach `--edit`.

## Review
Round 1, review-work 7dc5db0..78dc48d: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 2 (O1, O2, both optional, on the hubnode's word).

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
- [x] docs/commands.md — no change because its `--edit` line says where the edit lands (trunk's checkout, or the open proposal), and that is still true   (1 file)
- [x] docs/hooks.md — no change because it says nothing about roadmap edits   (1 file)
- [x] docs/jobs.md — no change because R1/R5 as it states them are unchanged   (1 file)
- [x] docs/metarepos.md — no change because Editing the roadmap says what a pararepo's edit writes, not where it runs, and what it writes is unchanged   (1 file)
- [x] docs/records.md — no change because its roadmap paragraph names `--edit` only as checking and writing the draft   (2 files)
- [x] docs/workflows.md — no change because no workflow or role changed   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: the fix itself (the `record_roadmap_row` return, and the R5 check in `roadmap_edit`).
- `tests/smoke.sh`: two cases in the roadmap_edit section.
- `plugin/templates/jig/process/rules/rules-roadmap.md`: one sentence in Edits.
- `CHANGELOG.md`: two lines under Unreleased › Fixed.

## Test by hand
In a pararepo, run `jig roadmap --draft`, change one of its scopes, and run `jig roadmap --edit` in the trunk checkout: it prints `added the claim B<n> …`, with the n the new buffer file has. Then make another draft and run `--edit` in a job's worktree: it is refused with `edit the roadmap in the main checkout: R5 …`, and no claim, spec or `propose/` commit appears.

## Left
Nothing. The two optional findings are deferred rows.
