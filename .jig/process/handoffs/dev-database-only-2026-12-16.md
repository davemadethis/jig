# Handoff: dev-database-only

Commit: 97dc4ac046ace968d064d241f3b9c57a262594de
Date: 2026-12-16
Spec: .jig/project/specs/dev-database-only.md
Id: 01MA26XHYGCS8P8FH55XAZESFR
Scope: 1.0.0/release-0-21-1
Source: the owner, 2026-12-15, in jig's hubnode session: "I want jig to set up the database, and [the deployment tool] to host and deploy it. What achieves that?" Then, told that staging goes with production (the deployment tool hosts it, deploys to it and holds its credentials) while jig sets up and checks only the development side: "This is the way to do it." (staged as dev-database-only.md)
Deferred: .jig/process/deferred/dev-database-only.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
<!-- what this delivers, in a few lines -->
`jig schema setup [--existing]` creates `data.schema` in the development database and marks it with the comment `jig development <mark>`. The mark is random, and setup records it in `.git/jig/dev-database`. On a schema that already carries a mark, setup takes that mark and writes nothing to the database. It refuses an unmarked schema that holds tables unless given `--existing`. It refuses when this clone records another mark. With the private-data hazard listed, `jig schema check` fails D19 on a database without the recorded mark, and on a tracked PostgreSQL URL that holds a password (a `$` variable is no password; a line marked `jig D19:` passes). With no mark recorded it says that check did not run. The commit hook refuses a migration that holds `jig development`. Docs: rules-data D19 and D26, docs/data.md, docs/commands.md, the database skill and CHANGELOG.

## Done-when evidence
<!-- one line per spec item: the command run and what it printed. One more line names the
     test sections run, or says the change's touched set can't be named (a move or rename
     across the tree). -->
- 1 setup marks a new schema, records the mark, prints no URL or host: smoke data `schema setup: a new schema is created and marked …` PASS
- 2 already marked: nothing written, mark recorded; another mark refused, also before marking a new schema: smoke data `schema setup: a schema already marked …`, `… a clone recording another mark is refused …`, `… refused before marking a new schema …` PASS
- 3 unmarked schema with tables refused, `--existing` marks it; no psql or no URL fails, saying what's missing: smoke data `schema setup: an unmarked schema holding tables …`, `… no psql on PATH …`, `… no URL in the variable …` PASS
- 4 check fails on another mark or none, naming the dump or `$DATABASE_URL`; the marked dump passes: smoke data `schema check: with a mark recorded …`, `… a dump carrying the clone's mark passes D19`, `… read from the database, the finding names the variable` PASS
- 5 no record: the did-not-run line, no finding: smoke data `schema check: with no mark recorded …` PASS
- 6 the hook refuses a migration holding the mark: smoke data `D19: the hook refuses a migration holding the development mark …` PASS
- 7 the password URL search, by file and line, with the line marker and `$` variables passing: smoke data `schema check: a tracked file holding a PostgreSQL URL with a password …` PASS
- 8 docs: rules-data D19 and D26, docs/data.md, docs/commands.md, the skill and CHANGELOG are edited (see the diff)
- 9 `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → check-rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh data` → smoke-rc=0, 53 PASS, 0 FAIL, at c1727f9
- Sections run: check and smoke `data`; the full suite is the gate's.

## Review
<!-- findings from the adversarial review, and what you did about each. One line per round:
     `Round N, <review> <range>: B blocking … taken: N should-fix, M optional; deferred: K`.
     Every finding not taken is a row of the Deferred file above, with its round, rank, where
     and reason [seen/assumed]; with none, delete that file and write `Deferred: none`. -->
- Round 1, review-work main...f7c11f1: 0 blocking; taken: 3 should-fix, 3 optional; deferred: 0
- Round 2, review-change f7c11f1..c1727f9: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 2 (the fix round is spent)
- Round 3, review-change c1727f9..97dc4ac: waived, docs-only (the owner's standing ruling); it holds the merge of main (trunk's files and the spec's dates) and the docs/hooks.md:22 clause stating jig.py:1375-1377
- The owner, 2026-12-16, on the D19 clause from round 1 (finding 3): "keep the D19 clause as written". It is in the spec's Decisions beside the Interpreted line it settles.
- Sync onto privacy-tokens (merge 3837de1): six files conflicted, all resolved by hand. This job's D19 mark, setup and check are kept, and privacy-tokens' removals of `production_host`, `hash-host` and the host check are kept. Trunk's notice for a leftover `data.production_host` key stays, beside `jig schema setup`.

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
- [x] docs/commands.md — updated: `jig schema setup [--existing]` beside `jig schema check`   (2 files)
- [x] docs/data.md — updated: The schema check (the mark, the password search, migrations only) and Adopting the standard step 3   (3 files)
- [x] docs/hooks.md — updated: line 22, the pre-commit list, adds ", a migration holding `jig development`, the development database's mark (D19),". This docs-only line came after the review and states jig.py:1375-1377 in cmd_hook's migration loop, `if (at := text.find(DEV_MARK)) >= 0`, which refuses such a migration naming its file and line   (1 file)
- [x] docs/jobs.md — no change because its jig.py code is untouched; the only change is in `cmd_schema`, the data rules and the hook's migration loop   (1 file)
- [x] docs/metarepos.md — no change because no metarepo or pararepo behaviour changed   (1 file)
- [x] docs/records.md — no change because `.git/jig/dev-database` is a clone-local file the data page describes, like the other untracked `.git/jig/` state; no tracked record changed   (1 file)
- [x] docs/workflows.md — no change because no workflow step changed   (1 file)

## Shared files changed
<!-- each shared/common file, and why this job had to touch it -->
- plugin/templates/jig/jig.py: `jig schema setup`, the D19 check in `schema_findings`, `parse_dump` reading `COMMENT ON SCHEMA`, and the hook's migration loop
- plugin/templates/jig/process/rules/rules-data.md: D19 and D26 as they now hold
- plugin/templates/skills/database/SKILL.md: Set up once runs `jig schema setup`; `production_host` dropped from the config line
- docs/data.md, docs/commands.md: the pages for the data and commands systems
- CHANGELOG.md: the Unreleased line
- docs/hooks.md: the pre-commit list names the hook's new D19 refusal
- tests/smoke.sh: the `data` section's cases, with stand-in psql and pg_dump

## Test by hand
<!-- what a person should click or watch -->
In a repo with `data` set and a development PostgreSQL database at `$DATABASE_URL`: run `python3 .jig/jig.py schema setup` and confirm the schema's comment reads `jig development <16 hex digits>` and `.git/jig/dev-database` holds the same digits. List `private data` in `hazards`, then point `$DATABASE_URL` at another database and run `jig schema check`: it should fail D19. Real psql is untested: the smoke uses stand-ins.

## Left
<!-- what remains on this job -->
- Nothing: the sync onto privacy-tokens is done.
