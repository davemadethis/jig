# `jig gate` judges its scratch merge of a `propose/` job as that branch

Source: a repo on jig, 2026-12-08 (staged as feedback-2026-12-08-move-in-drops-no-phase-and-holds.md): The rule gives two ways to merge `propose/<repo>-move-in`: "in a job opened on it (`jig open <job> --branch propose/<repo>-move-in`), or on its trunk on the owner's yes". The job route fails at the gate: "R5 the roadmap is the owner's: .jig/project/roadmap.json is edited on main only, or on a propose/ branch `jig propose` opened that isn't merged yet"

## Why
1. Q: Why does `jig gate` refuse R5? A: It merges trunk into a detached checkout of the noted commit. The hooks judge that merge with no branch name, so R5's `propose/` exception can't apply.
2. Q: Why does the exception need a branch name? A: `check_rules` reads it from `git branch --show-current` alone. R6 and P2 already read a detached checkout off trunk as its job's commit. R5 doesn't. Root.
3. Q: Why did it ship? A: Every smoke case of a job on a `propose/` branch stands in for the gate with the `gated` helper, so `jig gate` never merged trunk into one.

## Givens
- [seen] The report's `jig_version` (`72ef03a5e345`) is not a `jig.py` blob in this repo's history. The report says 0.20.0. `git diff v0.20.0 HEAD -- plugin/templates/jig/jig.py plugin/templates/jig/process/rules/` is empty, so trunk (8ec1baf) runs 0.20.0's code. Not already fixed.
- [seen] `cmd_gate` runs `git worktree add --detach <scratch> <commit>`, then `merge_trunk`, which runs `git merge --no-edit <trunk>` there. When a hook refuses, it runs `git commit --no-edit` with `check=True`, and the gate dies with the hook's output.
- [seen] R5 in `check_rules`: `f in guarded and branch != trunk and not (f == ROADMAP and meta is not None and proposed_branch(branch, trunk))`, with `branch = git("branch", "--show-current")`. `proposed_branch` is false for any name not starting `propose/`, the empty name included.
- [seen] During the scratch merge, `base()` returns trunk: `AUTO_MERGE` in pre-merge-commit, and `MERGE_HEAD` (trunk) in pre-commit. So the changed paths are the branch's whole change against trunk, `.jig/project/roadmap.json` included.
- [seen] Two more readers ask the same question by the branch name alone. One is the glossary-owners line after R5 (`branch == trunk or proposed_branch(branch, trunk)`). The other is `roadmap_rules`' proposal checks (`proposed_branch(branch, trunk) and ROADMAP in paths`). In the scratch both are skipped, not refused.
- [seen] R6 in `check_rules` reads "a detached HEAD off trunk" as "the gate's scratch checkout of a job's commit", the job whose branch holds HEAD. `job_of_change` does the same for P2 ("the gate's scratch checkout is the job's commit, detached, with trunk merged into it").
- [seen] Reproduced in a throwaway metarepo M and pararepo pd, with `JIG_CONFIG`, `XDG_CONFIG_HOME` and `XDG_STATE_HOME` set on every jig and git command and hooks on. The steps: `jig move-in --product Delta --apply` in pd. In M, `jig open mj --branch propose/pd-move-in` committed on trunk, putting trunk one commit past the branch. In the job, `jig reviewed`, `jig handoff`, the note committed. Then `jig gate mj` exits 2, printing the report's R5 line twice: from pre-merge-commit, then from `git commit --no-edit`. The scratch checkout is removed.
- [seen] The report's `[assumed]` given, run in the same repos: after move-in step 2, pd's `jig roadmap --edit` adds scope `z` on `propose/pd-roadmap-<date>`. M opens job `mr` on it, the job is reviewed and handed off, and `jig gate mr` fails with the same R5 line, exit 2.
- [seen] The report's "the job can never be gated" doesn't hold. The note commits on the branch, where the exception applies. If the job runs `jig sync` and hands off again, with nothing new on trunk before the gate, `git merge` is a no-op, no hook runs, and `jig gate mj` exits 0. `jig checked`, `jig mark mj gated` and `jig merge mj` then land Delta alpha on M's trunk. So the gate fails whenever trunk holds a commit the noted commit lacks. `jig open`'s own trunk commit guarantees that unless the job syncs after it.
- [seen] The branch-named judgement of the same merge passes. `jig sync` in mj's worktree merged the same trunk into `propose/pd-move-in`: "merged main; nothing to resolve".
- [seen] The trunk route works. `git merge --no-ff propose/pd-roadmap-<date>` on M's trunk, with a review recorded on the branch, makes the merge, and M's roadmap holds `Delta alpha/z`.
- [assumed] From the report: M5 refuses that trunk merge without a recorded review. Not run, and the fix doesn't depend on it.
- [seen] `tests/smoke.sh`: the jobs on `propose/` branches in `pararepo_commands`, `entry_globs` and `movein` all reach `jig merge` through `gated`, "standing in for the gate, the complete check and `jig mark`".
- [seen] `rules-roadmap.md`, Moving in, gives the job route. It refuses "a job merging it from another branch" (R5). So for a roadmap proposal, a job opened on the `propose/` branch itself is the only job route. Edits merges every pararepo roadmap change "at the next sync the owner calls".
- [seen] `git worktree add <dir> <job's branch>` while the job's worktree holds it: "fatal: … is already used by worktree".

