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

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
