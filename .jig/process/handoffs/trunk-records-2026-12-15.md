# Handoff: trunk-records

Commit: 4425a5ce4e023fd13e988148e53556a9f3bc6b31
Date: 2026-12-15
Spec: .jig/project/specs/bug-trunk-records.md
Id: 01MA26XHYF0CTQVSMPKRF7DANH
Scope: 1.0.0/release-0-21-1
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-trunk-records-gated-board-wrapped-invariants.md)
Replaces: .jig/process/handoffs/trunk-records-2026-12-14.md
Deferred: .jig/process/deferred/trunk-records.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
`jig staging resolve` of a decisions file on trunk numbers its records and ideas as `jig merge` would (give_numbers/cite_numbers, now shared with number_placeholders), in the file's order. It rewrites the placeholder citations among them, prints each number given, and stages them with the decisions README; a held file's resolve commit takes them. In a job's worktree it writes `new-<slug>.md` as before. On a metarepo's trunk it refuses, naming a job. M2's refusal of an unnumbered record on trunk names `jig staging resolve` (only a job, on a metarepo's trunk), and `jig merge --number` only mid-merge. rules-staging.md, rules-decisions.md and a CHANGELOG Fixed line say so.

Since the 12-14 note: `jig sync` of main (pairs, reported-fixes, production-host-hash, staged-attachments) resolved by hand in 2332585, keeping both sides' behavior. number_placeholders keeps main's `decided_new_ideas` (an idea a job opens and decides), and cite_numbers takes its `decided` rewrites. done() and finish_held() take both main's `beside` (attachments) and this job's `extra`. smoke.sh keeps both blocks appended to sec_decisions, main's first. Then 207c196 makes the six git calls the `folders` guard flagged on main read through exists_at and flat_paths (new_idea_held, decided_new_ideas, in_head), or carry a `# jig-path:` reason (highest_in_history's git grep).

## Done-when evidence
- Resolved on trunk, prints the number and the hook takes the commit: smoke `decisions`, "trunk records: resolved on trunk … numbered, the number printed" and "… a commit trunk's hook takes" PASS.
- Two records, the second's Replaces naming the first by placeholder: "trunk records: two records … numbered in order and the citations read the numbers" PASS (0002 superseded by 0003, 0003 "Replaces 0002").
- In a job's worktree, new-<slug>.md, numbered by `jig merge`: "trunk records: in a job's worktree the same resolve writes new-<slug>.md, and its merge numbers it" PASS; "… a second record of that title is refused" PASS.
- M2's refusal names `jig staging resolve`, never `jig merge --number` outside a merge: "trunk records: a record written by hand on trunk as new- is refused …" PASS; the existing conflicted-merge test still names `jig merge --number` PASS.
- rules-staging.md (lines 17–20 and the resolve paragraph) and rules-decisions.md (Numbers) say a resolve on trunk numbers its records: done.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh staging decisions report_fixes r6_ints close` at 95bebfa → 266 PASS, 0 FAIL. Earlier, at 068144d: `decisions` 49 PASS; staging r6_ints report_fixes close consolidate family_items feedback folders holds inbox move moves pararepo pin_bump repos rig rig_batch roadmap staging_batches → 938 PASS, 0 FAIL; after the sync (88278fc), decisions staging → 147 PASS, 0 FAIL.
- Sections run: staging, decisions, report_fixes, r6_ints, close, consolidate, family_items, feedback, folders, holds, inbox, move, moves, pararepo, pin_bump, repos, rig, rig_batch, roadmap, staging_batches (every section that resolves a decisions file). The rest of `jig next`'s list is the gate's complete suite.
- After the sync and the guard fix (207c196): `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc 0; `python3 .jig/jig.py queue -- bash tests/smoke.sh staging decisions report_fixes r6_ints close holds ideas ideas_meta log_cites folders staging_batches` → 446 PASS, 0 FAIL (at 2332585, before the guard fix: 445 PASS, 1 FAIL, the folders guard, which failed on main the same way); smoke's `lguard` on plugin/templates/jig/jig.py → no output.

## Review
Round 1, review-work 5512aa2..88278fc: 0 blocking; taken: 2 should-fix (M2's message on a metarepo's trunk names only a job; a metarepo trunk's decisions resolve refuses, naming a job, smoke case), 3 optional (a job-worktree "exists" test, ideas named in the rules, the spec's (c) reason retagged [seen]); deferred: 0. Fixed in 95bebfa.
Round 2, review-change 88278fc..95bebfa: 0 blocking; taken: 1 should-fix (rules-staging.md's decisions-file line still said every record lands as `new-<slug>.md`), 0 optional; deferred: 1 (the Deferred file). Fixed in df28851.
Round 3, 95bebfa..df28851: no review: docs-only change, waived by the owner. The changed sentence (rules-staging.md lines 17–20): "A decisions file holds records, … and its destination is `.jig/product/decisions/`: each lands there, an open or proposed one as an idea in `.jig/product/ideas/`, numbered on trunk and as `new-<slug>.md` in a job (below, at `resolve` of a decisions file)." The code it states: cmd_staging's decisions branch in plugin/templates/jig/jig.py. It picks IDEAS or DECISIONS by IDEA_STATUS and writes `new-<slug>.md`. When `on_trunk(...)` and `load_meta(trunk) is None`, it renames to the numbers give_numbers gives and rewrites with cite_numbers. On a metarepo's trunk it dies, naming a job.
Round 4, review-change df28851..207c196 (the sync resolution 2332585 and the guard fix 207c196), recorded at 4425a5c: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 (in_head's 0.17 fallback via exists_at, the Deferred file's round-4 row, committed alone in 4425a5c, docs only).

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
- [x] docs/commands.md — no change because its staging line says resolve lands a file and how a held one commits, nothing about where a record is numbered; the sync and the guard fix change no command   (1 file)
- [x] docs/data.md — no change because it covers the data standard, which this doesn't touch   (1 file)
- [x] docs/hooks.md — no change because it names M2 only as refusing an unnumbered or reshaped record, still true; the refusal's wording is not quoted   (1 file)
- [x] docs/jobs.md — no change because job numbering by `jig merge` is unchanged, decided ideas included   (1 file)
- [x] docs/metarepos.md — no change because it says records reach a metarepo by a merge, which the new refusal keeps   (1 file)
- [x] docs/records.md — no change because its Decisions section describes a job writing `new-` and the merge numbering it, still true; it says nothing of staging resolve   (3 files)
- [x] docs/workflows.md — no change because no workflow step changed: resolve stays the hubnode's step on trunk   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: cmd_staging's decisions resolve, give_numbers/cite_numbers split out of number_placeholders, finish_held's `extra`, M2's refusal text.
- plugin/templates/jig/process/rules/rules-staging.md, rules-decisions.md: say where a resolve's records are numbered.
- tests/smoke.sh: the new "trunk records" block in `decisions`; tests in staging, r6_ints, report_fixes and close that expected `new-` on trunk, or a metarepo's trunk resolve, updated.
- CHANGELOG.md: one Fixed line under Unreleased.
- plugin/templates/jig/jig.py (sync and guard fix): number_placeholders, cite_numbers, done(), finish_held() merged with main's; new_idea_held, decided_new_ideas, in_head and highest_in_history's grep put through the folders guard's readers.
- tests/smoke.sh (sync): both blocks at the end of sec_decisions kept.

## Test by hand
In a throwaway repo on main: stage a `kind: decisions` file holding one record, run `jig staging resolve <it>`, and watch it print `D-?<slug> → D-0001`. Then `git commit` the staged change: the hook takes it.

## Left
Nothing: the spec is built whole.
