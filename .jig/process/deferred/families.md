# Deferred: families

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O4: the message for a file in both lists names `export.json` and not which public's classification it is in | plugin/templates/jig/jig.py, `classification` | Wording alone: the refusal is right and names the files [seen] |
| 1 | optional | O6: `jig family` in a repo with no family prints a blank line | plugin/templates/jig/jig.py, `cmd_family` | Cosmetic [seen] |
| 3 | optional | A job opened between the update commit and the hand step, with uncommitted work, has its commit refused with "export.json must map each public's name to its classification", which never says to sync, and `jig sync` then refuses the dirty tree | plugin/templates/jig/jig.py, the commit hook's classification check | stash, sync, pop, commit works, and only a private repo mid-update can meet it [seen] |
| 4 | should-fix | The adopt skill runs `jig.py init --no-hooks`, which jig now refuses without `--visibility`, and never says to ask the owner for it | plugin/skills/adopt/SKILL.md:183 | fixed in job meta-para-shape, next to merge, whose review covers it [seen] |
| 4 | optional | `init`, `init --meta` and `init --para` are shown without `--visibility` | docs/metarepos.md:11, 20, 24 | fixed in job meta-para-shape, next to merge, whose review covers it [seen] |
| 4 | optional | An exported page keeps its pointer to `.jig/product/promises.md`, which the export leaves private, so a public reader sees the pointer and not the invariant | plugin/templates/jig/jig.py, the export | what a public page shows is the owner's choice, for the retro [assumed] |
