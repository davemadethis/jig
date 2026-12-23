---
id: 01MAHJP7J5ZHRKKSBVDB7MF62A
kind: spec
target: this
change: new
destination: .jig/project/specs/update-with-open-jobs.md
source: feedback, a repo on jig, 2026-12-21
joined-from: 01MAHHGT0CDD40XCA4NDGQRD45
---

# update-with-open-jobs: update refreshes jig's files while jobs are open

Source: a repo on jig, 2026-12-21: "jig update refuses a gated job that can only pass its gate after the update".

## Why
1. Why did the update stop? `cmd_update` refuses whenever `.jig/project/jobs.json` names a job, and `worktree_refusals` refuses each job's worktree.
2. Why refuse an open job? It was written when update moved files that worktrees held ("update moves files their worktrees rely on").
3. Why does it still refuse? trim cut those moves but kept the refusal, rewording it to "update rewrites the checker and rulesets their worktrees run". A job meets trunk's checker anyway.

## Givens
- `[seen]` At b2077093, in a throwaway repo with one open job and its worktree, the dry run refuses on two lines: `jobs are open: live … update rewrites the checker and rulesets their worktrees run` and `worktree .git/jig/worktrees/live: git worktree remove …`. It exits 2. The plan writes only `.jig/jig.py`.
- `[seen]` The refusal was born in a98e8128 with the reason "update moves files their worktrees rely on". trim's a9e1f232 cut update's moves and rewrote the reason. No spec, decision or feature row records the owner's words on it.
- `[seen]` Update's plan now holds only these: jig's own files (`jig.py`, the rulesets, the templates, and removing the gone ones), the hooks, jig's scratch checkouts, and the page moves the owner approved in the config's `findings` (`approved_moves`, carried out by `carry_out`). The approved moves are the only paths it renames.
- `[seen]` Every hook runs trunk's committed copy: `git show {trunk}:.jig/jig.py`, "so a branch cannot weaken its own rules" (`HOOK`, `jig.py:1478`). A job's commits are already judged by trunk's jig, whatever its worktree holds.
- `[seen]` In a throwaway repo with an open job, a trunk commit that changes `.jig/jig.py` is accepted. That commit is what `update --apply` plus its commit leave. Then:
  - the job's next commit runs under trunk's newer hook and is accepted;
  - `jig sync` says "merged main; nothing to resolve";
  - the worktree's `.jig/jig.py` then matches trunk's.
- `[seen]` `jig gate` merges trunk into its scratch checkout "the way `jig sync` merges it" before it checks. A gate after an update judges the job under the new jig, which is the reporter's case.
- `[seen]` `jig merge` refuses only when the job's commit moved since the gate, not when trunk moved. A job gated under the old jig merges as it would after any other job's merge. Two things catch that combined result: the check on trunk that `update --apply` runs (`CHECK`) and the batch's one trunk check.
- `[seen]` `approved_moves` already has a `held` list: "the approved moves held back, each with why". A metarepo already leaves its moves to a job (`jobs_moves`).
- `[seen]` The reporter's route worked: close the job, remove its clean worktree, update, then reopen it with the same arguments. The reviews survived, keyed by commit in `.git/jig/reviewed.log`.
- `[assumed]` Between the update and the job's `jig sync`, commands typed in the worktree (`jig next`, `jig handoff`) run the branch's older copy while its hooks run trunk's newer one. The board format can't differ, because update refuses unless the config is at this jig's `STAMP`. Command output can differ: an older `jig handoff` may write a note the newer hook refuses. The remedy is the one update will print, `jig sync`. This is a risk, not a fact. The fix doesn't depend on it, since the job syncs before its gate anyway.

## One layer up
- Sibling path: a job already lives under trunk's jig through its hooks, its gate's merge of trunk and `jig sync`. The update refusal is the one place that treats a newer trunk jig as a hazard to open jobs.
- What differs: the refusal predates the hooks running trunk's copy and outlived the moves it guarded.
- Existing pattern: an approved move that can't go now is held, with its reason (`held`). A metarepo's moves wait for a job. Holding moves while a job is open reuses that pattern.

