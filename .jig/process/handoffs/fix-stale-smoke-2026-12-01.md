# Handoff: fix-stale-smoke

Commit: 2d7292c4b768b4cdcccd2711ba4841474973b76f
Date: 2026-12-01
Spec: .jig/specs/fix-stale-smoke.md
Id: 01MA26XHYJK2CMDQDAN2V9WS32
Scope: 1.0.0/release-0-19
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- `tests/smoke.sh`, `entry_globs`: the fixtures that merged, edited and deleted `.jig/product/decisions.md` name `CHANGELOG.md`, where change lines go since records-and-ledgers (65d8f44). Two cases changed beyond a path:
  - "init --para caches products/a.md and products/b.md as files…" (~3567): the expected cache is `./CHANGELOG.md ./PIN ./products/a.md ./products/b.md ./products/x/b.md`, and its `sort` runs under `LC_ALL=C`.
  - "with '**/*.md', a pararepo's cache holds no .jig/ file but the decision records and ideas" (3607-3616): the `ej` metarepo merges one record and one idea through a reviewed branch (`emerge ejd`, since M4 refuses a direct trunk commit) and releases them. The case expects exactly `.jig/product/decisions/0001-one.md` and `.jig/product/ideas/02-two.md` under `.jig/` in the cache, plus `CHANGELOG.md`. Without them the metarepo had no decision files, and the case had nothing to test.
- `jig.py` `decisions_touches`: a staged decisions file in the records shape (`- **Touches:** …`, the shape `staging resolve` takes) now gives its records' pages. Each record is rendered with `render_entry` and read by `entry_touches`, as the log reads it; an old-shape entry is still read as it is. The file's own touch is `.jig/product/decisions/`, as `rules-workflow.md` says, not `CHANGELOG.md`.
- `jig.py`, rig's `append_only` flag: counts the records folder as an append touch beside `append_files`. Each job adds a record file of its own, so a member meeting its group only there is the one most likely kept apart. Without it, "a member that meets its group only in the records folder is flagged" fails.
- `jig.py` `board_follows`: its `git diff` of the working tree carries the `folders` guard's `# jig-path:` mark with its reason (no revision). No logic change.
- `tests/smoke.sh`, `rig_batch`: `sdec` stages records (`srec`) to `.jig/product/decisions/`; the expectations name `.jig/product/decisions/`; a new case, "two record-shape staged decisions files touching one page meet on that page, not only in the records folder". Four messages name the records folder or the decision records and ideas, where they said "the log".
- The spec, amended on the hubnode's word: the guard, the `decisions_touches` fix and the new case in Intent and Done-when; `jig.py` in Touches; Out of scope narrowed to no other `jig.py` change.

## Done-when evidence
- Each failing case names the paths jig uses now and still tests its message: `git diff 185bd8d 2d7292c -- tests/smoke.sh`; no `.jig/product/decisions.md` is left in `entry_globs` or `rig_batch`.
- `decisions_touches` reads records, and the new case: `PASS  rig batch: two record-shape staged decisions files touching one page meet on that page, not only in the records folder`, `PASS  rig batch: a staged decisions file's touches are its records' Touches and the records folder, and two meeting on a page are one group`.
- The `folders` guard: `PASS  folders: the guard: no git call in jig.py reads a path at a revision or in a pathspec outside show_at, exists_at and flat_paths, but the calls marked with their reason`.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh entry_globs rig_batch folders` at 6d62196 → exit 0, PASS 90, FAIL 0 (before the job, `entry_globs rig_batch` gave PASS 30, FAIL 14). After the message edit, `… entry_globs rig_batch` at 2d7292c → exit 0, PASS 45, FAIL 0.
- `python3 .jig/jig.py queue -- .jig/scripts/check.sh` at 6d62196 → exit 0.

## Review
- review-work of 6d62196 (tier 2, effort 2): 0 blocking, 1 should-fix, 1 optional. The `append_only` change was judged right.
  - S1 (should-fix): four smoke messages said "the log" where the assertion checks the records folder (rig_batch ~11108, ~11118, ~11123; entry_globs ~3612). Taken in 2d7292c: messages only, no assertion changed.
  - O1 (optional): name the two entry_globs cases changed beyond a path and the `append_only` change in this note. Taken, under Built.
- review-change of 2d7292c (tier 2, effort 2): 0 findings.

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
- [x] docs/commands.md — no change because it describes `jig decision` and `/jig:repos` at the level of what they do; neither changed (board_follows gained a comment only)   (1 file)
- [x] docs/hooks.md — no change because no hook's behaviour changed: the only change near one is a guard mark comment   (1 file)
- [x] docs/jobs.md — no change because it says nothing about rig's grouping of staged decisions files or the append-only flag   (1 file)
- [x] docs/metarepos.md — no change because the cache's contents and entry globs are unchanged; only the tests follow them   (1 file)
- [x] docs/records.md — no change because records, their Touches and the folder are as it says; this only makes rig read them   (1 file)
- [x] docs/workflows.md — no change because rig's grouping is the rule's in rules-workflow.md, which already names `.jig/product/decisions/`; this page doesn't restate it   (1 file)

## Shared files changed
- `tests/smoke.sh` (shared): the `entry_globs` and `rig_batch` sections only, as Built says.
- `plugin/templates/jig/jig.py` (shared, added on trunk at bb44235): `decisions_touches`, rig's `append_only` line, and one marked line in `board_follows`. Nothing else in the file moved.

## Test by hand
- Stage two decisions files in the records shape whose `- **Touches:**` name the same page, mark both ready, and run `python3 .jig/jig.py rig --json`: they share one group, each member's `shares` holds that page and `.jig/product/decisions/`, and `append_only` is false.

## Left
- Nothing on this job.
