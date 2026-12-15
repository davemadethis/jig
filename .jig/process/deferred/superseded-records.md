# Deferred: superseded-records

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | A pararepo citing a record whose successor is also deleted (0001 and 0002 gone, 0003 in force) is told the file is missing, not "supersedes: now …0003": `meta_citations` finds only the latest record naming the cited one under Replaces, and follows no chain of deleted records, as `jig decision` does through `later` | `plugin/templates/jig/jig.py` `meta_citations` (~13213) | The hubnode, at review-change: defer, no code. A deleted record's successor deleted too before a pararepo's pin bump is rare; the message still names the cited file [assumed] |
