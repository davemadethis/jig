# Handoff: systems-map

Commit: f60560ed1255a7631fe710b6601f856496d468e3
Date: 2026-12-01
Spec: .jig/specs/systems-map.md
Source: jig hubnode session / 2026-11-30 / the owner (owner) (staged as systems-map.md)
Source: jig hubnode session / 2026-11-28 / the owner (owner) (staged as feedback-jig-2026-11-28-touched-sections-miss-path-wide-change.md): "You've offered to handoff and be done 2 or 3 times now and then somehow come back with failing sections and fixes, whats going on?"
Source: another repo hubnode session / 2026-11-26 / the owner (owner) (staged as feedback-another repo-2026-11-26-proportional-checks.md), issue 3: builders don't run the tests that guard a whole schema or table.
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 3
Review-change ran: no review: docs-only change, waived by the owner 2026-12-01

## Built
`.jig/process/systems.json` replaces `docmap.json`: the repo as a tree of systems and subsystems, each with its page, code globs, tests and `depends` (`rules-systems.md`, new). Every reader goes through the board, which derives the page map from the systems, so the page rules are unchanged. `jig systems` replaces `jig docmap` (kept as an alias). `reading-list` names a change's systems with their pages and tests. `jig next` names a job's tests: the changed systems' (a subsystem's change counts for its system too), then their dependents', with the complete suite left to the gate. The hook checks the map's shape and refuses a commit that adds a code file in no system, or a new system with no tests. `survey` also lists a system whose page covers no code. Root `scripts/`, `tools/` and `ci/`, and tests, vendored and built files at any depth, are not product code. `jig update --apply` converts a docmap, or map keys still in config.json, into systems with empty tests, and removes the docmap. jig's own `.jig/systems.json` names its six systems with their smoke sections.

