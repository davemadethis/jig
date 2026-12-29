---
id: 01MAXYS7KNWXKH2PG8S8G5DJX7
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-waits-end-early.md
source: the 0.24.0 retro, 2026-12-28
---

# A wait holds until what it names is done

Source: the reviews of the 0.24.0 jobs (one-header-reader, roadmap-waits). The owner, 2026-12-28: "settle the 0.24.0 findings as listed". The owner, 2026-12-28: "write the five retro fixes' specs now and build them after jig-modules".
Rests on: none

Build after `jig-modules`

## Intent
A wait written in an item's `after:` never ends before what it names is built, is never lost by a merge or a second line, and is read the same whichever way it names the item. Splitting or joining an item commits no unrelated edit.

## Givens
Each was reproduced in a throwaway repo at ac2d73eb.
- [seen] `with_item_header` writes a key's second line bare. An item with no `id:`, `after: gone.md` and then `after: app:<item id>, r.md`: after `jig item id`, the second line reads as a key named `app`, and `git commit` takes it. The wait is lost.
- [seen] `follow_afters` commits whole files: `item split`, `item join` and a `staging resolve` that renames a held file each committed an unrelated edit sitting in the waiting item. `item_split` already refuses a dirty roadmap.
- [seen] `staging resolve` of an unheld file that another spec's `Source:` names ends with "carried by" that spec, and `jig open` then opens what waited on the file, with the carrier not built.
- [seen] A draft job's worktree renamed an unheld file on resolving it, after trunk had gained an item waiting on the old name. After the merge that item names a file nothing has, and `jig open` opens it.
- [seen] With no rename, the wait ends as soon as the draft job resolves the file: the name is in no staging folder and on no trunk, though the draft hasn't merged. The same holds on trunk between a resolve and its commit.
- [seen] `rig_state` shows `after: c1.md`, where no scope holds `c1.md`, as the bare name, and a wave leaves the spec out. By id it shows the spec, then its job. For a wait on an unheld staged file `jig rig` says "opens now" while `jig open` refuses, and `jig roadmap` shows no wait.
- [seen] A held file resolves only in the trunk checkout, so the two draft cases concern unheld files.
- [seen] The corrections below, tried on a copy of `jig.py`, end each case above.

## Done when
- [ ] `with_item_header` writes a key's further line back as it was read, an unindented one as its own `key: value` line, so `jig item id` on the two-line `after:` above leaves both lines and the commit is refused with "isn't on one line" (smoke, `items`). Source: one-header-reader, round 2
- [ ] `item split`, `item join` and a held `staging resolve` refuse, before writing anything, when a tracked item whose `after:` they would rewrite has uncommitted changes, naming it (smoke, `roadmap`). Source: roadmap-waits, round 1
- [ ] A resolve that ends "carried by" a spec points each `after:` naming the file at that spec, and `jig open` refuses the waiting spec until the carrier is done. A carrier that itself waited on the file drops that wait, and an item left with no wait loses its `after:` line (smoke, `roadmap`). Source: roadmap-waits, round 2
- [ ] In a job's worktree, a resolve that would end the file's name (a rename, or "carried by" a spec) is refused with nothing written, naming both ways on: keep the name in `destination:`, or resolve in the trunk checkout. This replaces the smoke case "waits: staging resolve in a job's worktree carries the wait there, and changes nothing on trunk" (smoke, `roadmap`). Source: roadmap-waits, round 3
- [ ] A name still waits while the trunk checkout's staging or specs folder, or an open job's branch, has an item file of that name that trunk doesn't. One function answers this for `jig open`, `jig rig` and `jig roadmap`, in place of the staging-folder test in `spec_waits`, and reads a branch only when some wait names a file trunk lacks (smoke, `roadmap`: with the draft unmerged, `jig open` refuses and the other two show the wait; once it merges the wait is on the spec). Source: roadmap-waits, round 3
- [ ] `rig_state` takes each wait's key from `item_waits`, so a wait by file name shows as the spec, staged file or job it is, as its id does, and a wave takes both specs (smoke, `rig`). Source: roadmap-waits, round 4
- [ ] `rules-staging.md` says this in place of "nor does a spec taking the file in, so name the item's id where one may come" and "A waited-for file that isn't staged is gone": a spec taking the file in is what the wait names next, a job's worktree changes no name, and a file is gone once no trunk item, folder or open job's branch has it. Source: the lines above
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh items roadmap rig staging` pass. Source: AGENTS.md

## Out of scope
- A file dropped or forwarded to another repo: it still ends a wait on its name, as `rules-staging.md` says. No finding asks otherwise.
- Repairing a wait already lost: `jig update` changes no item.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `with_item_header`, `follow_afters`, `item_split` (which joins too), `done` in `cmd_staging`, `spec_waits`, `waits_left`, `rig_state`
- `plugin/templates/jig/process/rules/rules-staging.md`
- `tests/smoke.sh`, or the tests by module: `items`, `roadmap`, `rig`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- In a worktree, refuse only until `jig sync` (the reviewer's): rejected because trunk can gain a waiting item between the sync and the merge. This reason is [assumed].
- Rewrite the waits at merge: rejected because the merge would then edit items the branch never touched. This reason is [assumed].
- Commit only the `after:` line of a dirty item: rejected because it needs partial staging, and refusing is what a dirty roadmap already gets. This reason is [assumed].
- Read the names in `spec_waits` alone: rejected because `jig rig` and `jig roadmap` then disagree with `jig open`. This reason is [seen].

## Decisions
- Interpreted: a draft job doesn't end a wait on the file it specs, since every wait is hard (`rules-roadmap.md`) and a draft builds nothing.
- Interpreted: the worktree refusal is for every such resolve, waited on or not, since the branch can't know what trunk will gain.
- Interpreted: a file taken in by a landed note, not a spec, is done, so a wait on it ends.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
