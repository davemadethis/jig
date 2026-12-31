# Handoff: empty-check

Commit: 7abed8f41e2f32dba62955a71d0038645e83ef25
Date: 2026-12-30
Spec: .jig/project/specs/empty-check.md
Id: 01MA26XHVRKZYND2SDBNN6HXTY
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
- `jig init` writes no `check.sh`. Its template is `.jig/process/templates/check.sh`, and `/jig:init` writes the repo's from it once the code shows a command. `jig update` removes one that holds nothing but the template, named in the dry run first.
- A repo with no `check.sh` goes from open to release with no check started, asked for or refused, and nothing recorded as passed.
- The template's `need` fails a step whose tool is missing. Its `--optional` form records the step and reason, and such a run is not a complete check. `jig survey` lists the lines that go on without their tool.
- Which `check.sh` is read: a gate, `mark gated` and next's gate step read the gate's checkout, so a job that adds the first one runs it. The release, a plain `jig checkout check` and the wave's checker count read trunk's. Lines before a gate exists (next, mark, merge) read trunk's, or the first one the job adds. Survey, status, update and the Stop hook read the folder they run in.
- This corrects the hubnode's ruling that trunk decides for a gate: trunk decides only the refusal of a job that removes the check it has. `jig gate` and both `jig mark gated` forms refuse that job; the owner's removal is made on trunk, then `jig sync`.

