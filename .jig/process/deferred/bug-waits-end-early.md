# Deferred: bug-waits-end-early

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | should-fix | A staged file that two or more specs name on `Source:` lines, such as an update whose spec was split before the resolve: each wait on it moves to the first spec by name only, so it ends while the others aren't built. In the other order, resolve then split, it waits on all. Suggested: hand `follow` every spec that names the id; `afters_to_follow` takes several. | `src/jig/staging/staging.py`, `carried`, from both `carrier_of` calls | The round for should-fix findings was used. It takes a split between the amendment and the resolve, or two specs taking one file in, and the resolve prints the new wait [seen for the split; assumed for two specs] |
