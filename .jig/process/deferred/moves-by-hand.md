# Deferred: moves-by-hand

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | `jig rig` and `jig roadmap` show a wait on an item dropped in the other repo like any other wait; only `jig open` says `cancelled in <repo>` | plugin/templates/jig/jig.py:18787 | `jig open` says it where someone acts on it; showing the state in rig is a display change the spec doesn't name [seen] |
| 2 | optional | Inside a family, a wait written as a bare item id still clears when that item is cancelled in the other repo, while `<repo>:<id>` doesn't, and the rules never contrast the two | plugin/templates/jig/process/rules/rules-roadmap.md:84 | A move is safe: `jig staging check` accepts only the `<repo>:<id>` form [seen] |
| 3 | optional | No case covers `jig decision` on a replaced record still on disk whose successor moved away; for one already deleted, it names the successor and not the place, though `rules-decisions.md` says it names the place | plugin/templates/jig/jig.py:9720 | The reviewer ran the branch and it works; the second half is as it was before this job [seen] |
| 3 | optional | The rule says an item split in another repo reads under way until each piece has ended, not what it reads after | plugin/templates/jig/process/rules/rules-roadmap.md:150 | The wait's own rule says a split with a piece dropped still refuses, and `repo_states` says the rest [seen] |
| 4 | optional | The step for a half landed in part cuts the sender's spec before the owner takes the wait off; a receiver that trims its spec and lands it reads done, so the wait frees itself and nobody is told to cut | plugin/templates/jig/process/rules/rules-staging.md:201 | The second reader of step 5 asks whether anything is in neither repo; found in the last round, after which nothing was fixed [seen] |
| 4 | optional | An item split by a hand-written commit that names its own id among the new ones ends `jig open` in a RecursionError | plugin/templates/jig/jig.py:15710 | Older than this job; it frees nothing, and `jig item split` never writes such a commit [seen] |