## Done-when evidence
Smoke cases are in `tests/smoke.sh` § no_check unless named otherwise; all passed on 7abed8f4 (`python3 .jig/jig.py queue -- sh -c '.jig/process/scripts/check.sh; bash tests/smoke.sh no_check wave next'`: check rc=0, smoke rc=0, 139 PASS, 0 FAIL).
1. init writes none: "init writes no check.sh, brings its template, and AGENTS.md names no check"; `/jig:init` step 3, text reviewed.
2. update removes only an unfilled one: the four "update:" cases. One tests the function on the template and on the two older ones that repos still hold (v0.13.0 and v0.24.0; v0.9.0's fixture was dropped, since no repo holds it). Comments a repo added don't keep the file, as the spec says; any other line does.
3. No check, open to release: the "no check:" cases, a job that removes the check, one that adds the first and one opened before a removal included.
4. Survey and AGENTS.md: "survey doesn't call it missing...", "an unfilled template is listed under Removed... and the AGENTS.md line to take out".
5. Systems whose tests nothing runs: "survey ... names the systems whose tests nothing runs", "jig next says nothing runs the systems' tests".
6. Quick part alone: "levels: a check with commands in its quick part alone is whole...".
7. The helper: the four "need:" cases.
8. Silent skips: the two "survey:" cases on lines that go on when a tool is absent.
9. The record: the "skipped:" cases.
10. Registered repos, read only, by a script that ran the built `unfilled_check` and `silent_skips` over each: 4 hold an empty check (4 expected), 2 a flagged line (2 expected). Lines, by `git diff --numstat` from the merge base to 7abed8f4: `src/jig` +281 -76, rulesets +30 -12.
11. `marketing/FEATURES.md` is not tracked: the rows go to the hubnode with this handoff.
12. The quick check and the touched sections passed while building.

Sections run, by commit:
- 7abed8f4: no_check, wave, next (139 PASS)
- 1415517f: no_check, next, cheaper_rounds (130 PASS)
- 1415517f before its last small edits, which the line above covers: no_check, worktrees, rig, rig_batch, wave, next, check_levels, report_fixes, merge_after_sync, help, python, data, firmware, agents_lines, page_contract, cheaper_rounds (508 PASS)
- 847b1e8f: those of release, workflow, role_line, svg, survey, update, rules and queue, with others (519 PASS); they were not rerun after it

Not run: the other sections `jig next` names, since `src/jig/base/paths.py` touches every system. The batch's complete check covers them. `no_check` is not in the systems map yet, so the list `jig next` prints leaves it out; it was run by name.

Existing tests changed, all in `tests/smoke.sh`:
- `tests/smoke.sh` § worktrees, next, report_fixes, page_contract, check_levels, release, merge_after_sync (setups): the helper `withcheck` writes a check.sh, which init no longer does ← spec, Done when 1
- `tests/smoke.sh` § rig (WV) and § wave (WP), setups: `withcheck`, so the pool still counts a checker ← spec, Done when 3; review 2
- `tests/smoke.sh` § rules, "init: .jig/ holds ...": the list has templates/check.sh and no scripts/check.sh, four scripts ← spec, Done when 1
- `tests/smoke.sh` § rules, the two plugin-hook cases: no saving and restoring of a check.sh that isn't there ← spec, Done when 1
- `tests/smoke.sh` § check_levels, "two levels": uses `withcheck` ← spec, Done when 1
- `tests/smoke.sh` § agents_lines, setup: anchors on `- run:` ← spec, Done when 4
- `tests/smoke.sh` § python, cleanup: removes check.sh in place of a git checkout of it ← spec, Done when 1
- `tests/smoke.sh` § data, § firmware, survey cases: check.sh made from the template by uncommenting its `need` line ← spec, Done when 1 and 7
- `tests/smoke.sh` § the setup every section shares: JIG_SKIPPED is unset with the queue's variables ← spec, Done when 9; review 1

## Review
Round 1, review-work main..e725229f: 3 blocking, 0 should-fix, 1 optional; taken: 1 optional; deferred: 0
- The template's optional form let a step that ran and failed pass → it is now `if need --optional ...; then <step> || fail ...; fi`, with an example and a failing-step case.
- jig's own suite would write its test skips into the run around it, so every complete check here would read as not complete → the sections unset JIG_SKIPPED; a run with it set from outside left that file empty.
- With no check.sh, the hubnode, release and checker steps, the fixed rule and `jig checkout check` still asked for a check → each asks only where there is one, and the fixed rule gains that clause alone. The hubnode's question on a job that deletes trunk's check.sh was answered here too: gate and mark refuse it.

Round 2, full e725229f..0e5ef6f3: 1 blocking, 1 should-fix, 2 optional; taken: 1 should-fix, 2 optional; deferred: 0
- The text said trunk where the code reads the checkout, which would stall a job adding the first check → fixed at the four sites, and a sweep found four more: two lines of `jig next`, `docs/reviews.md` and a sentence of `rules-workflow.md`.

Round 3, review-change 0e5ef6f3..1415517f: 0 blocking, 1 should-fix, 2 optional; taken: 1 should-fix, 2 optional; deferred: 0
Round 4, review-change 1415517f..7abed8f4 (round 3's three small fixes): 0 blocking, 0 should-fix, 0 optional; deferred: 0

## Fold-in
- [x] docs/base.md — no change because it names the kinds of folder in .jig/, not the files   (1 file)
- [x] docs/commands.md — updated   (2 files)
- [x] docs/jobs.md — no change because it describes a batch and the hooks, which are the same where a repo has a check   (3 files)
- [x] docs/pages.md — no change because its templates list doesn't name check.sh   (1 file)
- [x] docs/queue.md — no change because `JIG_SKIPPED` is on docs/commands.md and in rules-workflow.md, and nothing it says about runs changed   (1 file)
- [x] docs/release.md — updated   (3 files)
- [x] docs/reviews.md — updated   (7 files)
- [x] docs/rig.md — updated   (2 files)
- [x] docs/survey.md — updated   (1 file)
- [x] docs/systems.md — no change because the tests a change runs are named as before   (1 file)
- [x] docs/update.md — updated   (5 files)
- [x] docs/workflows.md — updated   (3 files)
- [x] ENDING .sh (plugin/templates/jig/process/templates/check.sh) — code (write "code_endings": [".c", ".h", ".cpp", ".ino", ".rs", ".ts", ".tsx", ".js", ".jsx", ".py", ".go", ".swift", ".sh"] in .jig/product/systems.json (it replaces jig's default list, so keep those endings that are code), and give each file a system) or not code ("ending:.sh": "exception: <the owner's reason>" in .jig/process/config.json findings), answered on trunk by the hubnode: not needed. The file only moved; the map's `reviews` code takes its new path with the merge (Left), and its other .sh files are listed there by path

## Shared files changed
- The board's shares, each for the spec's Touches or a review finding above. `rules-handoff.md`, the adopt and usher skills: sentences a repo with no check.sh made untrue. The hubnode, release and checker skills, `roles.py` and `checkouts.py`: round 1. `rig.py` and `wave.py`: round 2.
- `docs/**`: the pages below. `CHANGELOG.md`: two lines under Unreleased.

## Test by hand
In a repo whose check.sh was never filled in: `jig update` lists it under Removed with the AGENTS.md line to take out, and `--apply` removes it.

## Left
On trunk with the merge, by the hubnode, in `.jig/product/systems.json`: add `no_check` to the tests of `reviews`, and change `plugin/templates/jig/process/scripts/check.sh` in its code to `plugin/templates/jig/process/templates/check.sh`.
