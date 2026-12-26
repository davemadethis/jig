# Deferred: bug-one-judge

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | should-fix | A job with only partial notes loses its bug spec's id at the merge: no note gets it, and `jig item show` says cancelled | `jig.py`, `job_note`, `ended_items` | It predates this job, and needs both the note and the reader of ended items changed [seen] |
| 2 | should-fix | In a docs-only repo whose version tags were all made by hand, a direct commit published under such a tag is refused at every push and release, and can't be undone | `jig.py`, `meta_problems` | The cost of judging from the last release `jig release` made, a reading the hubnode accepted [seen] |
| 3 | optional | An annotated tag made by hand in the exact form `jig release` writes is taken for a release. Over an unreviewed commit, the push of trunk passes; with the edit inside the `release <tag>` commit itself, the push of the tag passes too, and by reading `jig release` | `jig.py`, `releases_made`, `meta_problems` | It takes jig's exact commit title and tag message, and M4 guards against accidents [seen] |
| 4 | optional | Two sentences state a spec's state without this job's exceptions: an item is done once a full note names its id (not "until a newer partial one for its spec"), and a spec is complete by a note naming it (not saying a note of another item doesn't count). The commands read it right | `rules-roadmap.md`, Items and States | A review with nothing blocking ends the fixing, and `rules-handoff.md` and `rules-jobs.md` say both [seen] |
