# Deferred: update-with-open-jobs

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | 5: `stray_worktree` doesn't check `MERGE_HEAD`, where `checkout_problem` does | plugin/templates/jig/jig.py `stray_worktree` | A conflicted merge already shows in `git status`, so only a merge in progress with a clean tree goes unnamed, and that is rare [assumed] |
