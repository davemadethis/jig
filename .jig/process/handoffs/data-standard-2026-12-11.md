# Handoff: data-standard

Commit: fe435175d751c20b91d5268726d3cf2ab0fe2dac
Date: 2026-12-11
Spec: .jig/project/specs/data-standard.md
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as data-standard.md)
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as rules-data.md)
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as database-skill.md)
Source: jig's sketcher, on the owner's word, 2026-12-10 (staged as data-decisions.md)
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as data-standard-scope.md)
Deferred: .jig/process/deferred/data-standard.md
Review: tier 2, effort 2
Ran: claude-opus-5-5, effort unconfirmed: high was set after its first turn began
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5, effort unconfirmed: high was set after its first turn began

## Built
A repo whose config sets `data` gets `rules-data.md` (D1–D26: names, shapes, privacy and security of a PostgreSQL database) and the `database` skill; one without gets neither (rules_sources, stashed like the family rulesets). The config takes `data` (DATA_FIELDS), `hazards` and `exposure`, and a system takes `tables` ({shape, spec}); the hook refuses each of the wrong shape, and in a pararepo a schema other than its metarepo's at the pin. `jig schema check [--dump]` parses a `pg_dump --schema-only` and names each broken rule and object (D1–D8, D10, D13–D15, D18, D19, the D15 code search), silenced per object by `COMMENT ON … 'jig D<n>: <reason>'` (never D14) or, for D15's search, by `jig D15: <reason>` on the line. The hook refuses a destructive migration statement with no `-- jig D23:` line before it (per statement, named by its first line). `jig release` refuses raising `exposure` until `data.restored` is after the last tag (D24). `jig survey` lists a `data` repo whose check.sh doesn't run the check; the check.sh template carries the step commented. The drafter asks every new table's shape at once; the hubnode writes the `tables` lines; init and update install the skill. Five decision records, docs/data.md.

## Done-when evidence
- rules-data.md in RULE_FILES, only where `data` is set: smoke `data` ("a repo whose config sets no data gets no rules-data.md, and update writes none"; "once the config sets data, update --apply writes rules-data.md"). The ruleset and the skill are the spec's text byte for byte (review 1 diffed them; the spec's copy carries round 1's D15 marker sentence too).
- Skill installed by /jig:update and /jig:init into `.claude/skills/database/`, never over one: plugin/skills/update/SKILL.md (After `--apply`, step 2) and plugin/skills/init/SKILL.md (step 5); `claude plugin validate` via check.sh.
- Config `data`, `hazards`, `exposure` in BOARD_OPTIONAL, STAMP unchanged; hook refuses unknown key, wrong type, hazard and exposure off list, pararepo schema naming both: smoke `data`, one case each.
- `tables` in SYSTEM_FIELDS, rules-systems.md (The map), hook refuses another shape: smoke `data` ("the hook refuses a system's table of another shape").
- Drafter step 8 and hubnode Rulings: plugin/skills/drafter/SKILL.md, plugin/skills/hubnode/SKILL.md.
- `jig schema check --dump`: clean fixture passes; faults fixture names D1, D2, D3, D4, D5, D6, D7, D8, D10, D13, D14, D15, D18, D19 with their objects; a `jig D2:` comment silences D2, `jig D14:` never silences D14: smoke `data`.
- No pg_dump on PATH, the URL's variable unset, the database unreachable: each fails, "nothing passes": smoke `data`, three cases.
- D15 code search names `src/app.py:1`, skips migrations, passes a `jig D15:` line: smoke `data`.
- check.sh template's commented step; `jig survey` lists a `data` repo without it, and not once uncommented: smoke `data`, two cases.
- D23 refused with no marker (drop, delete, truncate, alter … drop column, a DROP COLUMN on the next line, DROP SCHEMA … CASCADE), named by the statement's first line after comments and blank lines; dropping NOT NULL, a default or a constraint commits; with the marker it commits: smoke `data`, seven cases.
- D24: refused with `restored` unset and with a date before the tag, naming D24; releases once it is after: smoke `data`, three cases.
- Five decision records as `new-<slug>.md` in .jig/product/decisions/: in the diff; `jig merge` numbers them.
- docs/data.md, docs/commands.md (`jig schema check`), docs/hooks.md (D23), CHANGELOG.md (Unreleased, with the hand steps), marketing/FEATURES.md row (trunk checkout, untracked): in the diff, and the FEATURES row under Shared files changed.
- check and sections: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0 at each round; after the sync, `jig queue -- bash tests/smoke.sh data items family_items rules systems update update_per_file kinds release homes structure` rc=0, 462 PASS, 0 FAIL; at the build, rules systems update update_per_file kinds ledger_rows metarepo pararepo release versioning homes structure folders data, 668 PASS, 0 FAIL; `data` alone at fix rounds 1 and 2, 30 and 32 PASS.
- By hand, the owner's: one app's repo on a Neon development branch, set `data`, run `jig schema check`. Not run here.
Sections run: data, items, family_items, rules, systems, update, update_per_file, kinds, ledger_rows, metarepo, pararepo, release, versioning, homes, structure, folders. Full suite: the gate's.

