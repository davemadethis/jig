# Deferred: unified-exports

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | README.md still names the `publics` key | `README.md:33` | the release's README pass takes it [seen] |
| 4 | optional | an empty folder beside a tracked file, inside a folder the export writes as a file, isn't named: the export stops after the tracked files are deleted | `src/jig/export/export.py` `untracked_under` | git keeps no empty folder, so it takes one left by hand; `git reset --hard` in the target restores it [seen] |
| 4 | optional | a hook in `.git/hooks` that is a symlink to a tracked script isn't named up front: the commit is refused with a bare "not found" | `src/jig/export/export.py` `hooks_in_the_way` | nothing is lost or skipped, and the target is put back; only the message is poor [assumed] |
| 4 | optional | a target whose `core.hooksPath` is a folder under its own `.jig/` is refused as among the files replaced, which it isn't | `src/jig/export/export.py` `hooks_in_the_way` | it refuses safely, and jig puts no hooks there [assumed] |