## Done-when evidence
- rules-systems.md says a repo is a tree of systems, each owning its code, tests and page, and a change follows its systems: `plugin/templates/jig/process/rules/rules-systems.md`, listed in RULE_FILES; `rules-docs.md` points to it. smoke `rules` (init's file list holds it): PASS.
- systems.json replaces docmap.json, with each system's code, page and tests; boards and deep_subsystems keep their meaning; `jig systems` with `jig docmap` as alias; update converts with empty tests: smoke `systems` (init writes it; shape refusals; `jig systems` and the alias; deep subsystem; update converts docmap.json and config.json keys; a second update is up to date): all PASS.
- survey reports, and the hook refuses where a commit adds one, a code file in no system and a system with no tests; survey alone lists a page covering no code (the owner's B1 ruling): smoke `systems` ("the hook refuses a commit adding a code file in no system", "a new system with no tests is refused", "survey lists ...", "trunk names a new system before its code exists: the hook takes it", "tools/ deeper than the root is product code", "a rename that moves a code file out of every system is refused"): PASS.
- reading-list prints the systems, pages and tests; next names the changed systems' tests, then their dependents'; the complete suite stays the gate's: smoke `systems` ("reading-list names the files' systems ...", "next names a job's tests ...", "a change inside a subsystem runs its system's tests too ..."): PASS; `next` section: PASS.
- A whole-system test sits under that system's tests, and a change touching every system names every system's tests: smoke `systems` ("a change touching every system names every system's tests"): PASS.
- init, adopt and update lay out or propose the system tree on the owner's word; the AGENTS template has one pointer line: the init (step 4), adopt (§ Systems, 6.1) and update (after `--apply`) SKILL.md files; `plugin/templates/AGENTS.md` (the rules-systems.md line). Text only, reviewed in r1–r3.
- jig's own systems.json names jig's systems: `.jig/systems.json` (six systems with smoke sections). Trunk's `.jig/docmap.json` was rewritten to match (0ecfa4e), and `jig survey` reports no disagreement after the sync.
- Every command reading or writing the docmap is listed with a done-when in the first commit: 32cdee7, the spec's `## Inventory`.
- FEATURES row before the code; nothing describes the docmap except update's conversion: the row is in the trunk checkout (the hubnode, r1 B2); `grep -rni docmap plugin/skills plugin/templates docs README.md` finds only the `jig docmap` alias and update's conversion.
- check.sh and the touched sections while building: at fc28cc1, `python3 .jig/jig.py queue -- .jig/scripts/check.sh` exit 0; `python3 .jig/jig.py queue -- bash tests/smoke.sh systems next queue log_cites holders movein versioning page_contract decisions touches findings structure report_fixes cheaper_rounds boundary glossary release board_split rules metarepo merge_log homes supersede family update sync_buffer folders update_roles phase_types meta_docs check_levels ideas headings hardware removals sweep` gave 1393 PASS, 6 FAIL. The six are main's, inherited from records-and-ledgers: `init` (expects config version 16; STAMP is 17), `touches` ×3 (fold-in pair line, gate conflicts, gate narrows), `release` ×2 (pass alone, fail in the big parallel set). The same section set on a detached checkout of main (0ecfa4e) fails the same six. The fix-trunk-smoke job handles them.

## Review
- review-work r1 at a85fbe4: 3 blocking, 2 should-fix, 2 optional (review-systems-map-r1.md).
  - B1, no order could make a new system: the owner ruled "drop the refusal for a new system, survey reports it", built at a0d2cd7 with a smoke case for the order and a line in the spec's Decisions.
  - B2, the FEATURES row: the hubnode, in the trunk checkout.
  - B3, leftover docmap text: adopt's plan section and survey's deep heading.
  - S1, a subsystem's change: now counts for its system and dependents.
  - S2, tooling: is_code exempts tooling folders.
  - O1: init's step numbers.
  - O2: the hook checks renames.
- review-change r2 at a0d2cd7: 0 blocking, 2 should-fix, 1 optional (review-systems-map-r2.md).
  - S1: tooling counts only at the root.
  - S2: records.md's hook sentence.
  - O1: fold-in's UNOWNED uses is_code.
- review-change r3 at fc28cc1 (the r2 fixes and the hand-resolved records-and-ledgers sync): 0 blocking, 0 should-fix, 1 optional, deferred (`decision_citers`' docstring wording) in `.jig/ledgers/deferred.md`.
- After fc28cc1, the fold-in's two doc sentences had no review: a docs-only change, waived by the owner 2026-12-01 ("Skip the review for a docs change. Just make the change."), recorded at f60560e. Each states this code:
  - docs/workflows.md § Next step: `jig next` also names, for a job with changes, the changed systems' tests, then those of the systems that depend on them. The code: `cmd_next` (plugin/templates/jig/jig.py:3439) prints `test_lines` (jig.py:3444).
  - docs/hooks.md, the pre-commit bullet: a code file no system claims is refused. The code: `coverage_rules` (jig.py:616), its refusal at jig.py:634.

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
- [x] docs/commands.md — updated: `jig systems` (with `docmap` as its older name), reading-list and next lines   (10 files)
- [x] docs/hooks.md — updated: the pre-commit bullet names the refusal of a code file no system claims   (1 file)
- [x] docs/jobs.md — updated: the board paragraph names .jig/process/systems.json, the map of the repo's systems   (4 files)
- [x] docs/metarepos.md — no change because it names no docmap and nothing this job changed for a family: the systems map reads the same in a metarepo or pararepo   (1 file)
- [x] docs/records.md — updated: § Docs move with code describes the systems, reading-list, next, survey and the hook   (8 files)
- [x] docs/workflows.md — updated: § Next step says next names a change's tests   (3 files)

## Shared files changed
- plugin/templates/jig/jig.py: every docmap reader and writer, `jig systems`, survey, hook, reading-list, next, update's step (the spec's Touches).
- plugin/templates/jig/process/rules/: rules-systems.md (new); rules-docs, rules-jobs, rules-handoff and rules-decisions, whose docmap text now describes systems.
- plugin/skills/: init, adopt, update, drafter, worker, plus hardware, retro, redocument and survey, whose docmap text now describes systems.
- plugin/templates/AGENTS.md: the pointer line, and the board line's path.
- tests/smoke.sh: sec_systems replaces sec_docmap; the board helper writes systems.json; fixtures that model an existing map are planted or given their files.
- docs/ (commands, glossary, jobs, records, workflows, hooks) and README.md: what the systems map is and does.
- .jig/specs/systems-map.md: the Inventory, the Interpreted lines and the owner's B1 ruling.
- .jig/systems.json: jig's own map, new.
- .jig/ledgers/deferred.md: r3's deferred row.

## Test by hand
In a fresh repo after `/jig:init`, write two systems into `.jig/process/systems.json` with page, code and tests (one `depends` on the other), commit them, and check:
- `jig systems <name>` and `jig systems <path>`;
- in a job, change a file of the depended-on system: `jig next` names its tests, then the other's;
- add `lib/x.py` that no system claims: the commit is refused;
- add `tools/gen.py`: it commits.

## Left
- The six smoke failures above are main's, for fix-trunk-smoke.
- jig's own `.jig/docmap.json` goes when this repo runs `/jig:update` after the release, and update keeps the existing `.jig/systems.json`.
- `jig next` names every smoke section for any jig.py change until jig-modules splits jig.py by system.
- The hook now refuses a job commit that adds a code file no system claims, so a job starting a new code folder needs trunk's systems.json to claim it first (R5). The owner's B1 ruling makes that order work.
