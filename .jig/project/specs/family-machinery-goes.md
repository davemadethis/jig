---
id: 01MAK8DZ5805E1XRSSFKEF4Y0M
target: jig
kind: spec
change: new
destination: .jig/project/specs/family-machinery-goes.md
source: the owner / 2026-12-23
after: cites-list.md
---
# family-machinery-goes: proposals, the buffer, the cache, pointers and the pin key go, and staging is how one repo asks another for a change

Source: the owner, 2026-12-23: "the metarepo/pararepo relationship goes; and meso and poly go; keep visibility and one list of export targets". And: "staging is the only route; proposals go" and "the buffer goes; the staged spec is the only record".

Build after `cites-list`

## Intent

jig no longer carries the machinery that tied a pararepo to its metarepo. A repo asks another repo for a change by staging a file there, relies on its text through the cites list (`cites-list.md`), and reads its docs where they are. The two rules files for metarepos and pararepos become one short section.

## Givens

- `[seen]` `jig.py`'s `metarepo` section is about 650 lines and `pararepo` about 2,200. They hold `cmd_propose`, `withdraw_proposal`, `open_proposal`, the buffer (`buffer_rows`, `buffer_copy`, `is_buffer_claim`), the cache (`meta_cache`, `fill_cache`, `refill_cache`), the pointer grammar (`pointer_parts`, `split_pointer`, `stale_pointers`), pins (`pin_only`, `yanked_pin`, `pin_bump`, `stage_pin_bumps`) and `cmd_meta_init` and `cmd_para_init`.
- `[seen]` The `family report` section is 763 lines. `jig family` prints "what a metarepo's family has let sit: staged files, proposals, entries touching labelled work, two names for one thing".
- `[seen]` `rules-metarepo.md` is 181 lines and `rules-pararepo.md` 193.
- `[seen]` The repo registry and designers sit under the `pararepo` banner and are not the family's; about 600 lines under the `family report` banner are commit rules for docs and roadmaps.
- `[assumed]` About 2,500 lines leave `jig.py` and about 2,300 leave `tests/smoke.sh`. The design session's estimate, not traced.

## Decisions

The owner, 2026-12-23, each quoted:

- "staging is the only route; proposals go". On why: "I think proposals ended up being too stiff, I think staging for everything is a better bet now."
- "the buffer goes; the staged spec is the only record"
- Today's family report goes: "alright I think we could let it go", and "yes" to "Does the family report go, with the two-names check?"
- The names stay as names: "I think we should still call shared doc repos a meta since we're used to it. repos with a docs are still it's paras. Repos without are ortho. But they're just names, we're substantially reducing their complexity."
- A docs repo holds no code: "No, docs repos dont have code."
- How a change of shape ships: "We just want jig to lack the old way and define the new way and test after update that the new way is followed"
- A later staged spec's `jig delegate` stays: "I'm down with delegate, lets keep it"

Filled in by the trim session:

- `Interpreted:` "staging is the only route" and "lets keep it" sit together this way: staging is how one repo asks another for a change, and running another repo's own tool from here is a different thing that this spec does not forbid.

