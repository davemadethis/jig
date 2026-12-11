# Deferred: data-standard

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | D24 reads "after the tag" as a day strictly after the tag's commit date, so a restore made on the tag's own day waits a day, and nothing refuses a `restored` date in the future | `restore_problems` in `plugin/templates/jig/jig.py` | Deferred by the hubnode; a date can't order two events on one day, and a future date is the owner's own entry in the config [assumed] |
| 1 | optional | The D19 file search skips all of `.jig/`, so a spec or handoff note there naming the production host is not caught; only the config needs skipping | `cmd_schema` in `plugin/templates/jig/jig.py` | Deferred by the hubnode; D15 needs the skip for jig's own ruleset, and `.jig/` holds process records, not code a session runs [assumed] |
| 1 | optional | A pararepo's schema name is matched to its metarepo's only at commit and is skipped when the metarepo can't be reached; the release's `para_problems` doesn't check it | `data_config_problems` and `para_problems` in `plugin/templates/jig/jig.py` | Deferred by the hubnode; the skip matches the hook's other pararepo checks [seen] |
| 1 | optional | The drafter step and the skill's Before adding a table don't say that a spec creating the dataset pair lists the pair's two tables under `tables` too | `plugin/skills/drafter/SKILL.md`, `plugin/templates/skills/database/SKILL.md` | Deferred by the hubnode; it follows from "each new table", and the schema check names an unlisted pair table under D10 [seen] |
| 3 | optional | CHANGELOG.md's Unreleased has two `### Added` headings since the sync with main: the data standard's three lines sit in a second one after `### Fixed` | `CHANGELOG.md`, `## Unreleased` | Deferred by the hubnode; jig's parsers read lines by group and nothing breaks, and the release notes are written from it by hand [seen] |
| 3 | optional | A `--` inside a string literal blanks the rest of its line, `;` included, so `select 'x--y';` and the drop after it read as one statement, named by the first line | `d23_problems` in `plugin/templates/jig/jig.py` | Deferred by the hubnode; the commit is still refused, the per-line reading did the same, and the shape is rare in a migration [seen] |
