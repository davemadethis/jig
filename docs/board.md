# Board

The board is where a repo says what it is and what is being worked on now. jig reads it before nearly every step. The git hooks read it as [trunk](glossary.md#trunk) has it, so no branch can change the rules it is judged by.

## The files

The board is two files on [trunk](glossary.md#trunk). `.jig/process/config.json`
holds what the repo [declares](interoperability.md#declaration) and the settings that rarely change. `.jig/project/jobs.json` holds the open jobs, and nothing else.
The map of the repo's [systems](glossary.md#system), `.jig/product/systems.json`, is the board's too. `jig init` writes all three where a repo has none. After that `jig open`, `share`, `reserve`, `mark` and `merge` write the open jobs, and the config and the map are the [hubnode](glossary.md#hubnode)'s to edit by hand, on trunk. Two commands change those as well: `jig update --apply`, when it carries out your answers to its [findings](pages.md#findings), and `jig repos add` or `rename`, when the config's `name` has to follow.

A [job](glossary.md#job)'s entry goes in its [merge](jobs.md#merge), so `git log .jig/project/jobs.json` is the board's
whole history.

## The config

The keys every flavor of jig shares are in [Interoperability](interoperability.md#declaration), and the
data and risk keys in [Data](data.md#the-config). The rest are jig's own:

| Key | What it holds |
|---|---|
| `common` | paths any job may change |
| `append_files` | files jobs only add lines to, so a sync settles them |
| `derived_files` | files `derive.sh` writes, which a merge commits |
| `reserve` | the scarce counters: each one's pattern, and the files its numbers are in |
| `release` | the files a [release](release.md) must produce |
| `reference_files` | whether vendor datasheets are committed or ignored |
| `roles` | this repo's own [role settings](workflows.md#tiers-and-efforts), each with its reason |
| `findings` | your answer to each finding `jig survey` and `jig update` list |

## Open jobs

Each job on the board has:

| Key | What it holds |
|---|---|
| `spec` | the job's [spec](glossary.md#spec), a path or one line |
| `state` | claimed, building, ready, gated, or parked |
| `after` | jobs that have to merge before this one |
| `owns` | files only this job may change while it's open |
| `shares` | files it may change alongside other jobs |
| `reserved` | scarce numbers it holds, like migration steps |
| `allow_frozen` | the frozen systems it may change, each with your words for it |

## The systems map

`.jig/product/systems.json` lists each system under `systems`, with these keys:

| Key | What it holds |
|---|---|
| `page` | the system's page |
| `code` | globs of its files |
| `tests` | its test files or smoke sections |
| `check` | a command that guards it and [isn't a test file](systems.md#what-runs-the-tests) |
| `depends` | the systems it uses |
| `subsystems` | systems inside it, in the same shape |
| `tables` | its database [tables](data.md#tables-in-the-systems-map) |
| `frozen` | `true` when its code changes only [on your waiver](systems.md#frozen-systems) |

Beside `systems` the map holds `not_docs` (Markdown that is code), `guides`, `boards` (the pages of
circuit boards), `genres` (a metarepo's page folders), `deep_subsystems` (folders allowed to sit deeper,
each with why), `code_endings` and [`test_files`](systems.md#what-runs-the-tests). The hook refuses any other key, a value of the wrong shape, two
systems naming one page, a `depends` on a system that isn't there, and `test_files` or `check` in a repo with no `check.sh`.
