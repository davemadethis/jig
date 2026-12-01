# systems-map: a repo is a tree of systems, each with its code, tests and page

Source: jig hubnode session / 2026-11-30 / the owner (owner) (staged as systems-map.md)

Source: The owner (owner), 2026-11-30, in jig's hubnode session: "our design system is supposed to match doc parts to product parts so they remain related", and "this should be how all jig-managed repos build their repos, too. Code ships in systems and subsystems and tests and docs follow suit." Then: "agreed, rules-systems.md. Since docs has it's own page, code and tests should too", and "is it fair to say docmap is really a systems map then, mapping docs, code, and tests to systems and subsystems?", answered yes and agreed. And: "Keep systems.json." Split from the staged `systems-and-modules` spec: job 2 of 5.
Source: jig hubnode session / 2026-11-28 / the owner (owner) (staged as feedback-jig-2026-11-28-touched-sections-miss-path-wide-change.md): "You've offered to handoff and be done 2 or 3 times now and then somehow come back with failing sections and fixes, whats going on?"
Source: another repo hubnode session / 2026-11-26 / the owner (owner) (staged as feedback-another repo-2026-11-26-proportional-checks.md), issue 3: builders don't run the tests that guard a whole schema or table.

## Intent
Every jig repo is a tree of systems and subsystems, each owning its code, its tests and its page. `systems.json` maps them, and a change's touched pages and tests follow from the systems it touches.

## Done when
- [ ] `plugin/templates/jig/process/rules/rules-systems.md` says:
  - a repo is a tree of systems and subsystems;
  - each system owns its code (globs), its tests and its page;
  - a change is described, tested and documented by the systems it touches.

  `rules-docs.md` keeps how a page is written, and points to it for structure. The code and test standards belong to `rules-code.md` and `rules-tests.md`, staged as `rules-code-and-tests.md`; this spec doesn't write them.
- [ ] `.jig/process/systems.json` replaces `docmap.json`. Each system and subsystem lists:
  - its code globs;
  - its page;
  - its tests: test files, or smoke sections until a repo splits them.

  `boards` and `deep_subsystems` keep their meaning inside it. `jig systems` replaces `jig docmap`, and `jig docmap` still answers as an alias. `jig update --apply` converts `docmap.json`, giving each system its tests as an empty list for the owner to fill (smoke).
- [ ] `jig survey` reports, and the hook refuses where a commit adds one:
  - a code file in no system;
  - a system with no tests;
  - a page covering no code.

  (smoke)
- [ ] `jig reading-list <files>` prints the systems those files belong to, with their pages and tests. `jig next` names the tests to run for a job's diff: the changed systems' tests first, then those of systems that depend on them. The complete suite stays the gate's (smoke).
- [ ] A test asserting a whole system's facts (a schema, a table's columns, a route table) is listed under that system's tests, so a change to the system runs it. A change that touches every system, like a move or rename across the tree, has every system's tests as its touched set (smoke).
- [ ] `/jig:init`, `/jig:adopt` and `/jig:update` lay out a new repo's system tree, or propose one for an existing repo, on the owner's word. The AGENTS template gets one pointer line to `rules-systems.md`.
- [ ] jig's own `systems.json` names jig's systems, which the next job, `jig-modules`, follows.
- [ ] Every command that reads or writes the docmap is listed with a done-when line in the job's first commit (the drafter's rule).
- [ ] `marketing/FEATURES.md` has a row for the systems map, before the code. The rules, skills, `docs/` and the README describe it, and nothing describes the docmap except update's conversion.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs at this job's own gate.

## Out of scope
- The content of `rules-code.md` and `rules-tests.md`, which is the owner's.
- Splitting another repo's code into systems: its own update proposes it, on its owner's word.
- jig's source as modules: job 3, `jig-modules`.

## Touches
- `plugin/templates/jig/jig.py` (every docmap reader and writer, `jig systems`, survey, hook, `reading-list`, `next`, update's step)
- `plugin/templates/jig/process/rules/rules-systems.md` (new), `rules-docs.md`
- `plugin/templates/jig/process/systems.json` (replacing `docmap.json`), and jig's own `.jig/docmap.json`
- `plugin/skills/init`, `adopt`, `update`, `drafter`, `worker` (their `SKILL.md`)
- `plugin/templates/AGENTS.md`
- `tests/smoke.sh`
- `docs/**`, `README.md`, `marketing/FEATURES.md`

## Alternatives considered
- Keep `docmap.json` and add tests to it: rejected, since the map now covers code, tests and pages per system. The owner: "Keep systems.json." [seen]
- Write empty `rules-code.md` and `rules-tests.md` now: rejected, because every role would read an empty ruleset for nothing; the request is staged instead. [assumed]

## Decisions
- The owner, 2026-11-30: "Keep systems.json."
- The owner, 2026-11-30, moved this job ahead of `worker-chain` ("Could systems-map go before worker-chain?", then "Let's start systems-map on my PC"). It builds under today's worker process; the hubnode follows worker-chain's design by hand: at a third strike, the investigator takes one fix round, then briefs a fresh worker.
- The owner, 2026-11-30: the release may wait for this job and `queue-machine-wide` ("I might wait for queue-machine-wide and systems-map, then release"), replacing "no release when records-and-ledgers merges" as the last word on timing.
- The owner, 2026-12-01, on review r1's B1 (a new system couldn't be made: the hook refused its code before trunk named it, and refused the system before its code existed): "drop the refusal for a new system, survey reports it". The hook no longer refuses a new system whose code globs match no file; survey lists it. This narrows the third Done-when's hook refusal to the first two cases.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4

