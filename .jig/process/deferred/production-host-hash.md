# Deferred: production-host-hash

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `schema hash-host` rewrites the whole config with `json.dumps(indent=2)` rather than editing the one key | `schema_hash_host` in `plugin/templates/jig/jig.py` | jig's other config writers (`save_board`) write it the same way, so the file's form doesn't change [seen] |
