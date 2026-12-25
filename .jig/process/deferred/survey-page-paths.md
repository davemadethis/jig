# Deferred: survey-page-paths

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | Other ways of naming a gone file (`src/a.py:12:5`, `src/a.py#L12`, `tests/a.py::test_x`, a glob) are missed | plugin/templates/jig/jig.py, `gone_paths` | Missed, never falsely listed, and the spec's Done-when names the plain path [seen] |
| 1 | optional | A file deleted only inside a merge commit is missed: `git log` shows no diff for a merge | plugin/templates/jig/jig.py, `gone_paths` | Rare, and missed, never falsely listed [assumed] |
