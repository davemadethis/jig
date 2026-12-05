# Deferred: bug-para-roadmap-edit

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O1: the new sentence in Edits sits before "Either way the draft is deleted", which then reads as if a refusal deletes the draft. Fold the clause into "In a pararepo it adds …", as the metarepo's sentence does, and wrap the line | `plugin/templates/jig/process/rules/rules-roadmap.md` § Edits | Deferred on the hubnode's word at handoff. The rule it states is correct, and the smoke asserts that a refusal keeps the draft. [seen] |
| 1 | optional | O2: the "prints the claim's id" case greps a literal B1 and never reads the buffer, so "the id the buffer holds" is assumed | `tests/smoke.sh` roadmap_edit | Deferred on the hubnode's word at handoff. `write_claim` returns the id it writes, and the next case already checks that `B-01-*.md` holds the claim. [seen] |
