# Deferred: bug-rig-keys

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 4 | optional | The rules say a model's open/ready call is kept per item and replayed while its sources are unchanged; the rig skill never stores an `open` call with no question, so that file's call comes back unjudged each run. Suggested: after "kept per item", add "but an `open` call with no question". | `plugin/templates/jig/process/rules/rules-workflow.md`, Workflow, the `jig rig` paragraph; `plugin/skills/rig/SKILL.md` § 1 | The skill, which the session follows, states the exception, and a change here needs another review [seen] |
