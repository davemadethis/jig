# Deferred: bug-reserve-order

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | A merge stopped by a failing `derive.sh` or a refusing hook returns before printing the passed numbers, and no later merge names them; the "holds a later number" lines have the same gap | `plugin/templates/jig/jig.py`, `cmd_merge` | [seen] R6 still refuses the number at the job's sync, gate and merge, naming the `jig reserve` to run |
| 1 | optional | Opening a job: step 1 says a job waiting in `after` reserves when it starts, and step 2's command shows `--after` and `--reserve` together | `plugin/skills/hubnode/SKILL.md`, Opening a job | [seen] the command shows every flag `jig open` takes; step 1 says when each applies |
