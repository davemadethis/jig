# Deferred: small-fixes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | Reading each added line with its neighbours adds to the search's cost on very large commits | `plugin/templates/jig/jig.py`, `line_spans` | Only a commit of unusual size meets it, and the search still ends [assumed] |
| 2 | optional | A password in the URL holding both a raw quote and a bad `%` prints its tail in psql's reason | `plugin/templates/jig/jig.py`, `PG_NAMED` | The URL is malformed twice over, and matching a quote inside a quoted text has no short rule [assumed] |
| 3 | optional | The same password leak needs no bad `%`: a raw quote with an unescaped `/` prints its tail too | `plugin/templates/jig/jig.py`, `PG_NAMED` | Printed the same before round 2's fix; the reviewer ran psql 15 and pg_dump 15 on it, and found widening the row enough [seen] |
