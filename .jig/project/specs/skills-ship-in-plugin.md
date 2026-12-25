---
id: 01MA26XHVZPC4BE09ARF73ANCN
kind: spec
target: this
change: new
destination: .jig/project/specs/skills-ship-in-plugin.md
source: the owner, jig hubnode session, 2026-12-01 (staged as update-1-0.md)
joined-from: 01MA2X604JC02H5ZCCPD5SXZ8P
---
# skills-ship-in-plugin: the database and ESP-IDF skills ship in the plugin, and a repo copies one only to customize it

Source: the owner, 2026-12-01, in jig's hubnode session: "I'd rather the default be for skills to be in jig and not be copied in. It should be possible, when needed … That way the one that travels with jig gets updates and the repo can take or leave what's updated."
Source: the owner, 2026-12-25, on what to keep of `update-1-0`, the spec this was cut from: "I see, yes cut it down to that, rename it, and add it to the roadmap"

## Intent
Every repo's agents read the current database and ESP-IDF skills, because both ship as plugin skills and nothing copies them into a repo. A repo that needs its own version keeps a copy, its agents read that one, and `/jig:update` shows how it differs from jig's.

## Givens
- [seen] Both skills are in `plugin/templates/skills/`. `/jig:hardware` (steps 4 and 5, and Install skills only), `/jig:init` and `/jig:update` copy them to `.claude/skills/<name>/`, "never over one that is there", and nothing compares a copy with jig's version afterwards.
- [seen] On 2026-12-25 one repo held a copy of each, and both had drifted. The database copy lacks the `jig schema setup` step and the warning against connecting to staging.
- [seen] `jig.py` leaves `.claude/skills/database/` out of the files `jig schema check` reads.
- [seen] The `help` smoke section fails when `/jig:help` misses a skill the plugin ships.
- [seen] ESP-IDF was a plugin skill until 2026-10-29, when the owner moved it out: it was listed in every repo with the plugin, firmware or not (`marketing/FEATURES.md`).

## Done when
- [ ] `plugin/skills/database/` and `plugin/skills/esp-idf/` hold the two skills, and `plugin/templates/skills/` is gone.
- [ ] Each description says which repos it is for (one whose config sets `data`; firmware built with ESP-IDF), so no other repo's agent loads it.
- [ ] `/jig:init`, `/jig:update` and `/jig:hardware` copy no skill. `/jig:hardware` still lists the skills that fit on the board page, by name, and its Install step and Install skills only section are gone.
- [ ] A repo customizes a skill by copying it to `.claude/skills/<name>/`. Each shipped skill opens with one line: when that file exists, read it instead and stop.
- [ ] `/jig:update` compares each such copy with the plugin's version, shows the differences, and asks the owner to take or leave each. An identical copy is listed as one the owner can delete. It changes a copy only on a yes.
- [ ] `/jig:help` names both, `docs/commands.md` has a line and an inventory row for each, and says in "What is a command, a flag, a skill" that a skill can also be knowledge a task loads.
- [ ] `docs/data.md`'s adoption steps and `rules-data.md`, where it names the skill, say the skill ships with jig. No page or skill says one is installed.
- [ ] Smoke: no skill or template names `templates/skills`, and each shipped skill has its first line about a repo's own copy. The check that refuses angle brackets in a description still covers both skills.
- [ ] `marketing/FEATURES.md`'s rows for `esp-idf`, `hardware`, Skill template, Copy on first use and the data standard match (sent to the hubnode, who edits them), and `CHANGELOG.md` has its line.

## Out of scope
- The rest of `update-1-0`, dropped on the owner's word of 2026-12-25: a template for every file jig writes, `copy-in/`, the check of a repo's files against the templates, numbered migrations and their playbook, and the changes to what blocks an update. Git keeps the text at b5af49b3.
- What either skill teaches: their content moves as it is.
- Other repos' existing copies: each owner answers for theirs at the next `/jig:update`.

## Touches
- `plugin/skills/database/**`, `plugin/skills/esp-idf/**` (moved from `plugin/templates/skills/`)
- `plugin/skills/hardware/SKILL.md`, `plugin/skills/init/SKILL.md`, `plugin/skills/update/SKILL.md`, `plugin/skills/help/SKILL.md`
- `plugin/templates/jig/process/rules/rules-data.md`
- `.jig/process/systems.json` (the two `plugin/templates/skills` globs)
- `docs/commands.md`, `docs/data.md`
- `tests/smoke.sh`, `CHANGELOG.md`

## Alternatives considered
- Keep copying, and have `/jig:update` compare the copies: rejected because every repo would still hold a copy it never meant to customize, and a new release would reach it only after an answer per repo. Reason is [seen], in the drift above.
- Leave them out of the plugin's skills, as in October, so no other repo lists them: rejected by the owner on 2026-12-25, told that the cost is "two more skills listed in every repo, including ones with no database or firmware".

## Decisions
- The owner, 2026-12-25, approved the four parts as the hubnode put them: both skills ship in the plugin; init, update and hardware stop copying them; a repo keeps its own copy only to customize one, with a rule for which version agents use; update shows how a copy differs.
- Interpreted: the rule for which version agents use is the line at the top of the shipped skill, since a host may list both and only the text can send an agent to the right one.
- Interpreted: a customized copy stays in `.claude/skills/`, where agents load it from today. `copy-in/` went with the rest of `update-1-0`.
- Interpreted: `/jig:update`, the skill, does the comparison, with no code added to `jig.py`: it weighs differences and asks the owner, which is a skill's work.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
