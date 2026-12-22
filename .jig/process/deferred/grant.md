# Deferred: grant

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O3: a `--scope` or `--wave` grant's bound is held only in the skills' prose: neither `jig merge --grant` nor the commit hook checks that the work is the scope's | jig.py cmd_merge, grant_commit_problems | the hubnode deferred it this round; the spec puts what a bound covers in an Interpreted line, not a Done when [seen] |
| 1 | optional | O4: the guard is a regex: a quoted or indirect subcommand (`sh -c "…"`, an alias) gets past it; the commit hook's grant.json refusal is the wall | plugin/scripts/grant-guard.sh | the hubnode deferred it; the record can't be committed without jig grant's own commit, so a dodge starts nothing [seen] |
| 1 | optional | O6: the skill's `!` line is untested in a live session (the host's `!` substitution and allowed-tools) | plugin/skills/grant/SKILL.md | the hubnode deferred it; smoke can't drive the host; listed under Test by hand [seen] |
| 2 | optional | O7: the hubnode skill's "A wave" should point inline to "A grant" for the host's limit, e.g. "(A grant, below: only on a turn the owner began)" | plugin/skills/hubnode/SKILL.md | the hubnode deferred it with round 2 [seen] |
| 4 | optional | `jig node covers` says a job's entry leaving needs "the owner's word or a live grant's", where what it judges is a push, the owner's alone | jig.py:27343 | the hubnode deferred it; its closing line, "this push needs the owner's word", is right [seen] |
| 6 | optional | the `jig inbox` line says a live grant's holder's message carries the grant's word, but not to check it with `jig grant --status` | jig.py:20371 | the hubnode deferred it; the subnode skill's A grant section already requires that check [seen] |
