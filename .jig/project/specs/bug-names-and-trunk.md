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
- [seen] The two questions fail in opposite directions. A config missed is a name let through, so the search must read more. A config too many ends a family, so the family must read the trunk alone.
- [seen] Main's `jig.py` has none of the three blocking findings. They came from fixing three findings part 1 had deferred. It has its own faults: its answer moves with what is checked out (M6, D2, T2 to T5), and a `trunk` that isn't text stops it (W1).
- [seen] `newest_copy` runs `git merge-base` without `cwd_env`. Git sets `GIT_DIR` in the hook of a commit made in a linked worktree, so there the call asks the committing repo, and an old copy is read as the trunk (K1). Every job commits from a linked worktree.
- [seen] D7 and T2 look the same to jig: `main` says one thing, the branch checked out calls itself the trunk and says another, and the origin's default isn't known. One is a repo that moved to `dev`, the other a branch trying something out.
- [seen] The states below were run in throwaway repos on four `jig.py` files: the one this job's branch started from ("main's"), the branch's (2542f059), the proposal the job's worker left, and one built to this spec. 29 of them were run again as real commits through the hooks, on all four, and answered the same.
- [seen] 2,000 random states, 1,970 of which main's `jig.py` can answer (the others are W1). With the repo outside the family, a name some branch's config gives was let through in 245 states by main's, 187 by the branch's, 176 by the proposal and 0 by this spec. A name main's refuses passed in 129, 138 and 330. In all 330 the repo counts as this family, or the name is the family's own. A family main's gives was lost in 10, 24 and 17: in 9 the configs judged name different families, which `jig repos` says, and in 8 the trunk's config names another family, another head or none. The figures for this spec are with `bug-no-branch-left.md` built. Without it 34 were lost, 22 of them only because no branch was left: 17 of those are in the family again, and 5 now have their reason.
- [seen] Over 6 repos, five with 62 branches and copies holding four different configs, the search makes 18 git calls on main's `jig.py`, 51 on 2542f059's and 49 built to this spec. Over 20 such repos it takes 0.7, 2.3 and 2.8 seconds.
- [assumed] No listed repo depends on being in no family while an older branch is out. A risk, not a base for the fix.

## One layer up
- `repo_trunk` asks which branch is the trunk too. It gives one answer, picked by what is checked out, so it has no count to break. It can follow an old branch that is out, but its readers (the launcher, the cites) neither refuse nor pass a name.
- `repo_identity` already takes the union of the names each flavor's config gives, which is the direction the search needs.
- `dotfolder` already returns an answer and why there is none, which is the shape the trunk needs.

## Correction
A correction: one read of the branches, two answers from it. The search takes the union, the family takes the trunk, and neither counts.

## Intent
What a listed repo's old branches say never costs it its family, and never lets a commit name what a config there still names.

## The rule
1. **One read.** Every flavor's config on every local branch and on every copy the origin has, whatever is checked out.
2. **The names** are all of them. For each listed repo outside this family, the search refuses every `name` and `family` any of those configs gives. For one inside it, every `family` but this family's own.
3. **The family** is what the trunk's config says:
   - The trunk may be the origin's default branch, the branch a checked-out config names, or `main` (`master` where `main` has no config). Each is read at its newest copy.
   - A branch whose config names another branch that is here leaves it to that one, which is read the same way.
   - A branch the origin's default contains is out of date. So is a `master` that `main` contains.
   - Every config left must name the same head and the same family. If not, the repo is in no family, and `jig repos` says why. Two flavors' configs on one branch, or a config naming a trunk that isn't here, change nothing by themselves.
   - Where no branch is left, a trunk that is here with no config puts the repo in no family. Otherwise, as when two each name the other, every branch's config is held to that same test (`bug-no-branch-left.md`).
4. Every git call about another repo passes `cwd_env`.

## The states
Each row is one listed repo, asked about from a repo whose family's head is H. A branch is written as its config's flavor, its `trunk`, and what it names: H, another family (A, B), or nothing. `F` is the asking repo's own family.
`in`: its name passes. `out`: its name is refused. A letter after it is a family name refused too. In H1 to H3 the listed repo is the head itself, and `unnamed` means the asking repo is refused its own family's name.
**less** marks an answer that lets through a name main's `jig.py` refuses.
M: the trunk is `main`. D: it is `dev`. T: a branch only calls itself the trunk. F: two flavors on one branch. W: a wrong `trunk` key. H: the head moved. K: as M13 and M9, in the hook of a commit from a linked worktree. `gone` is a branch that isn't here.

