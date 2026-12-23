# Deferred: bug-foldin-unticked

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | A hand-written UNOWNED line with no box isn't checked against board pages | `plugin/templates/jig/jig.py` `cmd_gate`, the per-line chain's `- [` filter (4725) | jig handoff always writes the box; a boxless line is hand-made, and the spec's change is the message, not which lines are read [seen] |
| 2 | optional | With several board pages covering one file, only the first is named | `plugin/templates/jig/jig.py` `cmd_gate`, the board-page `next(...)` (4732) | one named page is enough to say the line is open and why; the previous loop also stopped at the first per line in effect [assumed] |
| 2 | optional | The note template's comment still says the gate "refuses an unanswered line" | `plugin/templates/jig/jig.py` the fold-in comment in the note template (3934) | still true for the lines it describes, and the gate's own output now says why each line is open [seen] |
