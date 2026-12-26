---
id: 01MAT29ZZ9SZG9JGQHMFNRHY0J
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-links-item-place.md
source: links-report's three blocking reviews, 2026-12-26
---
# bug-links-item-place: `jig links` answers a wait as `jig open` does

Source: the reviewer, 2026-12-26: the three blocking reviews of links-report. The symptom, in the hubnode's words: "`jig links` names the wrong repo, or none, for an item that moved between repos: each review found another forwarding case reported as a wait on nothing, or not reported at all."

Bug-for: links-report

## Why
1. Why did each review find another moved item reported wrong? `jig links` has its own rule for which repo an id is in (`RepoLinks.owner`), and each round patched one branch of it.
2. Why its own rule? `jig open`'s reader, `family_states`, takes a `Family`, and `Family` reads the repo it runs in. It can't be asked about another repo's wait.
3. Why did the rule keep failing? It takes a repo that forwarded an id for one that has it, and prints nothing where it finds no repo. `jig open` says `not reached` there, and refuses.

## Givens
- [seen] A `<repo>:<id>` wait is read by one function in both commands, `repo_states`. The fault there is in what `links` does when that repo has no such item: it looks up the forward, and drops the line if the receiver isn't on this machine.
- [seen] A wait by bare id, roadmap entry or scope is read by two. `jig open` asks the repo itself, then its family's head, then the members by name. `links` asks every tied repo that has a file with the id, then ends, then forwards, in an order that starts with the repo it runs in.
- [seen] Throwaway repos, one family of a head and members `a` to `d`, and two stand-alone repos. 67 waits in `d` were read at 98e77047 by `jig links` and by `spec_waits`, the check `jig open` refuses on. They disagree on 11 with every repo here, on 32 with `b` off the machine, and on 34 with the head off it. 13 of the 32 name a repo that isn't here, which `links` lists only under Not reached.
- [seen] A trial of the correction below, on a copy of `jig.py`: no disagreement in any of those views, nor in the sender or the stand-alone repo, and both ends of every pair of repos print the same lines. `jig open`'s own answers are the same before and after, for 293 waits.
- [seen] Its cost, in git starts for `jig links`: 51 against 50 in a member with no wait on another repo, 102 against 90 in one with such waits, and the same with 30 waits as with 5. It is as long as the code it replaces.
- [seen] The lost ring (round 3, should-fix 2) has another cause: the waits are kept by id alone, so a second copy of an item overwrites the first one's.

| The wait in `d` | Where X is | `jig open` | `jig links` should print | At 98e77047 |
|---|---|---|---|---|
| `a:X` | in `a`, not done, or dropped there, or split with a piece dropped | refuses | waits on a's `x` (its state) | the same |
| `a:X` | done in `a` | opens | nothing, or a move left half done | the same |
| `a:X` | `a` forwarded it, whatever became of it | refuses: not found in `a` | waits on a:X, which a doesn't have | nothing if the receiver isn't here |
| `d:X` | `d` forwarded it | refuses: not found in `d` | waits on d:X, which d doesn't have | nothing |
| `z:X` | `z` isn't on this machine | refuses: `z` is not reached | waits on z:X (not reached), and `z` under Not reached | only Not reached |
| bare id, entry or scope | forwarded once or more, the last receiver here, not done | refuses | waits on c's `x` (its state) | the same |
| the same | done or dropped in the last receiver | opens | nothing | the same |
| the same, the sender's own wait too | the last receiver isn't here | refuses | waits on X (not reached) | nothing after one forward, "which a doesn't have" after two |
| the same | forwarded and sent back | as any item of `a` | waits on a's `x` (its state). In `a` it is a wait inside one repo, not listed | the same |
| the same | in two repos, done in the first `jig open` asks | opens | nothing, and the item under One item in two repos | a wait on the other copy |
| the same | in no repo reached | refuses | waits on X (not reached) | "which no repo reached has", under Waits on nothing |
| the same, the family's head not here | anywhere but in `d` | refuses | waits on X (not reached), and the head under Not reached | nothing for most |
| bare id, in a stand-alone repo | it forwarded X | refuses, even once X is done | waits on X (unknown) | nothing once done |
| a scope or phase of the head's roadmap | nothing is in it yet, no check either for a phase, or a check of the phase is open | refuses | waits on alpha/h (not done) | nothing |
| any, X in the receiver's staging folder and in no commit | | refuses | waits on b's `x` (staged) | the same |

## One layer up
- `family_states` is the pattern: ask each repo whether it has the item, first answer wins, `not reached` for none. A forward is never an answer.
- `jig item show` has the same fault: for an item `a` forwarded to `b` it prints "a, specced", the repo from the forwarder and the state from `b` [seen]. It decides no wait, so it is left (Out of scope).

## Correction
A correction: `links` stops deciding where an item is and asks what `jig open` asks. No forward is looked up anywhere in it.