## Correction
Scope the refusal to what update still does that can reach an open job: the approved page moves.
- `cmd_update` drops the `jobs are open` refusal.
- While `jobs.json` names an open job, each approved move is held, its reason saying it waits until no job is open. The refresh of jig's own files, the hooks and the scratch cleanup goes ahead.
- The plan lists each open job once, saying it meets this jig from its next commit and is brought up to date with `jig sync`.
- `worktree_refusals` no longer refuses a worktree that is there and has an open job's branch checked out. A gone or moved record is still reported, and so is any worktree that is no job's.

This is a correction, not a workaround: it changes the rule that produced the deadlock, so every repo and every release is fixed, not this one update.

## Done when
- [ ] In a throwaway repo with one open job and its worktree, and jig's files behind, `update` exits 0 with a plan. `update --apply` writes jig's files and leaves `jobs.json` and the job's worktree as they were. The plan names the open job with `jig sync`.
- [ ] In that repo, the job's next `jig sync` merges cleanly, and its worktree's `.jig/jig.py` then matches trunk's.
- [ ] With the job open and an approved page move recorded in `findings`, `update --apply` doesn't move the page. The plan lists the move as held because a job is open. With no job open, the same move is carried out (the existing case).
- [ ] A worktree that is no open job's still refuses, and its refusal says what it is and how to clean it up (the owner, 2026-12-23):
  - each such worktree's line names its path, its branch or detached commit, whether that commit is on trunk, how many commits it holds that trunk doesn't, and its uncommitted files (none, or the count and the first few);
  - it names the one command that removes it (`git worktree remove`, `repair` then `remove`, or `prune`), or says to keep it because it holds work trunk doesn't, naming that work;
  - `plugin/skills/update/SKILL.md` puts each proposal to the owner and runs it only on their yes;
  - smoke, `update`: a stray clean worktree, one with an uncommitted file and one with an unmerged commit each print what they are and the matching proposal.
- [ ] The report's symptom: a job that can pass its gate only under the new jig no longer blocks the update. The update applies with the job open, and the job's `jig gate` then runs under the new jig.
- [ ] `plugin/skills/update/SKILL.md`'s refusal paragraph no longer tells the owner to merge or delete open jobs. The smoke's `jobs are open: live` case becomes the first Done when item.

## Out of scope
- Printing `jig open` arguments to reopen a job. With no open-job refusal there is nothing to reopen. The report proposed it for the refusal that remains, and this spec removes that refusal.
- Holding only the moves whose paths an open job owns or touches. Matching globs against moves is clever matching, and holding every move while a job is open is the simple list.

## Touches
- `plugin/templates/jig/jig.py`: `cmd_update` (the `open_jobs` refusal and the plan's job lines), `approved_moves` or its caller (held while a job is open), `worktree_refusals` (an open job's worktree; what a stray one is and its cleanup).
- `tests/smoke.sh`: the update section's open-job case and one held-move case.
- `plugin/skills/update/SKILL.md`: the refusal paragraph.
- `marketing/FEATURES.md`: the row for update with open jobs, added before the feature.

## Alternatives considered
- Keep the refusal and print the reopen arguments, as the report offers for the cases that still refuse. Rejected: the owner still closes and reopens every job for an update that touches nothing of theirs. This reason is [seen] in the report's route.
- Move the check after the plan and refuse only when the plan touches a path an open job holds. Rejected: the only such paths are the approved moves, and holding them does the same job without a refusal. This reason is [seen] in `cmd_update`'s plan.
- Mark gated jobs back to ready when update applies, so they gate again under the new jig. Rejected: merge already accepts a gated job after trunk moved for any other reason, and the trunk check covers the result. This reason is [seen] in `cmd_merge`.

## Decisions
- The owner, 2026-12-23: "let update run with jobs open, each job meeting the new jig at its next commit; and hold every approved move while a job is open; and keep refusing a worktree that is no job's; and merge a job gated under the old jig without regating". On the worktree: "it shouldn't just refuse it but figure out what it is and how to clean it up and remove it, perhaps putting that proposal to the owner for their word".
- An open job meets a newer jig from its next commit. That is the hooks' own rule ("so a branch cannot weaken its own rules"), and update no longer guards against it.

## Roles
