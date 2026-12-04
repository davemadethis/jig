# Deferred: rig-fixes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | Other texts still give two answers to an overlap, leaving out deleting a spec that was already built | the skills `hubnode`, `drafter`, `stage` and `fix`, and `rules-workflow.md` | The four skills are outside the spec's Touches, and `jig open` and `jig consolidate` print the third answer where the overlap is met [seen] |
| 2 | should-fix | A note whose commit git can't unpack still hides the other notes | `objects_at` in `plugin/templates/jig/jig.py`, which ignores a failed `cat-file` | It takes a damaged git object, which git itself reports [seen] |
| 2 | optional | The round 1 row's reason covers only the four skills: `rules-workflow.md` is in Touches, and its "merged, or kept apart" line leaves out deleting a built spec | `rules-workflow.md` (`jig rig`) | `rules-jobs.md` (Overlapping specs), `jig open` and `jig consolidate` give the third answer [seen] |
