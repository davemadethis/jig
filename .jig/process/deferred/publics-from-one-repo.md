# Deferred: publics-from-one-repo

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `jig export` judges a public unchanged by its last tag and the clone's HEAD, `jig export --check` by the last tag alone | `plugin/templates/jig/jig.py`, `export_write` and `export_check` | [seen] Meant: the check may ask about an older tag, after which HEAD has rightly moved on; the export looks at HEAD so a commit made by hand is still replaced |
| 1 | optional | Two texts read as if every release writes every public | `README.md:121`, `plugin/skills/hubnode/SKILL.md:397-401` | [seen] The README is brought up to each release by its own pass; the hubnode's push follows the command the export prints, and an unchanged public prints none |
| 3 | optional | The advice that `publish.sh` skips a public without the tag doesn't tell an unchanged public from one never exported | `plugin/templates/jig/process/rules/rules-export.md:81`, `CHANGELOG.md:44` | [seen] The publisher's last step, `jig export --check`, tells them apart before any push |
| 3 | optional | The page names `jig family`, a command that is gone | `docs/workflows.md:141` | [seen] The line was there before this job and no part of it |