| | Branches: flavor, `trunk`, what it names | Origin's default | Out | main's jig | the branch | the proposal | this spec |
|---|---|---|---|---|---|---|---|
| M1 | `main`: jig, main, H | none | `main` | in | in | in | in |
| M2 | `origin/main`: jig, main, H; `main`: cjig, main, H | none | `main` | in | in | in | in |
| M3 | `master`: jig, master, H; `main`, `origin/main`: cjig, main, H | none | `main` | in | in | in | in |
| M4 | `origin/master`: jig, master, H; `main`, `origin/main`: cjig, main, H | master | `main` | in | in | in | in |
| M5 | `origin/release`: jig, main, H; `main`, `origin/main`: cjig, main, H | release | `main` | in | in | in | in |
| M6 | `old`: jig, main, H; `main`: cjig, main, H | none | `old` | out | in **less** | in **less** | in **less** |
| M7 | `main`: jig, main, H; `origin/main`: cjig, main, H | main | `main` | in | in | in | in |
| M9 | `master`: jig, master, nothing; `main`, `origin/main`: cjig, main, H | none | `main` | in | in | out | in |
| M10 | `origin/master`: jig, master, nothing; `main`, `origin/main`: cjig, main, H | master | `main` | in | in | out | in |
| M11 | `origin/release`: jig, main, nothing; `main`, `origin/main`: cjig, main, H | release | `main` | in | in | out | in |
| M12 | `master`: jig, master, H; `main`, `origin/main`: jig, main, nothing | none | `main` | out | out | out | out |
| M13 | `main`: jig, main, H; `origin/main`: jig, main, nothing | main | `main` | in | out | out | out |
| M14 | `main`: jig, main, family A; `origin/main`: jig, main, family B | main | `main` | out, A | out, B **less** | out, B **less** | out, A B |
| M15 | `topic`: jig, main, family A; `main`: jig, main, H | none | `main` | in | in | in | in, A |
| M16 | `topic`: jig, main, family A; `main`: jig, main, nothing | none | `main` | out | out | out | out, A |
| D1 | `origin/main`: jig, main, H; `origin/dev`, `dev`: cjig, dev, H | dev | `dev` | in | out | in | in |
| D2 | `main`, `origin/main`: jig, main, H; `origin/dev`, `dev`: cjig, dev, H | dev | `dev` | out | out | in **less** | in **less** |
| D3 | `master`: jig, master, H; `dev`: cjig, dev, H | none | `dev` | in | out | in | in |
| D4 | `main`: jig, main, H; `dev`: cjig, dev, H | none | `dev` | out | out | in **less** | in **less** |
| D5 | `origin/dev`, `dev`: cjig, dev, H; `main`: jig, dev, H | dev | `dev` | out | out | in **less** | in **less** |
| D6 | `main`: jig, main, nothing; `origin/dev`, `dev`: jig, dev, H | dev | `dev` | in | in | in | in |
| D7 | `main`: jig, main, nothing; `dev`: jig, dev, H | none | `dev` | in | in | in | out |
| D8 | `main`, `origin/main`: jig, main, nothing; `origin/dev`, `dev`: cjig, dev, H | dev | `dev` | out | out | out | in **less** |
| D9 | `origin/main`: jig, main, H; `origin/dev`, `dev`: jig, dev, nothing | dev | no config | out | in **less** | out | out |
| D10 | `main`, `origin/main`: jig, main, H; `origin/dev`, `dev`: jig, dev, nothing | dev | no config | in | in | out | out |
| D11 | `main`, `origin/main`: jig, main, H; `origin/dev`, `dev`: jig, dev, nothing | dev | `main` | in | in | in | out |
| D12 | `origin/main`: jig, main, H; `origin/dev`, `dev`: cjig, dev, family B | dev | no config | out, B | in **less** | out, B | out, B |
| D13 | `origin/main`: jig, main, family A; `origin/dev`, `dev`: jig, dev, family B | dev | no config | out, B | out, A **less** | out, A B | out, A B |
| D14 | `main`, `origin/main`: jig, main, family A; `origin/dev`, `dev`: jig, dev, family B | dev | `main` | out, A | out, A | out, A | out, A B |
| D15 | `main`, `origin/main`: jig, main, family A; `origin/dev`, `dev`: cjig, dev, H | dev | `dev` | out, A | out, A | out, A | in, A **less** |
| D16 | `main`: jig, main, nothing; `origin/dev`, `dev`: jig, dev, H | dev | `main` | out | out | out | in **less** |
| T1 | `main`: jig, main, family A; `next`: fjig, next, H | none | `next` | out, A | out, A | out, A | out, A |
| T2 | `main`: jig, main, family A; `next`: jig, next, H | none | `next` | in | in | in | out, A |
| T3 | `origin/main`: jig, main, family A; `next`: fjig, next, H | main | `next` | in | out, A | out, A | out, A |
| T4 | `master`: jig, main, family A; `next`: fjig, next, H | none | `next` | in | out, A | out, A | out, A |
| T5 | `main`, `origin/main`: jig, main, family A; `next`: jig, next, H | main | `next` | in | in | in | out, A |
| T6 | `main`: jig, main, H; `next`: fjig, next, nothing | none | `main` | in | in | in | in |
| T8 | `main`, `origin/main`: jig, main, nothing; `next`: fjig, next, H | main | `next` | out | out | out | out |
| F1 | `main`: jig, main, H + cjig, main, H | none | `main` | out | out | in **less** | in **less** |
| W1 | `main`: jig, ["main"], H | none | `main` | TypeError | in | in | in |
| W2 | `main`: jig, gone, H | none | `main` | out | out | out | in **less** |
| W3 | `main`: jig, gone, H | none | no config | in | in | in | in |
| W5 | `master`, `origin/master`: cjig, main, H | master | `master` | out | in **less** | in **less** | in **less** |
| H1 | `master`: jig, master, family F; `main`, `origin/main`: cjig, main, family F | none | `main` | named | named | unnamed | named |
| H2 | `old`: jig, main, family F; `main`: cjig, main, family F | none | `old` | unnamed | named **less** | named **less** | named **less** |
| H3 | `main`, `origin/main`: jig, main, family F; `origin/dev`, `dev`: cjig, dev, family F | dev | `dev` | unnamed | unnamed | unnamed | named **less** |
| K1 | `main`: jig, main, H; `origin/main`: jig, main, nothing | main | `main` | in | in | in | out |
| K3 | `master`: jig, master, nothing; `main`, `origin/main`: cjig, main, H | none | `main` | in | in | out | in |

