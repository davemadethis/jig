# Handoff: trunk-records

Commit: df288517d25f22578113289c981a1a6c5e760e7f
Date: 2026-12-14
Spec: .jig/project/specs/bug-trunk-records.md
Id: 01MA26XHYF0CTQVSMPKRF7DANH
Deferred: .jig/process/deferred/trunk-records.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
`jig staging resolve` of a decisions file on trunk numbers its records and ideas as `jig merge` would (give_numbers/cite_numbers, now shared with number_placeholders), in the file's order. It rewrites the placeholder citations among them, prints each number given, and stages them with the decisions README; a held file's resolve commit takes them. In a job's worktree it writes `new-<slug>.md` as before. On a metarepo's trunk it refuses, naming a job. M2's refusal of an unnumbered record on trunk names `jig staging resolve` (only a job, on a metarepo's trunk), and `jig merge --number` only mid-merge. rules-staging.md, rules-decisions.md and a CHANGELOG Fixed line say so.

## Done-when evidence
- Resolved on trunk, prints the number and the hook takes the commit: smoke `decisions`, "trunk records: resolved on trunk … numbered, the number printed" and "… a commit trunk's hook takes" PASS.
- Two records, the second's Replaces naming the first by placeholder: "trunk records: two records … numbered in order and the citations read the numbers" PASS (0002 superseded by 0003, 0003 "Replaces 0002").
- In a job's worktree, new-<slug>.md, numbered by `jig merge`: "trunk records: in a job's worktree the same resolve writes new-<slug>.md, and its merge numbers it" PASS; "… a second record of that title is refused" PASS.
- M2's refusal names `jig staging resolve`, never `jig merge --number` outside a merge: "trunk records: a record written by hand on trunk as new- is refused …" PASS; the existing conflicted-merge test still names `jig merge --number` PASS.
- rules-staging.md (lines 17–20 and the resolve paragraph) and rules-decisions.md (Numbers) say a resolve on trunk numbers its records: done.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh staging decisions report_fixes r6_ints close` at 95bebfa → 266 PASS, 0 FAIL. Earlier, at 068144d: `decisions` 49 PASS; staging r6_ints report_fixes close consolidate family_items feedback folders holds inbox move moves pararepo pin_bump repos rig rig_batch roadmap staging_batches → 938 PASS, 0 FAIL; after the sync (88278fc), decisions staging → 147 PASS, 0 FAIL.
- Sections run: staging, decisions, report_fixes, r6_ints, close, consolidate, family_items, feedback, folders, holds, inbox, move, moves, pararepo, pin_bump, repos, rig, rig_batch, roadmap, staging_batches (every section that resolves a decisions file). The rest of `jig next`'s list is the gate's complete suite.

## Review
Round 1, review-work 5512aa2..88278fc: 0 blocking; taken: 2 should-fix (M2's message on a metarepo's trunk names only a job; a metarepo trunk's decisions resolve refuses, naming a job, smoke case), 3 optional (a job-worktree "exists" test, ideas named in the rules, the spec's (c) reason retagged [seen]); deferred: 0. Fixed in 95bebfa.
Round 2, review-change 88278fc..95bebfa: 0 blocking; taken: 1 should-fix (rules-staging.md's decisions-file line still said every record lands as `new-<slug>.md`), 0 optional; deferred: 1 (the Deferred file). Fixed in df28851.
Round 3, 95bebfa..df28851: no review: docs-only change, waived by the owner. The changed sentence (rules-staging.md lines 17–20): "A decisions file holds records, … and its destination is `.jig/product/decisions/`: each lands there, an open or proposed one as an idea in `.jig/product/ideas/`, numbered on trunk and as `new-<slug>.md` in a job (below, at `resolve` of a decisions file)." The code it states: cmd_staging's decisions branch in plugin/templates/jig/jig.py. It picks IDEAS or DECISIONS by IDEA_STATUS and writes `new-<slug>.md`. When `on_trunk(...)` and `load_meta(trunk) is None`, it renames to the numbers give_numbers gives and rewrites with cite_numbers. On a metarepo's trunk it dies, naming a job.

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
- [x] docs/commands.md — no change because its staging line says resolve lands a file and how a held one commits, nothing about where a record is numbered   (1 file)
- [x] docs/data.md — no change because it covers the data standard, which this doesn't touch   (1 file)
- [x] docs/hooks.md — no change because it names M2 only as refusing an unnumbered or reshaped record, still true; the refusal's wording is not quoted   (1 file)
- [x] docs/jobs.md — no change because job numbering by `jig merge` is unchanged   (1 file)
- [x] docs/metarepos.md — no change because it says records reach a metarepo by a merge, which the new refusal keeps   (1 file)
- [x] docs/records.md — no change because its Decisions section describes a job writing `new-` and the merge numbering it, still true; it says nothing of staging resolve   (3 files)
- [x] docs/workflows.md — no change because no workflow step changed: resolve stays the hubnode's step on trunk   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: cmd_staging's decisions resolve, give_numbers/cite_numbers split out of number_placeholders, finish_held's `extra`, M2's refusal text.
- plugin/templates/jig/process/rules/rules-staging.md, rules-decisions.md: say where a resolve's records are numbered.
- tests/smoke.sh: the new "trunk records" block in `decisions`; tests in staging, r6_ints, report_fixes and close that expected `new-` on trunk, or a metarepo's trunk resolve, updated.
- CHANGELOG.md: one Fixed line under Unreleased.

## Test by hand
In a throwaway repo on main: stage a `kind: decisions` file holding one record, run `jig staging resolve <it>`, and watch it print `D-?<slug> → D-0001`. Then `git commit` the staged change: the hook takes it.

## Left
Nothing: the spec is built whole.
