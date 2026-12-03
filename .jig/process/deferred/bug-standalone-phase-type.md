# Deferred: bug-standalone-phase-type

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `jig update`'s dry run misses a bad phase order when the glossary still has old `Owner:` lines, read before update rewrites them to `Repo:` | plugin/templates/jig/jig.py (the dry run's `type_problems`) | [seen] in the reviewer's throwaway repo: only an old glossary shape is affected, and the trim removes it |
