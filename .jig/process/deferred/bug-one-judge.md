# Deferred: bug-one-judge

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | should-fix | `waiting_specs` drops a new spec that reuses a closed spec's file name, so no list shows it waiting. Round 3's first row is the same fault | `jig.py`, `waiting_specs` | It predates this job, which gave the item-id test to the other readers only [seen] |
| 2 | should-fix | A job with only partial notes loses its bug spec's id at the merge: no note gets it, and `jig item show` says cancelled | `jig.py`, `job_note`, `ended_items` | It predates this job, and needs both the note and the reader of ended items changed [seen] |
| 2 | should-fix | In a docs-only repo whose version tags were all made by hand, a direct commit published under such a tag is refused at every push and release, and can't be undone | `jig.py`, `meta_problems` | The cost of judging from the last release `jig release` made, a reading the hubnode accepted [seen] |
| 3 | should-fix | A new spec that reuses the name of one dropped after a partial note shows in neither `jig rig` nor `jig next`, and the staged request it carries reads "not judged yet", so it can be specced twice. The new smoke case checks only that it isn't in flight. Fix: the item-id test in `waiting_specs`, and assert the spec is listed waiting | `jig.py`, `waiting_specs`, `rig_items`; `tests/smoke.sh`, `close` | Round 2's fix brought it out, and a review with nothing blocking ends the fixing [seen] |
| 3 | optional | An annotated tag made by hand in the exact form `jig release` writes is taken for a release. Over an unreviewed commit, the push of trunk passes; with the edit inside the `release <tag>` commit itself, the push of the tag passes too, and by reading `jig release` | `jig.py`, `releases_made`, `meta_problems` | It takes jig's exact commit title and tag message, and M4 guards against accidents [seen] |
