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
Source: the reviews of `bug-rig-keys`, 2026-12-28. The owner, 2026-12-28: "Add it", answering "Should I add the lost-wait bug in jig.py to the planned waits fix?"
Rests on: none

Build after `jig-modules`

## Intent
A wait on a spec, or on a staged file that becomes one, never ends before that spec is built and ends once it is. No wait is lost by a merge or a second line, and each reads the same whichever way it names the item. Splitting or joining an item commits no unrelated edit.

## Givens
Each was reproduced in a throwaway repo, at ac2d73eb unless it says otherwise.
- [seen] `with_item_header` writes a key's second line bare. An item with no `id:`, `after: gone.md` and then `after: app:<item id>, r.md`: after `jig item id`, the second line reads as a key named `app`, and `git commit` takes it. The wait is lost.
- [seen] `follow_afters` commits whole files: `item split`, `item join` and a `staging resolve` that renames a held file each committed an unrelated edit sitting in the waiting item. `item_split` already refuses a dirty roadmap.
- [seen] `staging resolve` of an unheld file that another spec's `Source:` names ends with "carried by" that spec, and `jig open` then opens what waited on the file, with the carrier not built.
- [seen] A draft job's worktree renamed an unheld file on resolving it, after trunk had gained an item waiting on the old name. After the merge that item names a file nothing has, and `jig open` opens it.
- [seen] With no rename, the wait ends as soon as the draft job resolves the file: the name is in no staging folder and on no trunk, though the draft hasn't merged, or even committed. The same holds on trunk between a resolve and its commit.
- [seen] `rig_state` shows `after: c1.md`, where no scope holds `c1.md`, as the bare name, and a wave leaves the spec out. By id it shows the spec, then its job. For a wait on an unheld staged file `jig rig` says "opens now" while `jig open` refuses, and `jig roadmap` shows no wait.
- [seen] A wait by id on an untracked staged file is lost, reproduced at e119cde6: an id's state is read at trunk's commit, so an id only the staging folder has reads as `cancelled`. With `first.md` staged and untracked, a file whose `after:` is its id shows under Can start now in `jig rig`, and `jig open` opens a job on a spec that waits so. The same wait by file name shows as a wait, and `jig open` refuses. The commit hook refuses a tracked item that names such an id.
- [seen] A held file resolves only in the trunk checkout, so the two draft cases concern unheld files.
- [seen] Closing a built spec deletes it from trunk, and each job opened before that still has it on its branch. A rule that counts every file on an open branch refused a spec waiting on the built one; one that counts only files the job added opened it.
- [seen] The corrections below, tried on a copy of `jig.py`, end each case above but the wait by id, whose correction hasn't been tried.

## Done when
- [ ] `with_item_header` writes a key's further line back as it was read, an unindented one as its own `key: value` line, so `jig item id` on the two-line `after:` above leaves both lines and the commit is refused with "isn't on one line" (smoke, `items`). Source: one-header-reader, round 2
- [ ] `item split`, `item join` and a held `staging resolve` refuse, before writing anything, when a tracked item whose `after:` they would rewrite has uncommitted changes, naming it (smoke, `roadmap`). Source: roadmap-waits, round 1
- [ ] A resolve that ends "carried by" a spec points each `after:` naming the file at that spec, and `jig open` refuses the waiting spec until the carrier is done. A carrier that itself waited on the file drops that wait, and an item left with no wait loses its `after:` line. Where the carrier waits on the waiting item, the commit hook refuses the ring as it does today, naming both (smoke, `roadmap`). Source: roadmap-waits, round 2
- [ ] When a file ends "carried by" a spec that isn't built and has no open job but a draft, that spec gains the waits the file had, by the function `jig item join` uses: none on itself, none twice, in the same commit and under the same refusal for a dirty item as the other `after:` edits, a ring refused by the commit hook (smoke, `roadmap`). Source: the review of 2988ef2d, S2
- [ ] In a job's worktree, a resolve that would end the file's name is refused with nothing written, naming the way on. For a rename: keep the name in `destination:`, or resolve in the trunk checkout. For a file "carried by" a spec: resolve it on trunk after the draft merges. This replaces the smoke case "waits: staging resolve in a job's worktree carries the wait there, and changes nothing on trunk" (smoke, `roadmap`). Source: roadmap-waits, round 3
- [ ] A name still waits while trunk has no item file of that name and either the trunk checkout's staging or specs folder has one, or an open job's worktree on this machine has added one since its branch left trunk, committed or not (`git -C <worktree> diff --merge-base --no-renames --diff-filter=A <trunk>`, over those two folders). For that, `staging resolve` in a job's worktree stages the spec it writes. One function answers this for `jig open`, `jig rig` and `jig roadmap`, in place of the staging-folder test in `spec_waits`, and reads a worktree only when some wait names a file or an id trunk lacks. Source: roadmap-waits, round 3. Smoke, `roadmap`:
  - with the file resolved in a draft's worktree and not committed, then committed, then synced with trunk, `jig open` refuses each time and the other two show the wait; once the draft merges, the wait is on the spec
  - with that spec built and closed, and an older, unrelated job still open, `jig open` opens what waited
