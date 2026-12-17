---
id: 01MA26XHW5T1HXE4G4W4HC8C3K
target: jig
kind: feature-request
change: new
destination: .jig/project/specs/worktree-lifecycle.md
source: jig's hubnode session / 2026-12-14
---

# Every worktree jig uses is made by a jig command, and the command that records its work removes it

The owner, 2026-12-14: "why is it possible to skip the last step? if it were not possible, the problem wouldn't be there, that would be ideal. also if archiving required removing the worktree (and checking that its safe to remove) then that would've resolved it also, but it wouldn't have been the ideal solution."

The owner, 2026-12-14, on the proposal below: "Yes, stage it".

## What happened

On 2026-12-14, jig's trunk held 9 worktrees no job owned: 6 detached worktrees for drafters, an investigator and a fix plan, and 3 review checkouts. The hubnode makes these by hand (`git worktree add --detach`). Its skill then says to read the result, commit it on trunk and remove the worktree. Nothing records the worktree, and nothing refuses while it is still there, so the removal was skipped every time and nobody noticed. `jig status` lists jobs only. Archiving the sessions left the folders, since the host removes only worktrees it made itself. The leftovers held uncommitted drafts that had already landed, so removing them took `--force` and a check of each file against trunk.

Gate checkouts and job worktrees never piled up, because jig already ties their removal to the recording step: `jig mark gated` removes the gate's checkout, and `jig merge` removes the job's worktree.

## The request

One rule for every worktree: a jig command makes it, and the command that records what was done in it removes it. Finishing the step and keeping the worktree is not possible.

- **Review checkouts.** A jig command makes the detached checkout at the commit under review. `jig reviewed` records the review and removes it, as `jig mark gated` does for a gate.
- **Batch and release checks.** Same: made by jig, removed by `jig checked`.
- **Roles that commit nothing** (a drafter from files, an investigator, `/jig:fix`'s plan, the coordinator in coordinator-subnode): run as jobs, so their output is committed on a branch and `jig merge` lands it and removes the worktree. This reuses the existing path and replaces the hubnode's hand copy onto trunk.
- **Safety.** The removing command refuses when the worktree holds anything not landed, and names it. Nothing removes a worktree with `--force` blind.
- **Visibility.** A worktree under jig's folder that no job, gate, review or check owns is listed by `jig status`, with what is uncommitted in it.

Not the fix: requiring removal when a host archives a session. That ties jig to one host's feature and leaves the window between landing and archiving open.

## Likely touches

`jig.py` (review, check and job commands, `jig status`), the hubnode, drafter, investigator, reviewer, checker and fix skills, `rules-jobs.md`, `rules-workflow.md`, `docs/commands.md`, `docs/workflows.md`, and the specs worker-chain, handoff-review-flow and coordinator-subnode, which change the same steps.
