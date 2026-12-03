---
staged: true
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-update-refuses-worktrees.md
source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it
status: staged
---
# bug-update-refuses-worktrees

Source: jig's hubnode session on Windows / 2026-12-02 / the owner asked for it (staged as feedback-jig-2026-12-02-update-refuses-leftover-worktrees.md): "Three old worktrees block jig's update check: `windows-native`, `windows-support` and `windows-test`. All are clean."

## Intent
A worktree stops `jig update` only when the update moves or removes files. An open job stops it
only when the update changes tracked files. The refusal says which of these is true.

## Why
1. Why did update refuse? `cmd_update` adds a line for every worktree before it plans anything, and refuses if
   there is any action at all.
2. Why is any action enough? The first fix for this narrowed the refusal to "there is something to apply". A
   stale hook counts as something to apply.
3. Why does the message say "behind"? Its words are fixed. They never look at the plan or the version.

## Givens
Each [seen] was run in a throwaway repo, or read in the code at e6796fa, unless the line says otherwise.

- [seen] On the reporting clone, the dry run exits 2, says "behind this jig's layout", and shows version 18 to
  18. It lists the three worktrees, three newer detached ones, and the one it runs in (`git worktree remove .`).
- [seen] All three are clean. `windows-native` and `windows-test` have 0 commits trunk lacks; `windows-support` has 6.
- [seen] A current repo with one stale hook and one clean worktree: the dry run and `--apply` both exit 2, and
  the hook stays stale. Nothing else is in the plan.
- [seen] The same refusal comes from a leftover gate checkout beside a worktree, from a git record whose folder is
  gone, and from a worktree jig never made.
- [seen] A current repo with a worktree and nothing to do says "up to date".
- [seen] `jig install-hooks` rewrites the stale hooks today, with the worktree still there.
- [seen] With the block removed in a test copy, the hooks-only update rewrites the hook, passes the check, and
  leaves the worktrees and their branches unchanged.
- [seen] With the block removed, an update that only replaces `jig.py` and a ruleset leaves both worktrees (one on
  a branch, one detached with a new file) working: `status`, `rules` and `check` run, a commit passes, and
  trunk merges in.
- [seen] With the block removed, the 0.17 to 0.19 move does break a worktree: its own `jig.py` says "no board".
  Merging trunk into it, or checking trunk out, fixes it, and no work is lost. So the block is right for a move.
- [seen] A trunk config with a higher version number and no moves doesn't break an older worktree.
- [seen] An open job blocks a hooks-only update in the same way, saying "update moves files their worktrees
  rely on" when none moves.
- [seen] Replacing tool files can break an open job: trunk's hook judges the job, and the newer `jig.py` no
  longer takes a `?-<slug>.md` record, which the older one told the job to write (the diff of the two copies).
- [seen] Two clones: a job merged in one and pulled in the other leaves its worktree in the second, and neither
  `status` nor `next` names it.
- [seen] The original update spec gives the reason for the block: worktrees then sat in `.jig/worktrees/`, inside
  the folder being renamed. They sit in `.git/jig/worktrees/` now.
- [assumed] The report's plan held only the six hooks. Its code is commit 924e854, which makes the same refusal, but
  its plan can't be rerun. The fix doesn't depend on it.

## One layer up
- The sibling with the same problem is the open-jobs refusal. It sits beside this one, and gives a reason that
  is often untrue. Fix both.
- The sibling without it is the "up to date" branch, which already ignores worktrees, because it looks at the
  plan first. That is the pattern to copy: plan, then decide what blocks that plan.