- [ ] A wait by id holds as a wait by name does: an id no trunk item has, and no commit ended, still waits while a file the line above counts carries it on its `id:` line, read by the same function. Source: the reviews of `bug-rig-keys`. Smoke, `rig` and `roadmap`:
  - with two untracked staged files judged ready, the second's `after:` naming the first's id, `jig rig` lists the second after the first, not as one that can start
  - `jig open` refuses a spec whose `after:` names the first's id, and opens it once the first is dropped, in a repo outside a family
- [ ] `rig_state` takes each wait's key from `item_waits`, so a wait by file name shows as the spec, staged file or job it is, as its id does, and a wave takes both specs (smoke, `rig`). Source: roadmap-waits, round 4
- [ ] `rules-staging.md` says this in place of "nor does a spec taking the file in, so name the item's id where one may come" and "A waited-for file that isn't staged is gone": a spec taking the file in is what the wait names next, a job's worktree changes no name, and a file is gone once no trunk item or folder has it and no open job has added it. Source: the lines above
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh items roadmap rig staging` pass. Source: AGENTS.md

## Out of scope
- A file dropped or forwarded to another repo: it still ends a wait on its name, as `rules-staging.md` says. No finding asks otherwise.
- A staged doc or decision record resolved in a job's worktree: a wait on it still ends there, before the merge [seen, for a doc]. It lands as a page or as records under names of their own, so nothing on the branch says it is the file waited for, and matching any added page by name would hold waits that are over.
- Repairing a wait already lost: `jig update` changes no item.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `with_item_header`, `follow_afters`, `item_split` (which joins too), `done` in `cmd_staging`, `spec_waits`, `waits_left`, `rig_state`
- `plugin/templates/jig/process/rules/rules-staging.md`
- `tests/smoke.sh`, or the tests by module: `items`, `roadmap`, `rig`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- In a worktree, refuse only until `jig sync` (the reviewer's): rejected because trunk can gain a waiting item between the sync and the merge. This reason is [assumed].
- Rewrite the waits at merge: rejected because the merge would then edit items the branch never touched. This reason is [assumed].
- Count every item file on an open job's branch: rejected because a wait then outlasts the building of what it names. This reason is [seen].
- Compare the branch's commits alone (`<trunk>...<branch>`): rejected because the wait then ends from the resolve to the draft's commit, while the drafter fills the spec in. This reason is [assumed], from the review of this spec.
- Read the names in `spec_waits` alone: rejected because `jig rig` and `jig roadmap` then disagree with `jig open`. This reason is [seen].

## Decisions
- Interpreted: a wait holds while a draft job writes the file's spec, until that spec is built. `rules-roadmap.md` settles it: "Every wait is hard", and a draft "builds nothing". The finding also allowed the other reading, that the wait ends once the draft resolves the file, as now.
- Interpreted: the worktree refusal is for every such resolve, waited on or not, since the branch can't know what trunk will gain.
- Interpreted: a file taken in by a landed note, not a spec, is done, so a wait on it ends.
- Interpreted: `waits_left` asks whether a name or an id still waits, not `item_waits`: the commit hook, `jig wave plan` and `jig links` read `item_waits` too, and each judges what trunk holds.
- Interpreted: a wait by the id of a dropped untracked file ends only in a repo outside a family. A wait never ends early, and in a family an id nobody has can't be told from one in a repo that isn't on this machine. `jig open`'s refusal names the way out, the item's `after:` line.
- Interpreted: a spec that takes a file in takes its waits too, since "no wait is lost" covers what the file waited on. One built or under way doesn't: a wait there stops nothing. A draft job isn't under way: it builds nothing, so its spec takes the waits.
- Interpreted: the folders and worktrees count for this repo's own items only, since `waits_left` also reads the items of other repos in the family, whose files are not here.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
