# Deferred: worktree-lifecycle

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O5: `jig reviewed` refuses a dirty review checkout before recording, while `jig checked` and `jig pair check` record first and then name what they couldn't remove | plugin/templates/jig/jig.py `cmd_reviewed` | Both orders are safe: nothing is removed over uncommitted work, and a refused review is rerun after the checkout is cleaned [seen] |
| 1 | optional | O6: a solo `jig gate` (no job on the board) still prints a hand `git worktree remove --force` | plugin/templates/jig/jig.py `cmd_gate` | Solo work has no job, so no `jig mark` whose recording could remove the checkout; the printed command is the only step there is [seen] |
| 4 | optional | a: the old fact that a conflicted merge closes at `jig merge --number` (when its specs are removed) is no longer stated near "A clean merge also removes the job's spec…" | plugin/skills/hubnode/SKILL.md ~328 | Line 314's steps still give the right commands, and the round for that sentence was spent [seen] |
| 4 | optional | b: "A merge then prints…" reads as following `jig rig --close`, and the rewrapped line runs ~130 characters | plugin/skills/hubnode/SKILL.md ~328 | Wording and wrap only; the round for that sentence was spent [seen] |
