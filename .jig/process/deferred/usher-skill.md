# Deferred: usher-skill

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | should-fix | The list of what the schema check needs leaves out `data.app_role`: the check fails (D18) until the owner sets it, and then holds the data rules on every table, so "until all three are there" is wrong | `plugin/skills/usher/SKILL.md` §3, A data module | found after the one fix round a review with no blocking finding allows; `/jig:init` step 5, which the skill names, lists `app_role` [seen] |
| 2 | optional | "A failing check after that edit is expected" covers any failure of `check.sh`, not only the schema step | `plugin/skills/usher/SKILL.md` §3, A data module | found after the one fix round; a wording change of a few words [seen] |
| 2 | optional | `git check-ignore -v .env.tpl` exits 0 on a negated pattern too; `-q` tells the two apart | `plugin/skills/usher/SKILL.md` §3, Variables | found after the one fix round; `-v` prints the pattern, so a reader sees the `!` [seen] |
