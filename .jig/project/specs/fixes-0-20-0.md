# fixes-0-20-0

Source: the owner, 2026-12-05, in jig's hubnode session, on the six optional findings stubnode and designers-and-sketchers deferred: "1. fix it", "2. jig should close branches after merging, no need to let 'em linger, is there?", "4. fix it", "6. fix, should flag that there's two designers and one should become a sketcher". Items 3 and 5 asked for a recommendation; the owner took both: "Yes, open it" (3: the hubnode fetches the scope's branch and makes the check's worktree itself, as for a batch; 5: the suffix moves to the subject line).

## Intent
Before 0.20.0 is cut, close the six findings: a merged job leaves no branch or worktree behind on either machine, a hand-resolved sync reads as work to review, two designers on one folder are flagged with the way out, and the stubnode's privacy and check paths are proven and written down.

## Done when
**Branches close after a merge** (stubnode round 1, optional 2).
- [ ] `jig merge` of a job whose branch is on trunk's remote deletes it there, in the same run that removes the local branch. A deletion that fails is named, with the command to run, and the merge still stands (smoke).
- [ ] The pre-push hook lets the hubnode delete a merged job's branch on the remote, and still refuses any other push to a stubnode's job or message branch (smoke).
- [ ] On the stubnode, the next `jig take`, `jig watch --once` or session start removes the worktree and local branch of a scope job no longer on the board, when the worktree is clean. Otherwise it names what is left, as `clean_up_job` does (smoke).

**A hand-resolved sync is work** (stubnode round 2, optional 2).
- [ ] `jig next` on a scope's job whose current part is only a sync merge the stubnode resolved by hand names review-change. A sync git resolved by itself still names `jig take`'s step (smoke, both). A plain job's `next` reads the same commit the same way.

**The merge message** (stubnode round 5, optional 1).
- [ ] On a merge of a branch already in trunk, ": already in <trunk>, entry deleted" ends the subject line, and each done-elsewhere line stays as it is (smoke).

**Two designers on one folder** (designers-and-sketchers round 1, optional 3).
- [ ] Starting either designer whose pointer shares its folder with another names both designers and the folder. It says one should become the other's sketcher (`jig sketcher <repo> [--product <p>] --name <slug>`), or take a folder of its own (`--folder`) (smoke).
- [ ] `jig repos` flags each such pair on the designer lines it prints (smoke).
- [ ] `jig designer <repo> [--product <p>] --drop` removes that designer's pointer and leaves its folder and files as they were; with one of a pair dropped, the other starts (smoke).

**The stubnode's privacy case** (stubnode round 1, optional 1).
- [ ] A node message whose text holds the owner's email, sent to a public remote, is refused at `jig send`'s push, and nothing is sent. This is the case `sec_stubnode` lacks today (smoke).

**A check on a scope's branch** (stubnode round 2, optional 1).
- [ ] `/jig:hubnode` (Two machines) says that for a check asked of it on a scope's commit, the hubnode fetches the scope's branch and makes the detached worktree itself, as for a batch check, and `/jig:checker` names that checkout beside a gate's and a trunk worktree.

**The folders guard** (the 0.20.0 batch check).
- [ ] `cmd_send`'s git calls pass the folders guard (smoke `folders`).

**Every part.**
- [ ] `docs/commands.md`, `docs/hooks.md` and `docs/workflows.md` say what changed. `CHANGELOG.md` has a line under Unreleased for the branch cleanup and the designer flag.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the smoke sections `stubnode`, `designer`, `privacy`, `folders` and any other touched section pass while building.

## Out of scope
- Message branches (the nodes' inbox branches): they live as long as the nodes do.
- Converting a second designer into a sketcher automatically: the owner picks which one, so jig flags and names the commands.

## Touches
- `plugin/templates/jig/jig.py`: `cmd_merge`, `clean_up_job`, the pre-push node checks, `scope_step` and `review_step`, `cmd_take`, `cmd_watch`, `cmd_designer`, `cmd_sketcher`, `cmd_repos`
- `plugin/scripts/session-start.sh`
- `plugin/skills/hubnode/SKILL.md`, `plugin/skills/checker/SKILL.md`
- `tests/smoke.sh`: sections `stubnode`, `designer`, `privacy`
- `docs/commands.md`, `docs/hooks.md`, `docs/workflows.md`, `CHANGELOG.md`

## Alternatives considered
- Leave the scope's branch on the remote for history — rejected because the merge commit holds every commit of it, and nothing reads a merged scope's branch again [seen: the round-1 review's reading of `clean_up_job`].
- Have the stubnode delete the remote branch itself — rejected because its pre-push refuses deletions, and only the hubnode knows the merge landed [seen: `sec_stubnode`'s pre-push case].
- Treat every sync merge as work — rejected because a sync git resolved alone changes nothing the job wrote, and `jig merge` doesn't count it [seen: hubnode skill, Merging].

## Decisions
- The remote deletion is part of the merge, which already has the owner's word; it pushes no commit.
- S1: a hand-finished merge's remote branch is deleted by the hubnode's next push of trunk, through the same deletion step.
- Interpreted: the sketcher way out needs a pointer removed, so `jig designer --drop` removes one; the folder stays.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
