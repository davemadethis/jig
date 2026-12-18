# Deferred: coordinator

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O9: two sessions writing introductions.json at once (read, modify, write) can lose an entry | plugin/skills/introduce/SKILL.md, step 3 | Rare (introductions are made by hand, one command at a time) and recovered by a new introduction; a lock would be code for a file the skill writes by hand. [assumed] |
