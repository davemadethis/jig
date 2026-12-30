# Deferred: bug-password-in-message

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | `hide_quoted` tries every pair of quote marks, so its time grows with the cube of the message: 100 quoted lines take 0.10 s, 300 take 2.3 s | `src/jig/data/data.py`, `hide_quoted` | Only a failure that also prints hundreds of quoted lines meets it, and neither review found one in how jig calls the tools; a cut-off would be code for a case nobody has [seen] |
