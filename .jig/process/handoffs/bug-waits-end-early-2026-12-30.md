# Handoff: bug-waits-end-early

Commit: 9101245a98cc3b7a8246774a7f978cf752e17316
Date: 2026-12-30
Spec: .jig/project/specs/bug-waits-end-early.md
Id: 01MAXYS7KNWXKH2PG8S8G5DJX7
Deferred: .jig/process/deferred/bug-waits-end-early.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
A wait on a spec, or on a staged file that becomes one, holds until that spec is built, and `jig open`, `jig rig` and `jig roadmap` say the same, by name or by id.
- One function in `waits_left` answers whether a name or an id still waits. It counts the trunk checkout's staging and specs folders and what an open job's worktree added.
- A file a spec takes in: each wait on it moves to that spec, and that spec takes the file's own waits unless it is built or a job other than a draft has it.
- In a job's worktree `jig staging resolve` refuses to rename a file or to end one a spec carries, and says where to do it.
- `item split`, `item join` and a held resolve refuse, writing nothing, while an item they would rewrite has uncommitted changes.
- `jig item id` keeps a header key's further line, so the commit hook still refuses it.
- An update resolves by the `Source:` line of the spec it changed or, once that spec is gone, by the spec or landed note that names it.

## Done-when evidence
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: rc 0 on 9101245a's tree.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh roadmap staging staging_batches entries close waiting rig feedback links`: rc 0, 539 PASS lines (`grep -c PASS`), 0 FAIL, on 9101245a's tree.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh items repo_waits wave family_items`: rc 0, 109 PASS lines, 0 FAIL, on 9101245a.
- Not run: every other section, among them roadmap_edit, phase_types, rig_batch, rig_speed, decide, export, data, repos, cites, modules and help.
- A header key's further line: `items`, "items: jig item id on a header whose after: is written twice leaves both lines, and the commit is refused".
- Refusal while a waiting item is dirty: `roadmap`, "waits: jig staging resolve refuses while an item it would rewrite has uncommitted changes, naming it, and writes nothing", and the same for `item split` and `item join`.
- Carried by a spec: `roadmap`, "waits: a file carried by a spec: each wait on it, by name or id, is on that spec, which drops its own", "waits: jig open refuses what waited until the carrier is done, then opens it", "waits: a carrier that waits on the waiting item is a ring, refused at commit, naming both".
- The carrier gains the file's waits: `roadmap`, "waits: a spec taking a file in gains the file's waits, once each and none on itself, and jig open refuses it", "waits: a spec with an open job that takes a file in gains no wait", "waits: a spec with only a draft job open that takes a file in gains the file's waits", "waits: a held file's waits go to its spec in the resolve's own commit, refused first while that spec has uncommitted changes".
- The worktree refusal: `roadmap`, "waits: staging resolve renaming a file in a job's worktree is refused with nothing written, naming both ways on", "waits: staging resolve of a carried file in a job's worktree is refused, naming where and when to resolve it", "waits: a spec update its job took in resolves once that job has merged and closed the spec, on trunk or in a job, and its wait ends", "waits: a spec update whose id its spec names only off the `Source:` line is refused in a job, asking for that line".
- A name waits while a folder or a job has it: `roadmap`, "waits: a draft job that resolved the file and hasn't committed it holds the wait", "waits: the draft's commit holds the wait", "waits: the draft synced with trunk holds the wait", "waits: once the draft merges, the wait is on the spec", "waits: with that spec built and closed and a job opened before that still open, jig open opens what waited".
- A wait by id: `roadmap`, "waits: by the id of an untracked staged file, jig open refuses, and opens once the file is dropped"; `rig`, "rig: a staged file waiting by its id on another untracked one goes after it, not among what can start".
- `rig_state`'s keys: `rig`, "rig: a spec waiting on another by its file's name shows that spec, as by its id, and a wave takes both", "rig: with that spec an open job, the wait by its file's name shows the job".
- `rules-staging.md` says what a wait on a carried file names, that a job's worktree changes no name, and when a file is gone: by reading.
- tests/smoke.sh § roadmap: the case "waits: staging resolve in a job's worktree carries the wait there, and changes nothing on trunk" is replaced by "waits: staging resolve renaming a file in a job's worktree is refused with nothing written, naming both ways on" ← the spec's Done when line on a job's worktree

Each way a staged file or spec stops existing, against both sides of a wait. "By reading" means no smoke case shows it.

| How it ends | What waits on it | What it waited on |
|---|---|---|
| Resolved to a spec, same name | on the spec, by name or id | stays in the file |
| Resolved to a spec, renamed | the name is rewritten on trunk; refused in a job's worktree | stays in the file, by reading |
| Taken in by a spec | moves to that spec; refused in a job's worktree | that spec takes it, unless built (reproduced by a reviewer, no case) or a job other than a draft has it |
| Taken in by several specs | moves to the first only: the deferred finding | the first takes it, by reading |
| Taken in by a landed note | ends, the work is done | over, by reading |
| Resolved into a page or records | ends at the resolve, as Out of scope says, by reading | over, by reading |
| Dropped | ends; in a family a wait by an untracked file's id stays until taken off | goes with the file, by reading |
| Forwarded to another repo | by name it ends, as Out of scope says; by id, a held file's is read in the other repo, by reading | goes with the file, by reading |
| Split | on each new item | each new item has it |
| Joined | on the new item | the new item has all, once each, by reading |
| Built and closed | ends, even while an older job's branch still has the file | over |

## Review
- Round 1, review-work 2988ef2d: 1 blocking, taken; taken: 0 should-fix, 2 optional; deferred: 0. The blocking one: an update file couldn't be resolved once its job's merge had closed the spec.
- Round 2, review-change 2988ef2d..fbff83f0: 0 blocking; taken: 1 should-fix, 1 optional; deferred: 0.
- Round 3, review-change fbff83f0..9101245a: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 should-fix.
- Scope questions: the hubnode ruled three from the Intent, with no words from the owner: a dropped file's id in a family, a spec taking a file's waits, and a draft job not counting as under way. Each is an `Interpreted:` line in the spec, for the owner to confirm.

## Fold-in
- [x] docs/commands.md — no change because it lists commands, action words and flags, and none was added or renamed   (1 file)
- [x] docs/interoperability.md — no change because its Waits section covers another repo's items, whose waits read as before   (1 file)
- [x] docs/items.md — no change because it says what `after` is and how to wait on another repo's item, both unchanged   (1 file)
- [x] docs/rig.md — no change because it doesn't say how a wait is keyed or which spec it shows   (1 file)
- [x] docs/roadmaps.md — no change because an item's state and a chart's columns read as before; only which waits are left changed   (2 files)
- [x] docs/staging.md — no change because it says split and join move the waits in one commit, still true, and leaves the refusals to `rules-staging.md`, which is updated   (3 files)

## Shared files changed
- `src/jig/items/items.py`, `src/jig/staging/items.py`, `src/jig/staging/staging.py`, `src/jig/roadmap/plan.py`, `src/jig/roadmap/states.py`, `src/jig/rig/rig.py`: the functions the spec's Touches names.
- `plugin/templates/jig/jig.py`: their build.
- `plugin/templates/jig/process/rules/rules-staging.md`: the sentences the spec replaces.
- `tests/smoke.sh`: cases in items, roadmap and rig.
- `CHANGELOG.md`: one line under Unreleased, Fixed.

## Test by hand
Nothing: the smoke cases run each command end to end.

## Left
Nothing on the spec. One deferred finding, in the file above. `marketing/FEATURES.md` needs no row.
