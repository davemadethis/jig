# Deferred: record-and-handoff

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | A `## Staged` target holding a colon (`- a.md: fw: widget 2026-12-08`) is split in the wrong place, so the documented mark never stops the line | `plugin/templates/jig/jig.py`, `print_sketcher_staged` | a target is a repo's name or `this`, which holds no colon [assumed] |
| 2 | optional | The rule says each listed file prints until the designer marks it, and doesn't say a file staged twice takes two marks | `plugin/templates/jig/process/rules/rules-inbox.md`, Designers | the designer skill says it, and that is what the designer follows [seen] |
