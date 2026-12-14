# links: one record of how a repo relates to others, each link stated once

Source: the owner, 2026-12-14, in jig's hubnode session, on one record of repo links: "where will the record go? if records are duplicated in each repo one can go stale"; on moving every direct read to it: "we're working towards 1.0.0 now, I'd say do it now. we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions"; and on taking it out of pairs as its own job: "Yes, split it".
Scope: 1.0.0/build

## Intent
A repo's links to other repos (its family, its pair, its related list) are each stated once, in the repo that owns them, and read by one function, so no two readers can disagree and no key can go stale against its copy.

## Done when
- [ ] Each link is stated once. A pararepo states its family in `meta`, which it needs to set up on a fresh clone. The private half states its pair in `pair`, and each repo states its own `related`. `paras` leaves metarepo configs. The commit hook refuses a metarepo config that still has `paras` and names the hand step.
- [ ] `links(repo)` is the one reader of `meta`, `pair` and `related`. `git grep` finds no other read of those keys from a config in `plugin/templates/jig/jig.py`. It builds the record on each call and never stores it: each other repo's name and its relation (`meta`, `para`, `pair` or `related`). A metarepo's pararepos are the registered repos whose trunk config names it in `meta`. A registered repo whose trunk can't be read is named in the report, as unreached repos are today.
- [ ] Every question about other repos is a filter on that record. Where a buffer claim may move is `meta` and `para`, which `family_names` answers today. The names the push search and the export let through are all of them, which `related_repos` answers today. Where the export writes is `pair`. No second lookup of the family remains, and a function left as a one-line filter is removed.
- [ ] The handoff note gives `jig.py`'s line count, and the count of direct config reads of the four keys (69 at the start), at the job's start and at its handoff.
- [ ] `docs/hooks.md`, `rules-pararepo.md`, `rules-metarepo.md` and a `CHANGELOG.md` Breaking entry describe it, with the hand step: delete `paras` from each metarepo's `.jig/process/config.json` on its trunk, after its pararepos are registered on that machine and it has updated to the release that carries this.
- [ ] Every smoke section touching families, pararepos, buffer claims, sync, move-in, pin bumps, the inbox, items or pairs passes, with its fixtures that write `paras` rewritten. `check` passes.

## Out of scope
- A conversion in `jig update`: migrations are by hand (the owner's rule), so a format change ships a check and a hand step.
- Several pairs per repo: the held staged doc `several-pairs.md` in 1.0.0/privacy.

## Touches
- `plugin/templates/jig/jig.py`: `links`, `family_names`, `related_repos`, `para_of`, `meta_of`, `load_meta`, `paras_at`, the pararepo setup, and every direct read of `meta`, `paras`, `pair` and `related`
- `plugin/templates/jig/process/rules/rules-pararepo.md`, `plugin/templates/jig/process/rules/rules-metarepo.md`, `docs/hooks.md`, `CHANGELOG.md`
- `tests/smoke.sh`: the fixtures that write `paras`

## Alternatives considered
- The metarepo states the family in `paras` and pararepos drop `meta` — rejected because setting up a pararepo on a fresh clone needs its metarepo's name before any registered repo can be searched, and an unreached metarepo is reported by that name (the pairs worker's finding, jig.py's pararepo setup and `unreached`) — reason is [seen]
- A group field on each entry in the machine's repo list — rejected because it isn't in git and the owner put links beside `meta` and `paras` in each repo's config — reason is [seen]
- Keep both `meta` and `paras` and check that they agree — rejected because it keeps two statements of one fact, which is what this removes — reason is [seen]

## Decisions
- The pararepo owns its family link, and the metarepo's side is derived. The owner asked for each link to be stated once; `meta` is the side a repo can't start without.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