## One layer up
- The sibling merge, `jig sync` of trunk into the job's branch, is the same merge and passes. The one structural difference is the detached HEAD.
- `jig merge` on trunk passes: `branch == trunk`. The gate's scratch is the only checkout that merges a `propose/` branch's roadmap change while named neither trunk nor the branch.
- R6 and P2 already solved this shape. They find the job whose branch holds a detached HEAD off trunk (`job_of_change`, R6's loop) and judge the scratch as that job's. R5's `propose/` exception, the glossary-owners line and `roadmap_rules`' proposal checks never got that reading.
- Any `propose/` job that changes the roadmap meets this: a move-in, and every pararepo roadmap edit taken in as a job. A `propose/` job that changes only pages or the glossary isn't guarded by R5 and gates today.

## General?
Picture any metarepo whose pararepo has moved in. Every roadmap change the pararepo makes reaches the metarepo as a `propose/<repo>-roadmap-<date>` branch. The only job route for one is a job opened on that branch, and `jig open`'s own commit puts trunk past it. So a metarepo following the rules as written, with no mistakes, can't gate its first roadmap proposal. It works only by syncing and gating before anything else lands, or by leaving the job route. Fixing it is a general improvement, not one repo's stricter need.

## Correction
A correction. `check_rules` asks whether a change is on a `propose/` branch through one reading. That reading is the current branch, or for a detached HEAD off trunk, the branch of the one job `job_of_change` finds. R5's roadmap exception, the glossary-owners line and `roadmap_rules`' proposal checks all use it. The gate's scratch merge is then judged as `jig sync` judges the same merge into the same branch, which passes [seen]. Every other rule keeps the empty name: R2 would refuse the scratch as outside the job's worktree. This changes the reading that produced the refusal, so it is no workaround. Until it lands, the stopgap is the trunk merge, or `jig sync` and a new handoff right before the gate.

## Intent
`jig gate` gates a metarepo job opened on a pararepo's `propose/` branch that changes the roadmap, a move-in or a roadmap edit, with trunk moved past it. The gate's merge is judged as the job's branch, and R5 keeps refusing every other branch's roadmap change.

## Done when
- [ ] (the fix fires) Smoke, in `movein`: before its `gated` stand-in, `jig gate mj` runs on M's job on `propose/pd-move-in`, with trunk one commit past the noted commit (the job's open). Afterwards `.git/jig/worktrees/gate-mj`'s HEAD is a merge whose second parent is main's tip: the hooks judged the scratch merge and passed it. The case fails with main's jig.py (8ec1baf): the gate exits non-zero and the checkout is gone.
- [ ] (the symptom gone) The same case: `jig gate mj` exits 0, prints the complete check to run in the scratch, and no line of its output contains `R5`. The job then merges as it does today.
- [ ] (the report's `[assumed]` given) Smoke, in `roadmap_edit`: the metarepo opens a job on pa's `propose/pa-roadmap-<date>` branch. The job is reviewed and handed off, and trunk moves past it. `jig gate` exits 0 with no `R5` line. The case fails with main's jig.py.
- [ ] (R5 still holds) Smoke, in `roadmap_edit`: two jobs' roadmap changes, committed with the hooks off, are each refused at `jig gate` with output naming R5. One is a job on an ordinary branch. The other is a job on a hand-made `propose/` branch with no `jig propose` opening.
- [ ] `plugin/templates/jig/process/rules/rules-roadmap.md` (Roadmap, R5) says the gate's scratch checkout of a job opened on such a `propose/` branch is judged as that branch, as R6 reads it. `docs/jobs.md`'s R5 line names the `propose/` exception beside `pin`.
- [ ] `CHANGELOG.md` has a Fixed line under `## Unreleased`: `jig gate` gates a metarepo job opened on a pararepo's `propose/` branch that changes the roadmap.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, and so do the smoke sections `movein`, `roadmap_edit`, `family`, `pararepo`, `pararepo_commands`, `entry_globs`, `metarepo`, `r6_takes` and `rules`.

## Out of scope
- The report's faults 1 and 3, move-in dropping No phase entries and holds, and resolve forwarding a held doc back: `item-ids.md` takes them.
- The rule's trunk route. M5 already asks for a recorded review there, so `rules-roadmap.md`'s sentence stands as it is.
- The `gated` stand-ins on `propose/` jobs that change no roadmap (`pararepo_commands`, `entry_globs`). R5 never guards them, and they keep testing what they test.
- `docs/metarepos.md`. It says nothing about how a proposal's merge is judged, so it stays current.
- `marketing/FEATURES.md`. A fix adds no feature row.

## Touches
- `plugin/templates/jig/jig.py`: `check_rules` (R5's roadmap exception, the glossary-owners line), `roadmap_rules` (its proposal checks), and the reading of a detached checkout's job shared with `job_of_change`
- `plugin/templates/jig/process/rules/rules-roadmap.md` (Roadmap, R5)
- `tests/smoke.sh`: the `movein` and `roadmap_edit` sections
- `docs/jobs.md` (the R5 line)
- `CHANGELOG.md`

## Alternatives considered
- Drop the job route from the rules and leave the trunk merge — rejected because for a roadmap proposal a job on the `propose/` branch is the only job route, and a trunk merge skips the gate where a job's complete check runs — reason is [seen: rules-roadmap.md, Moving in refuses a job merging it from another branch; cmd_gate sets up the check].
- Check the scratch out on the job's branch instead of detached — rejected because git refuses a branch another worktree holds, and the job's worktree holds it. Any other name is a branch on no job (R2) — reason is [seen: the repro's `git worktree add`].
- Skip the hooks for the gate's scratch merge — rejected because R6 and P2 judge that merge on purpose ("the gate checks the merge a sync makes"), and skipping would drop them for every job — reason is [seen: cmd_gate's comment, R6 in check_rules, job_of_change].
- Have `cmd_gate` name the branch to the hook in an environment variable — rejected because the hooks judge by what git holds, as R6 and P2 read the scratch. A variable is a claim the hook can't check, and one any caller could set — reason is [assumed].
- Sync and hand off again right before every gate — rejected as the fix because it holds only while nothing lands on trunk between that handoff and the gate. It stays the stopgap until the fix lands — reason is [seen: the repro].

## Decisions
- Interpreted: the scratch is judged as the job's branch only where a rule asks whether the change is on a `propose/` branch. R1, R2 and the rest keep the empty name, since R2 would refuse the scratch as outside the job's worktree.
- Interpreted: the job is the one `job_of_change` finds, the branch tip, else the one branch whose first-parent line holds HEAD. With none, or more than one, there is no branch and R5 refuses as it does today.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