- `Interpreted:` What goes: `jig propose` and proposal branches, withdraw and `--answered`; the sync buffer and its claims; the gitignored cache and the part of `jig sync` that fills it; the pointer grammar and its stale-pointer checks; the `pin` and `contract_paths` keys; the staged `pin-bump` kind and `Works with:`; `jig family` and its two-names check; `cmd_meta_init` and `cmd_para_init` as separate setups.
- `Interpreted:` What stays, moved under its own banner where it sits under a family one: the repo registry, designers, and the commit rules for docs and roadmaps. The rule that a docs repo's trunk takes only merges (M4 in the rules file that goes) stays, as one of those commit rules, for a docs-only repo (The owner, 2026-12-24: "a docs-only repo's trunk still takes only merges"). The rule that a docs repo holds no code stays, read from the trait `family-declaration.md` defines; until that lands it reads today's `kind`.
- `Interpreted:` `rules-metarepo.md` and `rules-pararepo.md` are deleted. What survives of them (no code in a docs repo, the changelog line, cites) is folded into the one section on cites that `cites-list.md` adds to `rules-docs.md`, about 40 lines in all.
- `Interpreted:` From "staging is the only route; proposals go" and "the buffer goes; the staged spec is the only record": in a pararepo that plans from its metarepo's roadmap, `jig roadmap draft`, `edit`, `hold` and `unhold` refuse, and the refusal says to stage a `kind: roadmap` file in the metarepo. jig writes no such file itself. The metarepo's own `edit` may then change any section, since its hubnode writes what a pararepo asked for.
- `Interpreted:` From "staging is the only route; proposals go": `jig move` up stages through the path down and sideways already use, the sideways pointers branch goes, and step 2 prints the metarepo's citations of the moved text to fix by hand.
- The owner, 2026-12-23: "yes move-in goes, settled." `Interpreted:` `jig move-in` goes in this job: the command, its helpers, its smoke section and its lines in docs, rules and skills.
- `Interpreted:` This ships in the same release as `cites-list.md` or a later one, never an earlier one.
- `Interpreted:` `jig update`'s check lists, in a repo that still has them: a `pin` or `contract_paths` key, a buffer folder, a cache folder, a pointer in a page or spec, and an open proposal branch. The hand steps, in each family: merge or delete each proposal branch; write each citing repo's cites list; settle each open buffer claim as a staged request or nothing; delete the buffer and cache folders; delete the keys. No code converts any of it.

## Done when

- [ ] `jig propose` and `jig family` are unknown commands, and `jig sync` on a trunk fills no cache and takes nothing in from another repo.
- [ ] A plain search of `jig.py` finds none of: `proposal`, `buffer`, `meta_cache`, `pointer_parts`, `split_pointer`, `stale_pointer`, `pin_bump`, `contract_paths`. A designer's pointer, the path to its folder in the repos list, is a different thing and stays, and so do the names of what an older jig left, where jig refuses them or lists them to delete: `buffer.md` and the buffer folder, and the `contract_paths` key.
- [ ] `rules-metarepo.md` and `rules-pararepo.md` are gone from the templates, and no rule, skill or doc names them.
- [ ] A commit to a config holding `pin` or `contract_paths` is refused, naming the key (smoke).
- [ ] In a throwaway repo holding a buffer folder, a cache folder and a page with a pointer, `jig update`'s check lists each, and lists nothing once they are removed by hand (smoke).
- [ ] A staged file of kind `pin-bump` is refused by `jig staging check` as an unknown kind (smoke).
- [ ] A docs repo still refuses a commit that adds code, and a commit on its trunk that is not a merge (smoke).
- [ ] The smoke sections `metarepo`, `pararepo`, `pararepo_commands`, `sync_buffer`, `buffer_answered`, `pointers`, `pin_bump`, `claims`, `family_report` and `meta_shape` are gone or hold only what still exists.
- [ ] The handoff note gives the line counts of `jig.py`, the rules and `tests/smoke.sh` before and after.

## Out of scope

- The cites list and held rows: `cites-list.md`.
- The `kind`, `type`, `members` and `publics` keys: `family-declaration.md`.
- The roadmap's own cuts: `roadmap-entries.md`. What is left for it: everything but a pararepo's `draft`, `edit`, `hold` and `unhold`, which refuse already.
- `jig move` to another repo: `moves-by-hand.md`. What is left for it: `jig move` itself, staging in every direction; `jig move-in` is gone already.
- The report that replaces `jig family`: `links-report.md`.
- The export between a private repo and its publics: it stays.

## Touches

- `plugin/templates/jig/jig.py` (`metarepo`, `pararepo`, `family report`, `sync + merge`, `staging`, `update`, the hooks, the parser)
- `plugin/templates/jig/process/rules/rules-metarepo.md` and `rules-pararepo.md` (removed), `rules-docs.md`, `rules-repos.md`, `rules-staging.md`, `rules-inbox.md`
- `plugin/skills/` (every skill that reads the two rules files or names a proposal, the buffer or a pin)
- `docs/commands.md`, `docs/` pages for the family, `marketing/FEATURES.md`
- `tests/smoke.sh` (the sections named above)

## Alternatives considered

- Keep proposals beside staging: rejected by the owner, "too stiff". Reason is [seen].
- Convert each repo in `jig update`: rejected because a change of shape ships as a check and hand steps; the owner, "We just want jig to lack the old way and define the new way and test after update that the new way is followed". Reason is [seen].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
