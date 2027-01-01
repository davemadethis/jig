---
id: 01MB73XN7GBA2WZTVBB5N3V0AR
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-no-branch-left.md
source: the reviewer of cross-flavor-interop, 2026-12-31
---
# A listed repo with no branch left to be its trunk is judged by all of them

Source: the reviewer of `cross-flavor-interop`, 2026-12-31: "A repo whose every branch names this family's head is put in no family, and `jig repos` gives no reason, when the trunk rules leave no branch at all."
Bug-for: cross-flavor-interop
Bug-go: 2026-12-31 "One fix and one narrowly scoped review please."
Rests on: none

## Why
1. Why is the repo's name refused? `trunk_said` returns no config and no reason, which its readers take for "names no family".
2. Why has it none? Each of its rules drops a branch in favor of another, and nothing stops them dropping every one.
3. Why wasn't that seen? Rule 3 of `bug-names-and-trunk.md` says how to judge the configs left, and not what to do when none is.

## Givens
- [seen] A commit on `main` changes the config's `trunk` to `dev`. Until `dev` takes it, `main` names `dev` and `dev` names `main`, so each leaves it to the other. Going back does the same.
- [seen] Three more ways, by the reviewer: the branch named has no config; `main` and `master` are one commit, the origin's default is `master`, and the config names neither; a clone of one branch whose config names a `main` it hasn't got.
- [seen] Of 1,970 random states, 34 lost a family main's `jig.py` gives, 30 with no reason: 22 by this fault, and 8 rightly, since the trunk's config names another family, another head or none.
- [seen] The names need no fix: the search reads them from every branch, whatever `trunk_said` answers.

## One layer up
`trunk_said` is the only place the rules drop branches. The family, the privacy search and `jig repos` all read its answer. It already has a test for configs none of which is known to be the trunk's: all must name one head and one family.

## Correction
A correction: the branches are no longer judged, so none can be left over (`bug-names-and-trunk.md`, The rule).

## Intent
A listed repo is in its family when its checkout's flavor folder says so, and in none when it has no such folder.

## The rule
The owner, 2026-12-31: "why [...] does it not get as simple as "is there a .jig, .fjig, or .cjig"? if yes=can have a family if no=cannot, not in jig".

The config in the checkout's one flavor folder says the family. With no folder the repo is not in jig: its name is refused, and `jig repos` says to run its init.

## Done when
- [ ] `trunk_said` is gone, and no smoke case rests on which branches a listed repo has for its family. Source: the owner, 2026-12-31 (The rule).
- [ ] `bug-names-and-trunk.md`'s Done when holds: it has the cases and the checks. Source: The rule.

## Out of scope
- Which names the search refuses: `bug-names-and-trunk.md` settles it.

## Touches
- `src/jig/family/family.py` (`trunk_said`)
- `plugin/templates/jig/jig.py` (built)
- `tests/smoke.sh`
- `docs/registry.md`
- `.jig/project/specs/bug-names-and-trunk.md`

## Alternatives considered
- Judge every branch's config when the trunk rules leave none — rejected because the owner's rule asks no branch — this reason is [seen].

## Decisions
- The owner, 2026-12-31: "I'd refuse a repo that has no jig flavor (.jig, .cjig, .fjig). If you want it in the family, init it and be done w/ it".
- The owner, 2026-12-31: "why [...] does it not get as simple as "is there a .jig, .fjig, or .cjig"? if yes=can have a family if no=cannot, not in jig".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