- **The proposal** (every config on the candidate branches must name one head) breaks at M9, M10, M11 and K3: a repo that joined the family after an old branch was cut and then moved flavor drops out, which is the finding of rounds 1 and 2 again. At H1 the head's move takes the family's name from its own members.
- **It refuses less than main's `jig.py`** at M6, M14, D2, D4, D5, F1, W5 and H2.
- **This spec refuses less** at M6, D2, D4, D5, D8, D15, D16, F1, W2, W5, H2 and H3, on the owner's ruling (Decisions). It refuses more at M13, M14, M15, M16, D7, D10, D11, D13, D14, T2 to T5 and K1.

## Done when
- [ ] No list answers both questions: `trunk_configs` is gone, and `rg "trunk_configs" src docs` finds nothing. Source: Why 1.
- [ ] A smoke case per state that failed a round or the proposal, asked by real commits: M3, M4, M9, M10, M11, D1, D9, D12, D13 (`dev` renames the family, a branch with no config is out: both family names refused), H1 and F1 answer as this spec's column does. Source: the three reviews' findings; The states.
- [ ] The symptom is gone: the cases of rounds 1 and 2 pass the moved repo's name, and round 3's refuse the name and the family name, in one run of the `privacy` section. Source: the three reviews' findings.
- [ ] K1 is a smoke case that commits from a linked worktree, and it fails when `cwd_env` is taken out of the `merge-base` call. Source: Givens 3.
- [ ] M14, M16 and D14 refuse every family name a branch gives. Source: The rule, 2.
- [ ] `jig repos` prints one line under a listed repo whose configs left over disagree on the family, saying which branches they are on, or that one branch holds two flavors' (D7, F2), and none where they agree (F1). It stops nothing. Source: The rule, 3.
- [ ] The states the owner's answer settles (M6, M15, D2, D4, D5, D8, D15, D16, F1, W2, W3, W5, H2, H3) answer as that answer says, each a smoke case. Source: the owner, 2026-12-31 (Decisions).
- [ ] The search makes no more git calls than 2542f059's does over the same repos. Source: Givens, the last `[seen]`.
- [ ] `docs/registry.md` (Entries) states the rule in place of "jig then reads both trunks … refuse every name they give". The line "Two configs on two branches." in the job's spec is replaced by one naming this spec. `CHANGELOG.md`'s line on `cjig` and `fjig` repos in a family says what a repo's disagreeing branches do. Source: both state the rule this one replaces.
- [ ] `check.sh` passes, and the `privacy`, `repos`, `family`, `families`, `interop` and `cites` sections do. Source: `AGENTS.md`, Workflow.

