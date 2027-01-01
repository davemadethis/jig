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
A correction: the test that judges the branches left judges every branch when none is.

## Intent
A listed repo is in no family only because its configs say so, and where they disagree `jig repos` says why.

## The rule
Where the rules leave no branch, a trunk that is here and holds no flavor's config puts the repo in no family, and `jig repos` says so. Otherwise every branch's config is judged, the origin's copies too. When all name the same head and the same family, the repo is in it. When they don't, it is in no family, and `jig repos` names one branch for each answer and says what to do by hand.

| | Branches: what each config's `trunk` is, and what it names | Answer |
|---|---|---|
| N1 | `main`, ahead of `dev`: `dev`, this head; `dev`: `main`, this head | in the family |
| N2 | `dev`, ahead of `main`: `main`, this head; `main`: `dev`, this head | in the family |
| N3 | `main`, ahead of `dev`: `dev`, this head; `dev`: `main`, nothing | in no family, with the reason |
| N4 | `main`: no config; `topic`: `main`, this head | in no family, with the reason |

## Done when
- [ ] N1 and N2 pass the repo's name and N3 and N4 refuse it, each a smoke case by a real commit. Source: The rule.
- [ ] `jig repos` prints no reason at N1, one at N3, naming `main` and `dev`, and one at N4, naming `main`. Source: The rule.
- [ ] Over the 2,000 random states of `bug-names-and-trunk.md`, no name some branch gives passes with the repo outside the family, and a family main's `jig.py` gives is lost only with a reason, or where the trunk's config names another or none. Source: the owner, 2026-12-31 (that spec's Decisions).
- [ ] `bug-names-and-trunk.md` says in rule 3 what happens when no branch is left, and its Givens count the lost families as they are. Source: the review's finding.
- [ ] `check.sh` passes, and the `privacy`, `repos`, `family`, `families` and `interop` sections do. Source: `AGENTS.md`, Workflow.

## Out of scope
- Which branches may be the trunk, and which are out of date: `bug-names-and-trunk.md` settles both.

## Touches
- `src/jig/family/family.py` (`trunk_said`)
- `plugin/templates/jig/jig.py` (built)
- `tests/smoke.sh`
- `docs/registry.md`
- `.jig/project/specs/bug-names-and-trunk.md`

## Alternatives considered
- Drop the rule that a branch leaves it to the one its config names — rejected because an older branch then ends its repo's family again (D5) — this reason is [seen].
- Only give the reason, and leave the repo out — rejected because every branch names this family, and the owner's ruling puts the repo in it — this reason is [seen].

## Decisions
- `Interpreted:` **Disagreeing branches still put the repo in no family** (N3). Nothing there says which is the trunk, so this is the case the first Bug's spec already refuses with a reason (D7).
- The owner, 2026-12-31, on a repo whose trunk holds no jig config while its other branches name this family: "I'd refuse a repo that has no jig flavor (.jig, .cjig, .fjig). If you want it in the family, init it and be done w/ it".
- `Interpreted:` **A trunk with no jig, whatever the other branches name.** The repo is in no family (N4), and `jig repos` says to set jig up on its trunk. Two branches that each name the other, both with a config, still pass (N1, N2).

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
