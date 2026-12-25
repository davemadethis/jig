# Deferred: small-fixes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | Reading each added line with its neighbours adds to the search's cost on very large commits | `plugin/templates/jig/jig.py`, `line_spans` | Only a commit of unusual size meets it, and the search still ends [assumed] |
| 1 | optional | Only psql's last line is printed, so a reason on an earlier line is lost | `plugin/templates/jig/jig.py`, `pg_reason` | Trunk prints the last line alone too; this job hides the address, not more [seen] |
