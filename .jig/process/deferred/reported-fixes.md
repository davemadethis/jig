# Deferred: reported-fixes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `idea N (<sha>)` passes whenever that commit holds a `new-*.md` idea and N is past its numbered ideas, so `idea 99` passes; bound N by `highest_in_history(IDEAS, …)` | `plugin/templates/jig/jig.py` record_rules, the `replaces_ideas` loop | The bound proves nothing: `highest_in_history` reads the staged records' Replaces, which hold this record's own N, so N ≤ it always. Tying N to the slug needs the merge's `Numbered:` map, read back from git log, which is a new reader for one hand-typed corner [seen: highest_in_history greps `git grep --cached` over the decisions folder] |
