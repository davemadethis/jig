# Deferred: start-unasked

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | autostart's Claude command writes with `json.dumps`, `ensure_ascii` left on, so any non-ASCII text in the owner's `settings.json` comes back as `\u` escapes | `plugin/skills/autostart/SKILL.md`, Claude | The file still parses to the same settings, and the hubnode left it to the retro [seen] |
| 1 | optional | `/jig:help` doesn't name `/jig:autostart` | `plugin/skills/help/SKILL.md` | help isn't in this job's files, and its test asks only for the owner-only skills, the hubnode and the rig [seen] |