- `checker_first` (the first run from 0.17's layout) also refuses over worktrees. It stays: the next run moves
  every file, so refusing before the first commit is right.

## General?
Yes for the refusal and its message. The hubnode skill makes detached worktrees for ordinary work, and
people and other tools make their own. Every release replaces `jig.py`, so each of them blocks every update.
The rulesets ask for none of that.
No for the report's third part, `status` naming leftovers on a second machine. The rulesets describe one
hubnode that merges, and promise cleanup at its merge. It is out of scope below.

## Correction
A correction. Decide after the plan is known. The plan falls in one of three kinds:

| The plan | Open jobs | Worktrees |
|---|---|---|
| changes only this clone's git folder: hooks, gate scratch, `.git/aidev` | don't block | don't block |
| also changes or adds tracked files, all staying at their paths | block | don't block |
| moves or removes a file, or drops an old worktrees line from `.gitignore` | block | block |

- "Moves or removes a file" covers `plan["moves"]`, a moved board, retired, gone and family files, untracked folders
  that move, and each `STEPS` row that takes a file from its path: the docmap, the old roadmap, the review
  ledger and the records conversion. Mark those rows, so that a new row has to say which kind it is.
- A gate checkout with a tracked edit or a merge in progress is a worktree like the rest. When worktrees don't
  block, update leaves it alone and the plan says so. It never removes it.
- The first line of the refusal says what is true: that files move and these worktrees are in the way, or that
  files change and these jobs hold the old copy. It says "behind this jig's layout" only when the version is lower
  or the board is at an old path.
- The open-jobs line gives the same true reason in place of "update moves files their worktrees rely on".
- The branch that carries out approved findings with no other action keeps its refusals: it moves files.

## Done when
Smoke cases in throwaway repos, all passing:
- [ ] The report's symptom: current version, stale hooks only, a clean leftover worktree. The dry run exits 0
  with no refusal. `--apply` rewrites the hooks, and the worktree and its branch are unchanged.
- [ ] The same with an open job, with a record whose folder is gone, and with a worktree outside the repo.
- [ ] A clean leftover gate checkout beside a clean worktree: `--apply` removes the gate checkout and keeps the worktree.
- [ ] A plan that only replaces `jig.py`, with a worktree: `--apply` passes, and the worktree stays. With an open
  job, it refuses, naming the job, and says neither "moves" nor "behind".
- [ ] A gate checkout with a tracked edit, in a plan that moves nothing: `--apply` passes and leaves it there, named.
- [ ] A plan that moves files, with a worktree: the dry run and `--apply` exit 2 and name it. Every
  "update worktrees" case in `update_per_file` still passes.
- [ ] For each marked `STEPS` row alone, at the current version, a worktree still blocks it.
- [ ] No refusal says "behind" when the versions match and the board is at its path.
- [ ] The `update` section's cases for a worktree, for job J's own worktree and for a gate checkout with a tracked
  edit use a plan that replaces `jig.py` only. They move to a plan that moves a file, and keep what they assert.
- [ ] `plugin/skills/update/SKILL.md` says when each refusal applies, and that a gate checkout with an edit is left
  alone when nothing moves. `CHANGELOG.md` has a Fixed line.
- [ ] `python3 .jig/jig.py queue -- bash tests/smoke.sh update update_per_file` and the check pass.
- [ ] By hand, dry run only: on the clone that reported it, `update` prints no worktree refusal, with the three
  worktrees still there.

## Out of scope
- `status` naming leftover worktrees: too specific (General?). `git worktree list` and `git branch --merged` show
  them today, and after this fix a leftover is harmless until an update moves files, which names it.
- Removing any worktree or branch, the three reported ones included: the owner's call.
- The "commit or stash tracked changes first" refusal: it guards the stage, not worktrees.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_update`, `worktree_refusals`, `STEPS`)
- `plugin/skills/update/SKILL.md`
- `tests/smoke.sh` (`update`, `update_per_file`)
- `CHANGELOG.md`

## Alternatives considered
- Drop the worktree refusal altogether: rejected because a move leaves a worktree's own jig with no board, and an
  old worktrees folder would surface as untracked. This reason is [seen] for the board, and [seen] in the code
  for the folder.
- Use one rule for jobs and worktrees (block only on a move, as the report has it): rejected because replacing the
  rules under an open job can refuse what it already wrote. This reason is [seen].
- Refuse only when the version is lower: rejected because the records and roadmap conversions run at the current
  version, in the second run. This reason is [seen] in the code.
- Skip only worktrees that are merged and clean: rejected because a detached one for a role, or one jig never
  made, would still block a hook rewrite. This reason is [seen].
- Remove merged, clean worktrees after a pull: rejected because it deletes ignored files nobody asked to lose.
  This reason is [seen] in `clean_up_job`.
- Tell people to run `jig install-hooks`: rejected as the fix because it covers only stale hooks. It is the
  workaround until this ships. This reason is [seen].

## Decisions
- The owner, 2026-12-03: "build the two rig fixes as one job, then the update fix as its own".
- The owner, 2026-12-02, on `status` naming leftover worktrees: "leave out the leftover list".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
