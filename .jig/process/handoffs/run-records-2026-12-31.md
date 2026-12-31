# Handoff: run-records

Commit: 5271b2cd23f1ef8aafc4560466fa433ed1757c64
Date: 2026-12-31
Spec: .jig/project/specs/check-records.md
Id: 01MA26XHVKCRXGWP2V3DKH2164
Replaces: .jig/process/handoffs/run-records-2026-12-30.md
Deferred: .jig/process/deferred/run-records.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Part 2 of the spec, what each step owes. The spec is complete with it; part 1 (what a run records) is in `run-records-2026-12-30.md`.
- A gate asks for the quick check and the tests the job touches: its systems', those of the systems that depend on them, and each test file that imports a changed file. Never the complete suite.
- The complete suite runs on trunk, once for every merge since the last. `mark --batch` and `Check: batch` are gone.
- A pass is kept until something touches the test, so a fix, a sync or a check after a failed one runs only the rest. `queue --full --again` runs everything.
- A release alone needs a run of everything. A skipped optional step holds up only a release. Pages and jig's records spend no check but the quick one.
- `jig checked --owner "<words>"` records the owner accepting a job without some of its tests.

What a hubnode does differently, from the first gate run by a jig that holds this:
1. `jig gate <job>` prints the quick check and one list of tests. The checker runs those, with this repo's command after `--`: `bash tests/smoke.sh <sections>`. Nobody runs `jig queue --full` in a gate; it refuses there.
2. `jig mark <job> gated`, with no `--batch`. After a fix or a sync, gate again: the list holds only what failed or was touched.
3. After the merges, `jig next` on trunk names one check and how many merges it covers. One checker runs it in `jig checkout check`'s checkout.
4. A release takes that run if it passed the first time. If it carried tests or skipped a step, run it with `--again`.

This repo gates with its installed release, so 1 to 4 start here once `.jig/` is updated to a release with this in it. This job's own gate still goes by the installed one.

The number asked for, counted from the map and the imports, nothing run: over the ten merges before part 1 that changed code, the gate would have asked for 95, 89, 89, 0, 94, 67, 4, 78, 8 and 82 of the 94 or 95 tests the map names. Half are 80 or more; the mean is 61. A job in one leaf system gets a short list. Most jobs here change several systems, and 14 to 20 others `depends` on those, so the first gate of a wide job stays wide. What gets much shorter is each rerun after it. Shorter first gates here need a leaner `depends` in the map or narrower jobs, not a change to this rule.

Interpreted:
- `jig next` counts merges since the last recorded complete check, or since the last release tag where none is recorded.
- The quick check is still required when the owner accepts a partial check.
- A change to `.jig/process/config.json` counts, so a release's risk answers go in before its check.
- In a docs-only repo any change after the reviewed commit still refuses the merge: its pages are the product. The spec's line on pages is about tests, and without this unreviewed text could land.
- `jig queue --part <name>`: a name that is both a test's and a system's is the test's, so a gate's list reads back as itself.
- A complete check after a failed one also carries a pass from the fix's own gate when a later merge touched nothing of that test. The spec's "that still count by the rule above" says so; its line "carries only what trunk's own checks passed" can be read against it. The other reading runs more. For the owner to confirm; a release runs everything either way.

## Done-when evidence
- What a change touches, kept passes, what a complete check starts with and when it counts: `python3 .jig/jig.py queue -- bash tests/smoke.sh owed` at 5271b2cd: exit 0, 74 PASS, 0 FAIL (the `touched:`, `kept:`, `carry:`, `counts:` cases).
- The gate's list, the mark, a tip with only pages after the gate, `checked --owner`, a reserved number credited to its job, trunk's step and its count, trace, `--again`, the release's refusals, the stop hook's skipped step: the end-to-end cases of the same run.
- `queue --full` refused in a gate's checkout, `--force`, a skipped step, a repo with no `check.sh`: `… smoke.sh owed check_levels no_check systems release` at 61affe4f: exit 0, 268 PASS, 0 FAIL.
- Quick check: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at 5271b2cd: exit 0.
- The rule against the model it came from, 20,000 random sequences: broken: none.
- `release.sh` runs no suite: read. The pytest example's exit 5 is fixed on the page; not run, since pytest isn't installed here.
- `marketing/FEATURES.md` is git-ignored: its four rows are with the hubnode, to paste in.
- Sections run on this part: owed, systems, rules, board_split, metarepo, staging, cites, release, r6_takes, r6_ints, reserve_order, workflow, next, hardware, report_fixes, slash_names, touches, touches_terms, cheaper_rounds, no_check, check_levels, wave, close, queue, data, svg, role_line, help, structure, homes, agents_lines, page_contract, headings, glossary, links, modules, update, removals, versioning, decide, merge_after_sync, worktrees, survey. Each one's last run has no FAIL; most ran before the review's fixes. The complete suite was not run.
- `owed` is a new section the map on trunk doesn't list yet: run it by name at this gate. The hubnode adds it to `reviews`' tests in the same step as the merge.

