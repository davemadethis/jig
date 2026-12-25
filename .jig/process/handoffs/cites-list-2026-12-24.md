# Handoff: cites-list

Commit: 7356e605cc35e70eb8e2b1535d3b8c28d72ee1ad
Date: 2026-12-24
Spec: .jig/project/specs/cites-list.md
Id: 01MAK8DYBRVBNT7CJ90YEPH2S2
Deferred: .jig/process/deferred/cites-list.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
Every repo keeps `.jig/product/cites.json`, one row per cited file or `#heading` section of any registered repo. `jig cites` lists the rows not read as stamped (changed, missing, behind, not reached); `jig cites stamp` writes a row's `hash`, `at` and `guarded` (the blob id of each guarded file), and `--hold <tag>` moves a held row; `jig cites path` prints a held text's path with nothing new in the work tree. The commit hook refuses a change to a guarded file that the row's stamp doesn't answer (C1), and a changed doc with no changelog line in a `held: true` repo (C2), along with a cites file of the wrong shape. Release refuses on an open row, the gate warns, rig shows a Cites part, and a commit that only re-stamps (a sync settled by one included, when it keeps both sides' rows) needs no review.

## Done-when evidence
- Changed row listed, then empty after stamp; sync on trunk reads no other repo: `smoke.sh cites` "once walked, the list is empty and jig sync on the trunk reads no other repo" PASS.
- Section rows: "a change to another section changes the file's row and not the section's", "a change to its own section changes the section's row", "a heading inside nested fences doesn't end the section" PASS.
- Missing: "a row whose file or heading is gone, or whose heading is there twice, is missing" PASS.
- Guards: "a guarded file changed without its row re-stamped is refused, naming the row", "with the row re-stamped in the same change it passes", "a row never stamped answers nothing", "deleting a guarded file under a row never stamped is refused", "a symlink under a row's guards, stamped, commits" PASS.
- Release: "release refuses a changed row, naming it", "a held row with a newer tag that reads otherwise is behind, and release refuses it", "release passes with no row open", "stamp --hold moves a held row, and release passes" PASS.
- Held row and trunk moving: "a held row is not changed when the cited trunk moves and no newer tag exists" PASS.
- `cites path`: "prints the held text, byte for byte, and git status shows nothing new"; off the machine, "cites path fails naming it" PASS.
- Release with the repo absent: "release refuses naming it" PASS.
- `held: true`: "a docs repo with held: true refuses a changed doc with no changelog line", "the same repo without the key takes the change" PASS.
- Any repo: the cited docs-a is plain git with code, in no family and no jig; "a clone of only a feature branch is read at its origin's trunk, and a repo with no origin at its master" PASS.
- Pages: rules-docs.md § Cites; docs/commands.md rows for `cites`, `stamp`, `path`, `--hold`; marketing/FEATURES.md row (trunk checkout, untracked).
- Run at a0e0bc03 (code unchanged since; check rerun at 7356e605, rc 0): `jig queue -- .jig/process/scripts/check.sh` rc 0; `jig queue -- bash tests/smoke.sh cites inbox merge_after_sync spaces autostart rig` 145 PASS rc 0 (cites alone at 53f3f6a5: 35 PASS). Earlier rounds also ran rules, release, cheaper_rounds, entry_globs, metarepo, update, page_contract. The touched set is named by `jig next`; the complete suite is the gate's.

## Review
Round 1, review-work main..8d183e5e: 2 blocking, taken: 6 should-fix, 2 optional; deferred: 0
Round 2, review-change 8d183e5e..e168582c: 1 blocking, taken: 3 should-fix, 3 optional; deferred: 0
Round 3, review-change e168582c..a0e0bc03: 0 blocking, taken: 0 should-fix, 0 optional; deferred: 4
Round 4, review-change a0e0bc03..7356e605: 0 blocking, taken: 0 should-fix, 0 optional; deferred: 0 (docs-only fold-in, review waived by the owner). Each sentence and the code it states:
- docs/hooks.md:19-21, C1 and C2 in the commit hook: `cites_rules` plugin/templates/jig/jig.py:7760-7781 (C1 at 7776-7778); C2 `log_line_rule` called at jig.py:1037-1038 when the config sets `held`.
- docs/jobs.md:140-142, a re-stamp-only commit and a sync matching both sides apart from stamps need no review: `job_changes` jig.py:3399-3401 (`all` over the sides) and `restamp_only` jig.py:7783-7789.
- docs/workflows.md:98, the Sync row: the same code, jig.py:3399-3401 and 7783-7789.
- docs/records.md:193-195, release refused on an open cites row or a malformed file: `cites_problems` called at jig.py:10827, built from `cites_report`.
Strikes: 2 of 3 (rounds 1 and 2). Round 1 brought in the per-file `guarded` stamp, so two jobs under one row each answer for their own file, plus shape checks in every reader. Round 2: a sync must keep both sides' rows; trunk is read without picking a branch; a never-stamped row answers nothing; symlinks are hashed as the index holds them; and, sweeping the class, repeated headings and ambiguous repo names are named, never silently picked. Round 3's four should-fix rows are in the Deferred file.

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
- [x] docs/commands.md — updated: the `cites` bullet in Jobs (line 101), the command row (172) and the `stamp`, `path` and `--hold` rows (263-265)   (3 files)
- [x] docs/data.md — no change because cites touch no database rule; the page's sentences on jig.py's data checks still hold   (1 file)
- [x] docs/hooks.md — updated: the pre-commit bullet names C1 and C2 (lines 19-21)   (1 file)
- [x] docs/jobs.md — updated: § Sync names a re-stamp-only commit, and a sync whose cites file matches both sides apart from stamps (lines 140-142)   (3 files)
- [x] docs/metarepos.md — no change because a pararepo still reads its metarepo at its trunk; `meta_trunk` now calls `repo_trunk`, which keeps the config's trunk first   (1 file)
- [x] docs/records.md — updated: § Staging names the cites refusal at release (lines 193-195)   (3 files)
- [x] docs/workflows.md — updated: the Sync row (line 98)   (4 files)

## Shared files changed
- plugin/templates/jig/jig.py: the cites part, C1/C2 in check_rules, the release, gate and rig wiring, and the parser.
- tests/smoke.sh: `sec_cites`, `cites` in UNITS, and cites.json in sec_rules' template list.
- docs/commands.md: the `cites` rows. CHANGELOG.md: one line under Unreleased.
- plugin/skills/rig/SKILL.md: the picture's Cites part. rules-workflow.md and rules-handoff.md: a re-stamp-only commit needs no new review. plugin/skills/reviewer/SKILL.md: the same, for finding 7.
- marketing/FEATURES.md (trunk checkout, untracked; the hubnode allowed it): the cites-list row.

## Test by hand
In a repo, register a second repo with `jig repos add`, add a row to `.jig/product/cites.json` and run `jig cites stamp <cite>`. Change the cited text there; `jig cites` lists the row as changed and `jig rig` shows it under Cites. Change a guarded file here and commit: the hook refuses with C1 until `jig cites stamp`.

## Left
Nothing on the spec. Round 3's four should-fix findings are deferred to the release's retro (Deferred file).
