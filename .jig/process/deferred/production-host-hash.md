# Deferred: production-host-hash

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `schema hash-host` rewrites the whole config with `json.dumps(indent=2)` rather than editing the one key | `schema_hash_host` in `plugin/templates/jig/jig.py` | jig's other config writers (`save_board`) write it the same way, so the file's form doesn't change [seen] |
| 2 | optional | libpq's keyword form, `host=proddb dbname=x`, names a dotless host D19 misses, in the URL and in files | `names_host` in `plugin/templates/jig/jig.py` | A dotted host in that form is still a host-shaped word and is caught; only a dotless one written that way slips. The spec's Decisions match host-shaped words, and URLs cover the common form [assumed] |
| 3 | optional | A URL whose dotless host has `)` or `,` right after it, as in `(postgres://proddb)`, is read with that character in its host and missed | `URL_IN_TEXT` in `plugin/templates/jig/jig.py` | Same class as the libpq row: only a dotless host slips, a dotted one is still a host-shaped word [seen] |