## Inventory: every command that reads or writes the docmap
The work role's first commit (the drafter's rule: a spec that changes what a record is lists
each command that reads or writes it). `DOCMAP` is `.jig/process/docmap.json` in `jig.py`;
`SYSTEMS` replaces it. Each line is done when its reader or writer uses `SYSTEMS` and the smoke
that covers it passes.

- [ ] **Every command (`Board.load`, `with_docmap`).** Reads the map from trunk, or the working tree for the hubnode. Done when it reads `systems.json` and lays each system's and subsystem's page and code globs over the board as the page map every page rule reads; a repo `jig update --apply` hasn't converted keeps working from `docmap.json`, as today's config fallback does.
- [ ] **Commit hook and `jig rules` (`check_rules`, `docmap_problems`, `touches_problems`, `doc_homes`, `page_levels`, `misfiled_seams`, `structure_maps`).** R5 lists the board's files; `docmap_problems` refuses an unknown key or a bad shape. Done when R5 names `systems.json`, its shape check refuses a system without `code`, `page` and `tests` of the right shape, an unknown key, and a page two systems claim, and the hook refuses, where a commit adds one: a code file in no system, a system with no tests, a page covering no code.
- [ ] **`jig init` (`cmd_init`).** Writes an empty `docmap.json`. Done when it writes an empty `systems.json`, and never a `docmap.json`.
- [ ] **`jig docmap` (`cmd_docmap`).** Prints a page's globs, or the pages covering a path. Done when `jig systems <system, page or path>…` prints the system, its page, its code globs, its tests, its subsystems and what depends on it, or the systems covering a path; `jig docmap` answers as the alias.
- [ ] **`jig reading-list` (`cmd_reading_list`, `doc_owners`, `named_pages`).** Prints the pages covering the files. Done when it prints the systems those files belong to, each with its page and its tests, then the pages it reads today.
- [ ] **`jig next` (`cmd_next`).** Names the next step; its fold-in text says "add it to docmap". Done when, for a job with a diff, it names the tests to run: the changed systems' tests first, then those of the systems that depend on them; a change touching every system names every system's tests; the complete suite stays the gate's.
- [ ] **`jig handoff` (`foldin_lines`, `doc_owners`, `decision_citers`).** Asks each page covering a changed file; UNOWNED lines say "add to docmap". Done when it reads pages through the systems and an unowned file's line says to add it to a system in `systems.json`.
- [ ] **`jig gate` (`cmd_gate`, `page_globs`, `unpaged_build`, `board_refusals`, `closes_with`).** Matches UNOWNED lines against a page's globs; refuses board build files no board page covers. Done when both read the systems' code globs and the messages name `systems.json`.
- [ ] **`jig survey` (`cmd_survey`, `page_levels`, `unpaged_build`, `datasheet_links`, `meta_hidden`, `product_pages`).** Reports unmapped pages, board pages no entry names, no map at all. Done when it also reports a code file in no system, a system with no tests, a page covering no code, and names `systems.json` in every line that named the docmap.
- [ ] **`jig update --apply` (`cmd_update`, `rewrite_board`, `save_board`, `save_docmap`, `config_docmap_keys`, `docmap_conflicts`, `board_moves_docmap`, `carry_out`, `move_lines`, `home_findings`, `stale_references`, `files_to_review`, `plan_files`, `glossary_plan`).** Moves the map's keys out of `config.json`, renames pages in it, carries page moves into it. Done when one step converts `docmap.json` (or the keys config.json still holds) to `systems.json`: each page a system named for it, its globs as `code`, `tests` an empty list for the owner to fill, `boards`, `deep_subsystems` and `not_docs` carried as they are; `docmap.json` removed; and every later step that renamed or moved a page in the docmap does it in `systems.json`.
- [ ] **`jig move`, `jig merge`, `jig roadmap` (`page_forms`, `depth_ok`, `unapproved`).** Read `deep_subsystems` and the page names. Done when they read them from `systems.json` through the board, with no other change.
- [ ] **`jig glossary`, `jig sweep` (`product_pages`, `named_pages`, `glossary_plan`).** Skip or read the pages the map names. Done when they read the systems' pages.
- [ ] **Text: the rules (`rules-jobs.md`, `rules-docs.md`, `rules-handoff.md`, `rules-decisions.md`), the skills (`adopt`, `update`, `hardware`, `retro`, `redocument`, `worker`, `survey`, `init`, `drafter`), `plugin/templates/AGENTS.md`, `docs/` (`jobs.md`, `glossary.md`, `records.md`, `commands.md`) and the README.** Done when none describes the docmap except update's conversion, and each that described it describes `systems.json` or points to `rules-systems.md`.
- [ ] **Smoke (`tests/smoke.sh`, `sec_docmap` and the 177 lines naming the docmap; fixtures under `tests/fixtures/` stay old repos for update to convert).** Done when the sections that wrote `docmap.json` write `systems.json`, and new cases cover each done-when above marked (smoke).

Interpreted: `systems.json`'s shape, for the hubnode to accept or correct:
`{"systems": {"<name>": {"page": "docs/<name>.md", "code": [globs], "tests": [paths or smoke sections], "depends": [system names], "subsystems": {"<name>": {same keys}}}}, "boards": [...], "deep_subsystems": {...}, "not_docs": [...]}`.
`depends` is what `jig next` reads for "then those of systems that depend on them".
Interpreted: jig's own map is a new `.jig/systems.json` on this branch (R5 keeps `.jig/docmap.json` trunk's, and a new file is the job's). The installed jig keeps reading `.jig/docmap.json` until `/jig:update` converts it; update keeps a `systems.json` that already exists and removes `docmap.json`.
