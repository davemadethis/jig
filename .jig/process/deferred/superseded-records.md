# Deferred: superseded-records

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | A pararepo citing a record whose successor is also deleted (0001 and 0002 gone, 0003 in force) is told the file is missing, not "supersedes: now …0003": `meta_citations` finds only the latest record naming the cited one under Replaces, and follows no chain of deleted records, as `jig decision` does through `later` | `plugin/templates/jig/jig.py` `meta_citations` (~13213) | The hubnode, at review-change: defer, no code. A deleted record's successor deleted too before a pararepo's pin bump is rare; the message still names the cited file [assumed] |
| 4 | optional | Main's trunk-records case tr2 resolves a decisions file on trunk into 0002 `superseded by 0003` beside 0003, leaving on disk a superseded record that `rules-decisions.md` now says to delete | `tests/smoke.sh` sec_decisions, trunk records tr2 (~7716–7719) | The hubnode, at review-change of 214d520: defer, no code; the case tests numbering and citations, which still hold [seen] |
