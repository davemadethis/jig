# Handoff: bug-one-judge

Commit: 373287a56dbe931e83a0d4490af3248f30f8fc1c
Date: 2026-12-26
Spec: .jig/project/specs/bug-one-judge.md
Id: 01MA2XCK0DSSHM7DT7E35NWMEZ
Replaces: .jig/process/handoffs/bug-one-judge-2026-12-25.md
Deferred: .jig/process/deferred/bug-one-judge.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Each rule jig judged in two places is one function, so what one command writes the next one takes.
- **M4** (a metarepo's trunk takes only merges): `needs_merge` judges one change, deletions and both paths of a rename counted. The commit hook, the push and the release call it. Deleting a record already superseded needs no merge.
- **A push** is judged on the refs it sends: trunk by its history to the commit sent, a tag by its own. A push sending neither isn't judged by trunk.
- **A spec's state** is its newest landed note's (`newest_notes`, `full_notes`, `newest_note`). A partial note after a full one puts the spec back in flight, and `jig rig` and `jig next` name each spec in flight that no open job builds. A note about another item, an earlier spec's of the same name, says nothing of a new spec (`other_item`), so `jig rig` lists the new one as waiting.
- **A staged decisions file** has one reader, which refuses a file with no record, or lines before its first, for `new` and `update` alike.
- **`jig roadmap edit`** prints what it added, removed and changed (`roadmap_changes`), whatever roadmap it writes.
- **The next number** for a record or an idea counts those an earlier merge numbered and later work deleted.

Interpreted: the superseded-record keep reads the record's status in the tree before the change, and holds though the successor is itself superseded and gone, since `jig update` asks for every superseded record to go. The hubnode accepted it.
Interpreted: notes are ordered by `Date:`, then by when each reached trunk, then by the day's number. The spec says `Date:` then path, which let a job's name decide between two jobs' notes of one day. This replaces the "`Date:` then path or number" reading the hubnode accepted first; the hubnode accepted this one too.
Interpreted: a trunk push and a release are judged from the last release `jig release` made, known by the tag and commit it writes. A version tag made by hand judged nothing, so it hides nothing. The hubnode accepted it, with a deferred row for its cost.

What the spec names that today's code hadn't: `rules-metarepo.md` (M4 is in `rules-docs.md`), and the smoke sections `stubnode` and `pararepo_commands`. `roadmap-entries`, merged since, took the end messages and `send_ends` out. `roadmap_changes` had gone too and is written anew. The roadmap report's drop doesn't reproduce, as the spec's Givens say.

## Done-when evidence
The smoke cases below passed on 373287a5, the sync with `roadmap-entries`.
- Deleting superseded records on trunk: "meta M4: a trunk commit that only deletes superseded records, 0001's successor already gone, passes the hook, the push and the release, whose tag pushes": PASS.
- Deleting a record in force: "meta M4: deleting a record in force on trunk is refused by the hook, the push and the release, each naming M4 and the record": PASS.
- What a push is judged on: "meta: that commit on trunk doesn't refuse a push of a job's branch", "meta: a push of a tag made by hand on it is refused, a version's or not, on a commit titled as a release's too, and it lets neither trunk nor a second such tag through": PASS.
- The refusal's text: it names M4, the commit and the files changed; the cases above read those lines.
- Full, then partial: "close: handed off in full, then --partial: the merge keeps the spec", "close: and it reads in flight: … rig and jig next each name it in flight", and the same for two jobs in one day: PASS.
- Partial, then full: "close: handed off --partial, then in full: the merge closes the spec": PASS.
- A reused name: "close: a new spec named as a closed one, its id another, isn't finished", "close: a new spec named as one dropped after a partial note, its id another, isn't in flight", "close: jig rig lists each such spec as waiting, and the request one carries as waiting on it": PASS. The last fails on 49b74b8c's `jig.py`.
- Decisions headed `###`: "staging: a decisions file whose records are headed ###, change new or update, is refused naming the heading, and stays": PASS.
- The roadmap edit: "roadmap edit: an unchanged draft names no change and leaves the file's bytes", "roadmap edit: a draft dropping a No phase entry and a scope's hold names each removed, though another scope holds the second": PASS.
- Numbers: "numbers: a job's record replacing 0001, which a merge numbered, and deleting it is numbered 0002, and the merge commits", "numbers: so is an idea's …", "numbers: an idea opened and decided in one job keeps 03 …": PASS.
- `grep -n "landed and not n.partial" plugin/templates/jig/jig.py`: one line, in `full_notes`. The M4 keeps are listed once, in `needs_merge`.
- The pages: M4 in `docs/metarepos.md` and `rules-docs.md` says deletions count and names the keep; held by reading.
- The first tests, run on main's `jig.py` from before this job, failed for every symptom but the roadmap drop.
- `check.sh` through `jig queue` on 373287a5: exit 0.
- Smoke sections on 373287a5, 1069 PASS, 0 FAIL: close, rig, rig_batch, rig_speed, wave, next, waiting, entries, repo_waits, decide; metarepo, merge_after_sync, staging, staging_batches, roadmap, roadmap_edit, release, pararepo; items, family_items, family, supersede, decisions, ideas, ideas_meta, moves, move, update, help, svg, rules.
- Not run: the full suite, and `families`.
- Existing tests changed: `rig_speed` called readers this job removed, and now reads the same answers through `newest_notes`.

## Review
Round 1, review-work main...b1bb35c1: 3 blocking (two jobs' notes of one day ordered by job name; a dropped hold unnamed while another scope holds the entry; a spec in flight named by neither rig nor `jig next`), 4 should-fix, 2 optional; taken: 3 blocking, 4 should-fix (one in part), 2 optional; deferred: the rest of finding 7, taken after round 3.
Round 2, review-change b1bb35c1..c8e31ef0: 1 blocking (a hand-made tag on a commit titled `release <tag>` was its own starting point), 3 should-fix, 1 optional; taken: the blocking one, 2 should-fix, 1 optional; deferred: 1.
Round 3, review-change c8e31ef0..49b74b8c: 0 blocking, 1 should-fix, 1 optional; taken: 1 should-fix, after the round, with round 1's row for the same fault; deferred: 1. A review with nothing blocking ends the fixing; this one was taken on the owner's word, 2026-12-25: "fix the reused-name bug in bug-one-judge before it merges".
Round 4, review-change 49b74b8c..373287a5, that fix and the hand-resolved sync with `roadmap-entries`: 0 blocking, 0 should-fix, 1 optional; taken: 0; deferred: 1. It found nothing of either side lost or doubled, and both rows' removal justified.

## Fold-in
- [x] docs/commands.md — updated   (1 file)
- [x] docs/data.md — no change because it covers the data rules, which didn't change   (1 file)
- [x] docs/hooks.md — no change because it says the push hook checks what a metarepo pushes to trunk, which still holds   (1 file)
- [x] docs/interoperability.md — no change because it is the contract between jig's flavors, which none of these rules is part of   (1 file)
- [x] docs/jobs.md — no change because it says a merge removes the finished spec, without saying which note finishes it   (3 files)
- [x] docs/metarepos.md — updated   (1 file)
- [x] docs/records.md — no change because it says the merge gives a record the next number, which is now so in every case   (3 files)
- [x] docs/workflows.md — no change because it says nothing of a spec's state, M4 or a push   (2 files)

## Shared files changed
- `plugin/templates/jig/jig.py`, `tests/smoke.sh`, `CHANGELOG.md`: the spec's own change.
- `rules-docs.md` (M4), `rules-handoff.md` and `rules-roadmap.md` (a spec's state, what an edit names), `rules-workflow.md` (in flight and finished), `rules-jobs.md` (a waiting spec): shared by the hubnode, since each stated a rule this job changed.
- With `roadmap-entries`: `docs/commands.md`, `jig.py` and `rules-roadmap.md`, resolved by hand. `send_ends` is gone as on main, and the other lines carry both sides.

## Test by hand
In a repo with a spec, hand a job off in full, then again with `--partial`, and merge it. The spec stays in `.jig/project/specs/`, and `jig next` on trunk says it is in flight and names the `jig open` that takes up the rest.

## Left
Nothing on this job. The four deferred rows wait for the release's retro.
