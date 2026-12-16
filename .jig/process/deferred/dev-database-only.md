# Deferred: dev-database-only

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | A failed `jig schema setup` can still print the database's IP address, which libpq writes in parentheses after the host; only the host name is hidden, against Done when 1's "prints neither the URL nor its host" | `schema_setup`'s `failed()` in `plugin/templates/jig/jig.py` | Deferred by the hubnode: the fix round is spent; it is the development database's address, not a production credential; libpq's format is not probed here [assumed] |
| 2 | optional | D19's sentence that staging and production are built from the migrations, never from the development database or its branches, names no holder, and no check can hold it | D19 in `plugin/templates/jig/process/rules/rules-data.md` | Deferred by the hubnode: the fix round is spent; the connector clause's "the owner's to set, and no check sees it" fits it word for word [seen] |
