# 0002. A dataset pair is offered only from a repo's sixth table on

- **Date:** 2026-12-10
- **Status:** in force
- **Touches:** docs/data.md

## Context

The administrator's rules put every small table of configuration values into one generic pair of tables: a header row for each dataset, and its rows in typed blank columns, read through a view for each dataset. The database skill holds the pair's DDL. The owner chose not to require that. The owner, 2026-12-09: "the 6th database is when we ask the question, after that we ask every time if a new table goes in the dataset pair or it's own table."

Interpreted: "database" there is a table; he corrected the same word that way on 2026-12-08.

## Decision

When a repo would get its sixth table of its own or a later one, the question of its shape includes the dataset pair; before the sixth, a small table is a table.

Only the repo's own tables are counted. The owner, 2026-12-09: "only count my own." Asked whether the pair's own two tables count: "no".

Whatever another table points to is a table of its own, never a dataset. The owner, 2026-12-09, of that rule: "agreed".

Interpreted: every table is asked about, as the record before this one says; from the sixth on, the pair joins what is offered. The count is by repo; he said both "repo" and "project". A small table that already exists may move into the pair on the same word, as he described on 2026-12-09. The reason a referenced table is never a dataset is the stager's: the database cannot check a reference into one.

## Consequences

Interpreted: these are the stager's.

- A repo may pass five tables, with or without the pair, on the owner's word.
- Generic columns are paid for only once tables pile up.
- What three of the pair's columns hold (`foreign_key`, `group_name`, `sql`) is not known. The owner said he would ask the administrator.

## Replaces

nothing
