# Handoff: update-with-open-jobs

Commit: 9323b2cc90c03144912ac76f67fdd19af463a6b0
Date: 2026-12-23
Spec: .jig/project/specs/update-with-open-jobs.md
Id: 01MAHJP7J5ZHRKKSBVDB7MF62A
Deferred: .jig/process/deferred/update-with-open-jobs.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
`jig update` runs while jobs are open. The `jobs are open` refusal is gone. The plan lists each open job once: it meets the new jig from its next commit (the hooks run trunk's copy), and `jig sync` in its worktree brings it up to date. While any job is open, every move approved in `findings` is held, its line naming the open jobs.
A worktree that is no open job's is still refused, and `stray_worktree` says what it is: its branch or detached commit, whether that is on trunk, the commits trunk lacks, its uncommitted, untracked and ignored files. It makes one proposal: remove, only when every read succeeded and found nothing; keep, naming the work or the read that failed; or repair alone, for one git can't read or one that moved with the repo folder (also found elsewhere in the working tree). A record whose gitdir can't be read is named, with no prune. The update skill's refusal paragraph says the same and puts each proposal to the owner.

## Done-when evidence
- Open job with jig behind: `bash tests/smoke.sh update` → `PASS  update: with an open job and its worktree, the dry run exits 0 and names the job with jig sync` and `PASS  update: --apply with the job open writes jig's files and leaves jobs.json and the job's worktree as they were`.
- The job's next sync: `PASS  update: trunk's commit of the update is accepted with the job open` and `PASS  update: the job's next jig sync merges cleanly, and its .jig/jig.py then matches trunk's`.
- Approved move held while a job is open: `bash tests/smoke.sh findings` → `PASS  findings: with a job open, update --apply leaves the approved move undone and lists it held, naming the job`; with no job open, `PASS  findings: update --apply carries out the approved move, moves b's other entry with it, leaves the deferred one`.
- A worktree that is no open job's: `PASS  update: a stray clean worktree is detached on main, uncommitted none, and proposes git worktree remove`, `PASS  update: a stray worktree with an uncommitted file names it and says to keep it`, `PASS  update: a stray worktree with an unmerged commit names its branch and the commit, and says to keep it`, plus the ignored-file, `status.showUntrackedFiles no`, failed on-trunk read, unreadable record, moved open job, outside worktree after a move and `wt/inner` cases, all PASS. `plugin/skills/update/SKILL.md` puts each proposal to the owner, run only on their yes.
- The report's symptom, that the job's `jig gate` then runs under the new jig: no gate test. The spec's [seen] Given says `jig gate` merges trunk into its scratch checkout the way `jig sync` merges it, and the smoke case above shows that clean sync leaves the job's `.jig/jig.py` matching trunk's. `cmd_gate` is unchanged.
- The skill's refusal paragraph no longer tells the owner to merge or delete open jobs; the smoke's `jobs are open: live` case is now the first item's open-job case.
- Sections run: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc 0 (also after the last `jig sync`); `python3 .jig/jig.py queue -- bash tests/smoke.sh update findings spaces` → 57 PASS, 0 FAIL, exit 0, at 660a48d6.

## Review
Round 1, review-work bb02c129..ac4c36cf: 1 blocking (a moved worktree got repair then remove, even an open job's) taken; taken: 1 should-fix (ignored files), 1 optional (docstring and dead `claimed`); 2 needed no change (gate evidence, FEATURES row); deferred: 1 (no MERGE_HEAD check).
Round 2, review-change ac4c36cf..3bf6cf71: 1 blocking (a worktree git can't read got an empty account and remove) taken, as the rule that a failed read never counts as none, swept through `stray_worktree` and `worktree_refusals`; taken: 1 should-fix (`--untracked-files=all`), 1 optional (a worktree elsewhere in the tree that moved gets repair, not prune); deferred: 0.
Round 3, review-change 3bf6cf71..660a48d6: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 5 (permission error read as gone, case-insensitive compare, empty gitdir, unguarded read in `moved_within`, skill completeness).

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because its `update` rows say what update does and remain true; none states the open-job refusal or the worktree lines   (2 files)
- [x] docs/data.md — no change because it says nothing about update with open jobs or worktrees   (1 file)
- [x] docs/hooks.md — no change because the hooks still run trunk's copy, which is the rule this job relies on, and the page already says so   (1 file)
- [x] docs/jobs.md — no change because it states no update refusal for open jobs or their worktrees   (1 file)
- [x] docs/metarepos.md — no change because a metarepo's approved moves still go to a job, unchanged   (1 file)
- [x] docs/records.md — no change because its update sentences (what the dry run lists, the moves asked once) remain true; the held moves are update's output, not the findings record's form   (1 file)
- [x] docs/workflows.md — no change because update stays an entry point of the Survey workflow, unchanged   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: `cmd_update`, `stray_worktree` (new), `worktree_refusals`, as the spec's Touches names.
- `tests/smoke.sh`: the update section's open-job and stray-worktree cases, one held-move case in the findings section, and the spaces section's paste of the moved-worktree repair.
- `CHANGELOG.md`: one line under Unreleased, Changed.
- `plugin/skills/update/SKILL.md`: the refusal paragraph only.

## Test by hand
In a repo with an open job, run `/jig:update` with jig behind: the plan should list the job with `jig sync`, `--apply` should leave its worktree alone, and a stray worktree's line should say what it holds before you say yes to removing it.

## Left
Nothing on this job. The FEATURES row for `marketing/FEATURES.md` (trunk only) is in the worker's report for the hubnode to add.