## Out of scope
- `repo_trunk` keeps its own pick: it chooses which tree to read, and passes or refuses no name. It gets the `cwd_env` fix through `newest_copy`.
- Asking the origin which branch is its default. The search runs in a commit hook, and a hook waits on no network.
- Two branches that disagree with nothing here to tell them apart (D7). jig refuses, and the by-hand step settles it.

## Touches
- `src/jig/family/family.py` (`trunk_configs`, `trunk_config`, `newest_copy`, `family_names_here`)
- `src/jig/privacy/search.py` (`privacy_terms`)
- `src/jig/commands/main.py` (the `jig repos` line)
- `plugin/templates/jig/jig.py` (built)
- `docs/registry.md`
- `CHANGELOG.md`
- `tests/smoke.sh`
- `.jig/project/specs/cross-flavor-interop.md`

`rg -n "trunk_configs|trunk_config|newest_copy|family_names_here" src/jig` finds every reader: these files and `src/jig/family/names.py`, which takes the wider names as it is.

## Alternatives considered
- The proposal: in a family when every config found names one head — rejected because an older branch from before a repo joined ends its family (M9 to M11) — this reason is [seen].
- One list with a better pick of branches, as in rounds 1 to 3 — rejected because each branch added or dropped moves both answers — this reason is [seen].
- The trunk the checked-out config names, as main's `jig.py` reads it — rejected because the answer changes with a checkout, and a branch that only calls itself the trunk is believed (T2 to T5) — this reason is [seen].
- The origin's default branch alone — rejected because it is unknown in a clone that never asked, and can still be an older branch (M4, M10) — this reason is [seen].
- The family written in the repos list by the owner — rejected because `docs/interoperability.md` has each repo's own config say it, and a second place can disagree with it — this reason is [seen].

## Decisions
- The owner, 2026-12-31, on which branch decides a repo's family, asked whether to "let a repo's main branch alone decide its family" or "keep refusing those names until the old branches are gone": "repos belong to their family regardless of which jig they started with or moved to and should not be treated as an outsider or refused by name".
- `Interpreted:` **The trunk decides.** A repo is in the family its trunk names, whatever its older branches say (M6, D2, D4, D5, D8, D15, D16, H2, H3). Rejected: all branches agreeing (the proposal), and no new passes, which keep a moved repo out over an old branch.
- `Interpreted:` **A flavor, or what a move leaves behind, never puts a repo outside.** Where the trunk can't be told, the configs left over decide: when each names the same head and the same family, the repo is in it (F1, W2, W3, W5). A command that needs one launcher still refuses two dotfolders.
- `Interpreted:` **A disagreement about the family does.** Where the configs left over name different heads or families, or one names a head and another none, the repo is in no family, and `jig repos` says why (D7, F2, T1 to T5, T7). By hand: `git remote set-head origin -a` in that repo, deleting the old branch, or removing the folder it doesn't run. Main's jig passes D7 and T2 to T5, on the word of whichever branch is out.
- `Interpreted:` **Another family's name stays refused.** Where a repo is in this family and an older branch of it names a different one, that name is refused and the repo's own names pass (D15, M15). A family that renamed itself is held to the same: its former name is refused while a branch still gives it (H4).
- `Interpreted:` **A name on any branch is refused, however old.** A name no longer in use costs a token in its place. One let through is public.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
