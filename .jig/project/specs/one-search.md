# one-search: one way to find names in text, lists instead of variant code

Source: the owner, 2026-12-11, after pairs' private-word matcher failed four reviews: "Dude we have got to stop writing over complicated code in jig for searching, matching, updating... Just require that each pair have file in the private repo that lists the words that can't show up in the public version and have a model fill it by hand and show it to the owner for approval before the public pair can be published. SO MUCH SIMPLER."
Source: the owner, 2026-12-11: "How many times have we reinvented searching files for names? Scrubbing, looking up staged or spec files, etc... surely we could build one function for this and at most a few smaller functions for each feature that augment for their application of the tool. We can rely more on lists, too, and listing possible variations once rather than trying to write code that finds those variations each time they run - that's so much wasted energy."
Source: the owner, 2026-12-11: "We should start spec a job that does a proper sweep, rebuilds them with shared design patterns and shared infrastructure with the goal of reducing the codebase's complexity and relying more on one time setups than code that cannot fail because it covers 10,000 edge cases (exaggerating for effect here)."
Source: the owner, 2026-12-11: "I'd rather a model search by hand, catch a new name that got through, have to add it to the list and fix the release, then to write code that is still going to miss something eventually. We should have a bias towards that way of thinking."

## Intent
jig finds a name, word or citation in text one way: one plain search over a list. Spelling variants are written once in the list, not derived by code each run. Every search that duplicates it is moved onto it or deleted, so `jig.py` gets smaller.

## Done when
- [ ] **The sweep, first.** Before any rebuild, the job lists every place in `plugin/templates/jig/jig.py` that searches text for a name, word, path or citation, matches or normalizes text to do so, or rewrites what it finds. That covers privacy, export, scrub, push checks, staged and spec lookups, stale pointers, citation rewrites, glossary terms, repo and owner names, and D23's statement split. Each row gives:
  - the function or functions and their line count;
  - what it finds and why;
  - which list would hold its variants;
  - the proposal: move it onto the shared search, keep it (with why a list can't serve), or delete it.

  The list goes to the owner as a decision card. The owner's answers go into this spec under `## Sweep`, each with the owner's words. Nothing is rebuilt before that.
- [ ] **One search.** `jig.py` has one search function. Given a list of words and the texts or files to read, it returns each hit as path, line number and word, matched as a plain case-insensitive substring. It does no normalizing, edge rules, accent folding or line joining. At most a few small per-feature functions sit on top: which list, which files, and what a hit does (refuse, warn, rewrite).
- [ ] **Lists hold variants.** Each list a feature reads is a plain file, one entry a line, under `.jig/process/` or the machine's jig config. A model fills it once, by hand, and the owner approves it, where the sweep says so. No code derives a variant the list could hold.
- [ ] Where a check guards something that must not get out (private words, names), the step that runs it also has a model read the output by hand. A miss either one finds is fixed by adding to the list, never by adding matching code. The rule saying so is in the ruleset that check belongs to.
- [ ] Every row the owner approves is done as approved. The two normalizers, `squeeze` and pairs' `squeezed`, are gone or merged into one.
- [ ] **Smaller.** The handoff note gives the line counts of `jig.py` and of its search functions before and after. Both go down, and the note says by how much.
- [ ] **Tests.** Every smoke section covering a moved search still passes. A test of variant-finding code becomes a test of a list entry, or is deleted with its code.
- [ ] Each page describing a changed check (`docs/hooks.md`, `docs/data.md`, the privacy and pairs pages, `docs/commands.md`) says what the check does now: the current version only.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` exits 0, with the touched smoke sections passing.

## Out of scope
- pairs' own rebuild: job pairs rebuilds its private-word, export and push checks on this spec's search and its approved list, once this job's search lands.
- Parsing that isn't a search for names, such as reading a `pg_dump` (`jig schema check`). It is listed in the sweep only if it matches names. The `another repo` gauge `schema-check-live` measures the dump reader.
- Conversion code for repos already on jig: a list that moves gets hand steps in the release notes (migrations by hand).

## Touches
- `plugin/templates/jig/jig.py`
- `tests/smoke.sh`, `tests/fixtures/**`
- `plugin/templates/jig/process/rules/` (the rules naming a changed check)
- `docs/hooks.md`, `docs/data.md`, `docs/commands.md`, `docs/workflows.md`
- `CHANGELOG.md`

## Alternatives considered
- Patch each matcher as reviews find gaps: rejected by the owner, 2026-12-11. pairs took four rounds and about 600 lines, and the next gap was still there [seen].
- Fold this into `trim` or `jig-modules`, both approved: possible, since all three touch `jig.py`. `jig consolidate` decides that when it opens; this spec holds the search work on its own until then.

## Decisions
- Interpreted: the sweep comes before the rebuild, and the owner rules on each row. The owner asked for "a proper sweep", and the rows decide what gets deleted.
- Interpreted: the shared search is a plain case-insensitive substring match. Anything looser goes in a list.
- Interpreted: the measure is the line counts of `jig.py` and of its search functions, before and after. The owner named the goal ("reducing the codebase's complexity") but no number.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
