# Deferred: trunk-records

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | The metarepo branch of M2's refusal message, outside a merge, has no smoke test | plugin/templates/jig/jig.py record_rules (M2 `isn't numbered`) | M4 already refuses such a commit on a metarepo's trunk, so the message reaches nobody alone; the hubnode ruled it a deferred row with no code [seen] |
| 4 | optional | `in_head` now asks `exists_at`, which falls back to 0.17's flat path: on a HEAD still in 0.17's layout with an uncommitted update, a held resolve could name a staging path git doesn't know there, and its commit be refused | plugin/templates/jig/jig.py in_head (~15482) | an old-version corner case, a repo mid-update from 0.17; the hubnode ruled it a deferred row with no code [seen] |
