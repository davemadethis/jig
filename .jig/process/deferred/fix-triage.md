# Deferred: fix-triage

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | the comment above the Feedback row repeats its controls text instead of saying why | plugin/templates/jig/jig.py, the comment above `FLOWS["Feedback"]` | deferred on the hubnode's word; the controls already say it, and the retro judges whether the comment goes [seen] |
| 2 | optional | the CHANGELOG line names the round's fix spec `fix-<date>.md` without the `-2` rule for a second round on one day | CHANGELOG.md, Unreleased, the `/jig:fix` sorts line | deferred on the hubnode's word; `/jig:fix` states the rule, and a reader of the line needs only that a fix spec exists [assumed] |
