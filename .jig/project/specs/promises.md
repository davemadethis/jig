---
id: 01MA26XHVWM0R2Q15K1H1PGFBV
kind: spec
target: this
change: new
destination: .jig/project/specs/promises.md
source: the owner, 2026-12-09, in a repo on jig (jig-?feedback-2026-12-09-promises-home):
joined-from: 01MA2X599A7435QHEB494R2Q17
---
# promises: one home in every repo for what its product promises, and to whom, each promise naming what holds it

Source: the owner, 2026-12-09, in a repo on jig (jig-?feedback-2026-12-09-promises-home):
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-promises-home.md)
- "I agree hard rules and principles are more foundational than decisions. They're ideally fixed lists that barely change whereas decisions get appended constantly. I think they need a first class home and maybe a better model that integrates them into the process of building code."
- "They make writing specs easier because they give rationale for agents to make their own decisions to keep the app internally consistent."
- "this makes me question my decision in the rules-code spec for repo's to have no rules of it's own. At the time I couldn't find examples of rules worth keeping, but we've found them: they're principles, hard rules, and dependencies, and there are examples from multiple repos."
- "principles are promises to users"; "hard rules, invariants, and dependencies are promises to code, app integrity, etc (and kinda to users, indirectly)".
- Rules "should be operational not prose".
- "Leave the shape and placement to jig's drafter" (as the report gives it).

## Intent
Every repo has one home for its users, principles, hard rules and dependencies, each entry naming its holder, beside the per-system invariants its pages already hold. Specs cite the promises they rest on, reviewers judge findings against them, and survey lists every promise held only by prose or by a test or check that doesn't exist.

## Done when
- [ ] `.jig/product/promises.md`, from `templates/promises.md`, has four sections: Users (who the product is for and not for), Principles (each with what it rules out), Hard rules and Dependencies. Each entry is one line in the code ruleset's shape: an id (`P1`, `H1`, `K1`), the promise with `Why:`, what holds it, and when. Users are held by the owner's word (smoke: `jig init` writes the file from the template).
- [ ] A hard rule or dependency's holder is a named test, a named step of the repo's check script, or the hook; a principle's is review against what it rules out. `jig survey` lists each entry held only by prose, and each whose named test or check step isn't in the repo, reusing the page Invariants' holder read (smoke: a hard rule naming a missing test is listed).
- [ ] A repo-wide invariant is a hard rule here; a system's invariant stays on its page (`rules-docs.md`, Invariants).
- [ ] A dependency's approval is its line under Dependencies, with the owner's word and date; the holder of "no unapproved dependency" is a step in the repo's own check that reads its lockfile, named on the line, so jig parses no lockfile.
- [ ] `rules-docs.md` names the home and what goes in it.
- [ ] The drafter's spec template has a `Rests on:` line for the promises a spec rests on; the reviewer skill ties each blocking finding to a promise or a spec line; a change to a promise is the owner's, on its card, before the change.
- [ ] `/jig:update` offers, one item at a time on the owner's yes, to move a repo's existing principles, hard rules and dependency lists into the home; it moves nothing itself.
- [ ] `marketing/FEATURES.md` has a row for promises, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `init`, `survey` and `docs` smoke sections pass while building.

## Out of scope
- Writing any repo's promises: each repo's own work.
- A lockfile reader in jig for any package manager: each repo's check, named as the holder.
- The R-scale on AGENTS.md's Risk line: the owner, 2026-12-05, "Strike 2, dont fold it".
- Scope questions, the strike trace and sources on Done-when items: `requirement-sources`.
- `rules-code.md`'s "A repo has no rules of its own" pointing here: `standards-rulesets`, which lands that file after this spec.


## Touches
- `plugin/templates/jig/process/templates/promises.md` (new), `spec.md` (`Rests on:`)
- `plugin/templates/jig/process/rules/rules-docs.md`
- `plugin/templates/jig/jig.py` (`jig init`, `cmd_survey`'s holder read)
- `plugin/skills/drafter/SKILL.md`, `reviewer/SKILL.md`, `update/SKILL.md`, `init/SKILL.md`
- `tests/smoke.sh` (`init`, `survey`, `docs`), `docs/records.md`, `marketing/FEATURES.md`

## Alternatives considered
- A page called core, or an AGENTS.md section: rejected by the owner, "I dont think a lone doc called core is a very jig way of holding them". [seen]
- Decision records for promises: rejected, since the owner set them apart: "fixed lists that barely change whereas decisions get appended constantly". [seen]
- A system with a page per kind (the reporting repo's own idea): more files for four short lists; one file is the leanest home. [assumed]

## Decisions
- Interpreted, unanswered (the owner's: "the shape of the promises home"): (1, recommended) one file, `.jig/product/promises.md`, four sections of rule lines, holders checked by survey, a dependency's check in the repo's own script; (2) a `promises` system with a page per kind (users, principles, hard rules, dependencies) and their tests as its code; (3) entries as decision records of their own kind. Because 1 reuses the rule line, the Invariants holder read and the repo's check, and adds one template and no parser.
- Interpreted: the users list here is the users page the requirement-sources reports asked for (`.jig/product/users.md`), as the promises report places it.
- Interpreted: this lands after `reported-fixes`, whose holder fix (a check step names a holder) it reuses.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