1. `Family(root, trunk)` reads its roadmap, glossary and config at `root`, and takes that repo's names as the ones a product it controls may carry. Today most of those reads ignore `root`. For the repo jig runs in nothing changes.
2. `RepoLinks` builds one `Family` for each roadmap its repos plan from, only when a wait or a lost entry needs it, and takes from it the order of repos and which are not reached (`unreachable`, in place of `away`). A head counts as the planner only when it has a roadmap, as `planned_by` says.
3. `owner(n, id)`: `n` if its files have the id. Else the first of `n`, the planner and `Family.others` whose `own_items` has it, else the first with it in its folders, else none.
4. A wait's state: with a repo, `state` as today. With none, `not reached` for a `<repo>:<id>` whose repo isn't here, and for a bare id whatever `family_states` says: `not reached`, or in a stand-alone repo `unknown` or `cancelled`.
5. Whatever `jig open` refuses gets a line. "which <repo> doesn't have" is only for a `<repo>:<id>` whose repo is here without the item. Every other is a wait, with the item, or the ref as written, and the state.
6. A wait on a scope with nothing in it, or on a phase with an open check, or with no scopes and no checks, gives a line for the ref itself, in a repo that plans from another's roadmap.
7. A roadmap entry is in no repo reached when no tied repo's `known_items` has it, the roadmap's own repo asked first.
8. The waits a ring is found from are kept by repo and id, not by id.

Gone with it: the forwarder as a fallback in `owner`, both `forwarded_items` lookups in `links_report`, `away`, and the "no repo reached has" wait.

## Intent
A wait `jig open` refuses because of another repo is always in `jig links`, with the same answer, however `after:` names it and wherever the item went.

## Done when
- [ ] The symptom is gone (smoke, `links`): with the last receiver off the machine, after one forward and after two, `<forwarder>:<id>` prints "which <forwarder> doesn't have", and a wait by bare id and by scope prints `(not reached)`, in a third repo and in the sender. With the receiver here and the item done, the bare id and the scope print nothing. Source: round 3, blocking 1 and should-fix 1; round 2, blocking 1.
- [ ] The two commands agree (smoke, `links`): in one family, `jig links --json` has a `wait` or `no item` row for a waiting spec exactly when `jig open --dry-run` says it waits. The specs cover the table's rows, none waits on its own repo's item, and the loop runs with all repos here and with a receiver off the machine. Source: the hubnode's scope for this spec.
- [ ] A ring across two repos is still reported when one of its items also has a copy in the other repo with no `after:` (smoke). Source: round 3, should-fix 2.
- [ ] Git starts for `jig links` are the same with six specs waiting on one item as with one, and `jig links` in a member with no wait on another repo starts at most one more git than at 98e77047 (the first in smoke, the second by hand, in the note). Source: the ruling that a state is read only for a wait on another repo.
- [ ] A plain search finds no `forwarded_items` in `RepoLinks` or `links_report`, and together they are no longer than at 98e77047 (239 lines). Source: the ruling that the fix removes special cases.
- [ ] Links in `rules-roadmap.md` says a wait's state is the one `jig open` reads, and `not reached` where it finds none. Source: AGENTS.md, Code.
- [ ] `check` and the smoke sections `links`, `repo_waits`, `family_items`, `rig` and `roadmap` pass. In `links` only three existing cases change, those with a repo off the machine (a wait naming it, an item forwarded to it, the head): each asserts no open link today, and now asserts one wait, `(not reached)`. Source: AGENTS.md, Commands.

## Out of scope
- Saying where a forwarded item went: a held item's forwarding commit names the receiver in that repo's log, and following it is what failed three times.
- Listing a receiver under Not reached when only a forward names it: the job's spec lists a repo a wait, a cite, a `head` or a `moved-from:` names.
- A scope's or phase's own `after`: ruled out of the report for this job.
- `jig open` and `jig roadmap` on a staged file in no commit: they say "not found" or "not reached" where `links` says staged, since they read trunk alone. All three hold the wait.
- A stand-alone repo's bare wait on an item it forwarded, which `jig open` never frees: that is `jig open`'s reading, and the wait written `<repo>:<id>` does free. `links` now shows it.
- `jig item show` naming the forwarder: another command, which decides no wait.
- A checkout on an old branch showing one item twice (round 2, finding 4): deferred for this job.

## Touches
- `plugin/templates/jig/jig.py`: `Family.__init__`, `RepoLinks`, `links_report`
- `plugin/templates/jig/process/rules/rules-roadmap.md`: Links
- `tests/smoke.sh`: `links`

## Alternatives considered
- Follow the forwards to the last repo (round 3's suggested fix) — rejected because it gives `<repo>:<id>` an answer `jig open` doesn't, and ends at the same `not reached` when the receiver isn't here — this reason is [seen].
- Skip only the waits that name no repo, the one-condition fix for round 3's blocking finding — rejected because the two-forward case, the sender's own wait and the second copy stay wrong — this reason is [seen].
- Have `family_states` return the repo too, with a `Family` for each repo — rejected because in the trial it started git 168 times against 107, reading one config and roadmap once per member, and it changes a function every command uses — this reason is [seen].
- Read trunk alone, as `jig open` does, and drop the look in the folders — rejected because every normal move would again be a wait on an item the receiver "doesn't have" until its half lands (round 1, finding 3) — this reason is [seen].

## Decisions
- Interpreted, accepted by the hubnode: a wait on a repo that isn't here is an open link, so `jig status` and `jig rig` count it. The job's spec wants nothing about that repo reported as wrong: the line is under Waits with the state `not reached`, never under Waits on nothing.
- Interpreted, accepted by the hubnode: an id no repo reached has isn't called a wait on nothing. jig can't tell it from the id of a repo that isn't here. "Waits on nothing" keeps the case it can tell: the repo the wait names is here without the item.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