Existing tests changed, all from this spec:
- tests/smoke.sh § systems: three `next` cases expect one list line; the setup gains a `check.sh` and `tests/test_net.py` ← jig names what is still to run
- tests/smoke.sh § merge_after_sync: the gate prints the quick check, and the job's checks run before the mark ← each job tests only what it touched
- tests/smoke.sh § next: a gate's checkout with nothing run, a stale gate, and what is to run there ← the same
- tests/smoke.sh § worktrees: the gate prints the quick check and never `--full`; the `check.sh` that isn't executable is tried in a check's checkout ← the same
- tests/smoke.sh § no_check: the gate prints what is to run; the `--batch` cases are trunk's step; a skipped step holds up only a release; the removed-check refusal has no `--batch` form ← the complete suite runs on trunk; a skipped optional step
- tests/smoke.sh § release: a trunk check runs before each release; the failing `check.sh` case uses `--force` ← a release alone asks for a run of everything
- tests/smoke.sh § check_levels: the mark and gate cases read the quick check and the job's tests; `queue --full` is refused in a gate's checkout; the `Check:` trailer and `--batch` cases went with the flag; trunk's step says how many merges ← the same three
- tests/smoke.sh § check_levels, kill, mute and counts: `--again`, or a runner that names nothing, so nothing is carried; forged records gain `carried` and `written` ← a complete check after a failed one carries
- tests/smoke.sh § check_levels, `record --part: a system runs its test files…`: runs under another `JIG_TARGET` ← a part run starts with the tests that count
- tests/smoke.sh § check_levels, `checked: records the newest run…`: on trunk's check, not a gate's ← the complete suite runs on trunk
- tests/smoke.sh § workflow: the Job line has no check step ← FLOWS

## Review
Round 3, review-work main...974f524d: 2 blocking, both fixed: `queue --part` crashed on a complete check that hadn't ended; two changed tests weren't listed. taken: 4 should-fix, 0 optional; deferred: 2 optional. A third optional, the FEATURES rows, is answered above.
Round 4, review-change 974f524d..61affe4f: 0 blocking. taken: 1 should-fix, 1 optional; deferred: 1 optional
Round 5, review-change 61affe4f..5271b2cd: 0 blocking. taken: 0; deferred: 2 optional

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated   (4 files)
- [x] docs/data.md — no change because it says nothing of gates or checks   (1 file)
- [x] docs/hooks.md — no change because a skipped step holding up no stop, and whose number a merge carries, are details it doesn't state   (2 files)
- [x] docs/jobs.md — updated   (4 files)
- [x] docs/pages.md — no change because only the import reader moved out of its code, with the same answers   (2 files)
- [x] docs/release.md — updated   (3 files)
- [x] docs/reviews.md — updated   (8 files)
- [x] docs/systems.md — updated   (2 files)
- [x] docs/update.md — no change because it describes nothing that changed   (1 file)
- [x] docs/workflows.md — updated   (5 files)

## Shared files changed
- `src/jig/reviews/steps.py`, `src/jig/commands/main.py`, `tests/smoke.sh`, `docs/queue.md`, the hubnode skill: shared with cross-flavor-interop. Whichever syncs second rebuilds `jig.py`.
- `src/jig/hooks/rules.py`: a gated commit its branch has moved past is still its job's, so R6 doesn't refuse the merge.
- `src/jig/systems/owners.py`, `src/jig/pages/levels.py`: the import reader moved to `systems`, where both callers may use it.
- `assets/roles-and-flows-*.svg`: redrawn, since Job, Batch and Release changed; the merge redraws them.
- `CHANGELOG.md`: lines added only, by R3. Two lines from part 1 are now wrong and are trunk's to edit: "in a gate's checkout or the one `jig checkout check` makes" loses the gate, and "A run that skipped one is not a complete check … don't take it" becomes "Each step says what was skipped, and only `jig release` refuses such a run."

## Test by hand
In a repo on this jig with a `check.sh`: hand a job off, `jig gate <job>`, run the two lines it prints, `jig mark <job> gated`. Break one test, fix it, and gate again: the list holds that test and what the fix touches.

## Left
Nothing on this job. The owner's answer on the last Interpreted line above. `skills/decide`'s example card still says a merge had "its complete check": a deferred row.
