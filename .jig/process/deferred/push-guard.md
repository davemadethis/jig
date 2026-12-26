# Deferred: push-guard

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | In a linked worktree of a submodule or a `--separate-git-dir` repo, the refusal names the shared git folder's parent as the trunk checkout, not the real one | plugin/templates/jig/jig.py:451 | The push is still refused, and every command that uses `main_root()` has the same limit in such a repo [seen] |
| 1 | optional | The command the refusal names drops flags such as `--force`, so it can fail as a non-fast-forward in the trunk checkout | plugin/templates/jig/jig.py:1847 | git gives the hook the refs, not the flags [seen] |
| 2 | optional | `is_main_worktree(root)` no longer uses `root`: a later caller passing another checkout's root would get the current folder's answer | plugin/templates/jig/jig.py:465 | Every caller passes the current checkout's own root; dropping the parameter touches its other callers for no change in behavior [seen] |
| 2 | optional | A push run in a worktree's folder with `GIT_DIR` set to the main checkout's `.git` is allowed | plugin/templates/jig/jig.py:469 | git treats it as the trunk checkout's own push, the same as `git -C <trunk> push`, which the spec's Out of scope covers; the reviewer recommends no change [seen] |
