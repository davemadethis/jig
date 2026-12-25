# Handoff: survey-page-paths

Commit: 4489ce0181728f93c8a6b9bd8a656e3c91c3406c
Date: 2026-12-25
Spec: .jig/project/specs/survey-page-paths.md
Id: 01MA26XHVYJQ625RJK84VR3PVB
Deferred: .jig/process/deferred/survey-page-paths.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`jig survey` lists `page:line: path` for each backticked path a page under `docs/` names that trunk once held and no longer has (`gone_paths` in `--json`), a folder and a `path:line` included. It refuses nothing. The survey skill says what to do with a listed path.

Interpreted: the spec's "no longer exists" is a path trunk deleted or moved. Listing every backticked path not on trunk gave 94 lines on jig's own docs; the ones read were examples, patterns, config keys, short file names or `.jig/` files this repo doesn't hold. So a mistyped path that never existed is not listed. Not read: decision records, ideas, the changelog, `README.md`, datasheets, fenced code and `not_docs` files.

## Done-when evidence
- A page naming `src/gone.py` is listed after the file is deleted, with page and line, and a backticked command is not: `smoke.sh survey` PASS "survey: a backticked path trunk deleted is listed with its page and line, a folder and a path:line too; a command, a fenced line and a path never on trunk are not".
- It refuses nothing: PASS "survey: prints the gone path and exits 0, and the commit hook's rules refuse nothing for it". The skill's part: `plugin/skills/survey/SKILL.md`, "Paths trunk no longer has".
- Check and the `survey` section, through `jig queue`: at 4489ce01, `check.sh` rc=0 and `smoke.sh survey cites` rc=0, 39 PASS, no FAIL (4 of them `survey`).
- Sections run: survey rules touches touches_terms systems at e1537308 (187 PASS); survey merge_after_sync inbox spaces autostart at 136e1042 (79 PASS), where the subfolder case fails with only `--full-tree` taken out; survey cites at 4489ce01 (39 PASS).

## Review
Round 1, review-work 88af7827..e1537308: 0 blocking; taken: 1 should-fix (run from a subfolder, survey listed paths trunk still has), 0 optional; deferred: 2.
Round 2, review-change e1537308..136e1042: 0 blocking; taken: 0 should-fix, 1 optional (git's `diff.relative=true` hid the deletions from a subfolder); deferred: 0.
Round 3, review-change 136e1042..4489ce01: 0 blocking, no findings; taken: 0; deferred: 0.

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
- [x] docs/commands.md — updated: the `survey` line says it lists each path a page names that trunk no longer has   (2 files)
- [x] docs/data.md — no change because it names survey only for a missing `schema check` step, which is as it was   (1 file)
- [x] docs/hooks.md — no change because no hook changed   (1 file)
- [x] docs/jobs.md — no change because it says nothing of survey, and `touches_spans` reads a Touches section as before   (1 file)
- [x] docs/metarepos.md — no change because it names survey only for what breaks a metarepo's shape, which is as it was   (1 file)
- [x] docs/records.md — no change because it names survey for the systems map, the promises and the homes, none of which changed   (2 files)
- [x] docs/workflows.md — no change because it names survey only as the checker's step and a workflow   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: `gone_paths` and its lines in `cmd_survey`; `path_spans`, split out of `touches_spans` so both share one path test.
- tests/smoke.sh: the new `survey` section and its name in `UNITS`.
- plugin/skills/survey/SKILL.md: what to do with a listed path.
- docs/commands.md: the `survey` line.
- CHANGELOG.md: one line under Unreleased, Added.
- marketing/FEATURES.md: not touched, as it is untracked; its row was sent to the hubnode as text.

## Test by hand
In a jig repo, commit a page under `docs/` naming a file in backticks, delete the file and commit, then run `python3 .jig/jig.py survey`: the page, line and path print under "Paths a page names that trunk no longer has".

## Left
Nothing.
