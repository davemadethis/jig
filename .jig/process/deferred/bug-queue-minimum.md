# Deferred: bug-queue-minimum

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The rule says a block is its minimum "when a run waits behind it"; the code counts any other run asking for a token, an earlier one included. Say "when another run waits" | `plugin/templates/jig/process/rules/rules-workflow.md`, The queue | The code does the better thing and `jig queue` behaves the same either way; one word didn't earn another review round [seen] |
