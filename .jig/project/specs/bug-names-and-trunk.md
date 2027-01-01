---
id: 01MB5MNJEGD90DY3HJ54JV6D3X
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-names-and-trunk.md
source: the reviewer of cross-flavor-interop, 2026-12-31
---
# The names a repo gives and the family it is in are two answers

Source: the reviewer of `cross-flavor-interop`, in its three blocking reviews in a row, the last on 2026-12-31. The symptom, as the job's brief put it: "a listed repo's family or names read wrongly when its checkout holds branches with different configs".
Bug-for: cross-flavor-interop
Rests on: none

## Why
1. Why was a family lost in rounds 1 and 2, and names let through in round 3? One list, `trunk_configs`, gives both: names are all it holds, a family only when it holds one config.
2. Why did each fix of one side break the other? A branch added to the look is a second config, which ends the family. A branch dropped is a name no longer refused.
3. Why does one list serve both? No code decides which branch is the trunk. It guesses at `main`, the origin's default, `master` and what is checked out, and counts what it finds.

## Givens
- [seen] The two questions fail in opposite directions. A config missed is a name let through, so the search must read more. A config too many ends a family, so the family must read one.
- [seen] `repo_trunk` runs `git merge-base` without `cwd_env` on main. Git sets `GIT_DIR` in the hook of a commit made in a linked worktree, so there the call asks the committing repo.
- [seen] Of the 29 listed repos here, both ways of reading give the same names for 25. In three, an older branch holds a name the repo no longer uses. In one, the checkout's config isn't committed, so no branch has it.

## One layer up
- `dotfolder` already says which flavor's folder a checkout holds, and `declared` already reads its config.

## Correction
A correction: the family is read where the flavor is, in the checkout's folder, and the search alone reads the branches.

## Intent
A listed repo is in its family when its checkout's flavor folder says so, and no commit names what a config there still names.

## The rule
The owner, 2026-12-31: "why [...] does it not get as simple as "is there a .jig, .fjig, or .cjig"? if yes=can have a family if no=cannot, not in jig".

1. **The family** of another listed repo is what the config in its checkout's one flavor folder says (`dotfolder`, `declared`). No folder, or two: it is in no family, and its name is refused. No branch, trunk or origin is asked.
2. **The names** refused for a repo outside this family, and every other family's name, come from that config and from every branch's, for the search alone: a name only an older branch gives is still that repo's.
3. This repo's own config is read from its trunk.
4. Every git call about another repo passes `cwd_env`.

## Done when
- [ ] Nothing judges a repo's family by its branches: `rg "trunk_configs|trunk_said|branch_configs" src docs` finds nothing. Source: the owner, 2026-12-31 (The rule).
- [ ] Smoke cases by real commits: each flavor's folder naming this family's head passes the repo's name; no folder, two folders and another family's refuse it, and that family's name too. Source: The rule, 1.
- [ ] A smoke case: a name and a family that only another branch gives are refused. Source: The rule, 2.
- [ ] `jig repos` says of a repo with no folder that it has no jig and to run its init, and says nothing of one that has it. Source: the owner, 2026-12-31 (The rule).
- [ ] The family module is shorter than main's, and the search makes no more git calls than main's over the same repos. Source: the owner, 2026-12-31 (The rule).
- [ ] `docs/registry.md` says the rule in place of "jig then reads both trunks … refuse every name they give", and `CHANGELOG.md` says it. Source: both state the rule this one replaces.
- [ ] `check.sh` passes, and the `privacy`, `repos`, `family`, `families`, `interop`, `links` and `cites` sections do. Source: `AGENTS.md`, Workflow.

## Out of scope
- `repo_trunk` keeps its own pick: it chooses which tree the cites, the links and a question to another repo read, and passes or refuses no name.
- What a repo's other branches say of its family.

## Touches
- `src/jig/family/family.py` (`config_said`, `listed_config`, `every_config`, `repo_trunk`, `family_names_here`)
- `src/jig/base/git.py` (`blobs_named`)
- `src/jig/privacy/search.py` (`privacy_terms`)
- `src/jig/commands/main.py` (the `jig repos` line)
- `plugin/templates/jig/jig.py` (built)
- `docs/registry.md`
- `docs/interoperability.md`
- `docs/data.md`, `src/jig/data/data.py`, `src/jig/cites/links.py`, `plugin/templates/jig/process/rules/rules-repos.md` and `rules-roadmap.md` (where another repo's config is read)
- `CHANGELOG.md`
- `tests/smoke.sh`
- `.jig/project/specs/cross-flavor-interop.md`

## Alternatives considered
- Judge the family by the repo's branches, its trunk or its origin's default — rejected because each rule for picking one left a state that answered wrong, and the owner ruled it out — this reason is [seen].
- The family written in the repos list by the owner — rejected because `docs/interoperability.md` has each repo's own config say it, and a second place can disagree with it — this reason is [seen].

## Decisions
- The owner, 2026-12-31, on which branch decides a repo's family: "repos belong to their family regardless of which jig they started with or moved to and should not be treated as an outsider or refused by name".
- The owner, 2026-12-31: "why [...] does it not get as simple as "is there a .jig, .fjig, or .cjig"? if yes=can have a family if no=cannot, not in jig".
- `Interpreted:` **Two flavors' folders** in one checkout put the repo in no family: `dotfolder` already refuses them, and `jig repos` names both.
- `Interpreted:` **A name on any branch is refused, however old.** A name no longer in use costs a token in its place. One let through is public.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
