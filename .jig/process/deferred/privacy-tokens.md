# Deferred: privacy-tokens

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | optional | On an upgrade, text older versions wrote under the plain name (an open `pin-bump-<name>.md`, an old proposal branch) isn't found under the token outside a family | jig.py pin bump, proposal lookups | The owner's ruling: old-version corner cases are optional at most; `proposal_names` and `move_pointers` already try both forms [seen] |
| 4 | optional | `newer_release`'s instruction, followed outside the family, runs `jig init --para <token>`, which rewrites config.json's `meta` (and the AGENTS.md header) to the token unannounced | jig.py:13326, `init --para` 12831 | Left on the hubnode's word (2026-12-16); harmless, since spec:17 lets config hold a token [seen] |
