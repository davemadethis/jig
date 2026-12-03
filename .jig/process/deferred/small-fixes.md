# Deferred: small-fixes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The gate's and update's printed `git worktree remove` aren't pasted in smoke | `remove_gate_scratch`, `cmd_gate`, `cmd_update` in `plugin/templates/jig/jig.py` | The path they print is inside the repo, in a folder jig names, so a space in the repo's folder isn't in it [seen] |
| 1 | optional | The `worktree add` that `jig propose --buffer` prints isn't pasted in smoke | `cmd_propose` in `plugin/templates/jig/jig.py` | It quotes the path and branch just as the `jig propose` and `jig sync` ones smoke pastes [seen] |