## Review
- Round 1, review-work 082b6f4..67a29c2: 0 blocking; taken: 2 should-fix (S1 D23 per statement; S2 (a) D8 reported for a stale library entry), 2 optional (O4 D23 names only what drops tables, columns or rows, plus DROP SCHEMA … CASCADE; O8 the line-level `jig D15:` marker documented) in 1594593; deferred: 4 (O3, O5, O6, O7, by the hubnode).
- Round 2, review-change 67a29c2..1594593: 1 blocking (D23 named the wrong line, or 0, after a blank or comment line) fixed in 65c0aee by the statement's first-character offset; taken: 0 should-fix, 3 optional (a statement starting on another's line; one message writer; the spec's copy of the ruleset); deferred: 0.
- Round 3, review-change 1594593..94b8316 (fix round 2 and the sync with main, `git show --remerge-diff 94b8316`): 0 blocking; taken: 0; deferred: 2 (two `### Added` headings in Unreleased after the sync; `--` inside a string literal), by the hubnode.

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
- [x] docs/commands.md — updated: the `jig schema check` line   (6 files)
- [x] docs/data.md — updated: the page is new, and describes the config, `tables`, the schema check and its markers, D23 as built (statements, CASCADE, what passes), D24 and the hand steps   (3 files)
- [x] docs/hooks.md — updated: the D23 and config-shape refusals under pre-commit   (2 files)
- [x] docs/jobs.md — no change because its code here is jig.py, whose job, board and handoff rules this change leaves as they were   (1 file)
- [x] docs/metarepos.md — no change because the only family change is the shared schema name, which docs/data.md states; the metarepo page's claims are untouched   (1 file)
- [x] docs/records.md — no change because its systems.json line names the map's core keys and its Releases section the release itself; `tables` and the D24 wait are a data repo's alone, stated on docs/data.md, and none of its sentences went stale   (2 files)
- [x] docs/workflows.md — no change because the drafter's ask and the hubnode's `tables` lines are steps within the existing spec and Rulings, not a new workflow or role   (3 files)
- [x] D-0001 vs .jig/product/decisions § D-0002, D-0003, D-0004, D-0005 (docs/data.md): agrees
- [x] D-0002 vs .jig/product/decisions § D-0003, D-0004, D-0005 (docs/data.md): agrees
- [x] D-0003 vs .jig/product/decisions § D-0004, D-0005 (docs/data.md): agrees
- [x] D-0004 vs .jig/product/decisions § D-0005 (docs/data.md): agrees

## Shared files changed
- plugin/templates/jig/jig.py: BOARD_OPTIONAL, DATA_FIELDS, HAZARDS, EXPOSURES, RULE_FILES and the data ruleset's install, SYSTEM_FIELDS `tables`, `jig schema check`, the hook (config `data`, `tables`, D23), survey's check-step finding, release's D24.
- tests/smoke.sh: the new `data` section and its UNITS entry; at the sync it sits before main's `items` and `family_items`, and UNITS is main's line plus ` data`.
- docs/commands.md: the `jig schema check` line. docs/hooks.md: the D23 and config-shape refusals, beside main's commit-msg item. CHANGELOG.md: three Unreleased Added lines with the hand steps.
- plugin/skills/drafter/SKILL.md: step 8, the ask before a table (the last step renumbered 9). plugin/skills/hubnode/SKILL.md: Rulings, writing the `tables` lines.
- marketing/FEATURES.md (untracked, the trunk checkout's copy, written before the feature), its row:
  `| The data standard (spec data-standard) | A repo whose config sets data gets rules-data.md (names, shapes, privacy and security of a PostgreSQL database, D1–D26) and the database skill; every new table's shape is put to the owner before its migration and listed under its system's tables; jig schema check reads a schema-only dump and fails naming each rule and object; the hook refuses a destructive migration without the owner's quoted word and a restore point (D23); jig release refuses raising exposure before a restore from backup is recorded (D24). | The owner, 2026-12-08 to 2026-12-10: a database administrator's modeling rules, "a standard schema for databases and a database skill", the ask before every table, "start the database job ... now" | Tables were named and shaped differently in every app, and multiplied without anyone deciding; one standard and one question per table keep the count down and the names readable across a family. | Not an ORM or migration runner; PostgreSQL only; no row-level security; no tests of D20, D21, D26 (each repo writes its own). |`

## Test by hand
In one app's repo on a Neon development branch: set `data` in `.jig/process/config.json` (`schema`, `app_role`, `migrations`), run `/jig:update`, export the branch's URL as `DATABASE_URL`, run `python3 .jig/jig.py schema check`, and see it name each rule the schema breaks. Then commit a migration with `drop table` and watch the hook refuse it until the `-- jig D23:` line is there.

## Left
The owner's by-hand run above. Nothing else: every Done-when item is built; the deferred findings are in the deferred file for the retro.
