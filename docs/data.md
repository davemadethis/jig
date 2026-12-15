# Data

A repo with a relational database can hold it to one standard: how its tables are named, what
shape each takes, and how its rows are kept private and safe. The standard is written for
PostgreSQL. It is three things jig ships: a ruleset, `.jig/process/rules/rules-data.md`, with the
rules D1 to D26; the `database` skill, which holds the DDL and the steps; and `jig schema check`,
which reads the database's schema and names each rule it breaks. A repo with no database gets none
of it.

## The config

A repo takes the standard by setting `data` in `.jig/process/config.json`:

| Key | What it holds |
|---|---|
| `schema` | the schema every table and view lives in; a metarepo and its pararepos share one name |
| `app_role` | the role the running app connects as, which only reads and writes rows |
| `library_tables` | the tables a library owns, which keep its names |
| `migrations` | globs matching the migration files |
| `url_env` | the variable holding the development database's URL; `DATABASE_URL` when unset |
| `production_host` | the production database's host as `sha256:<hex>`, which no session names. The config is tracked and pushed, so it keeps only the hash: `python3 .jig/jig.py schema hash-host < host.txt` writes it from a file the owner wrote, printing neither, so the host never sits in a command line or a transcript |
| `restored` | the day, YYYY-MM-DD, the database was last restored from its backup |

Beside it, two top-level keys say what the product could harm and who relies on it:
`hazards`, a list from private data, credentials, money, legal limits, a physical device, an open
network port, and deleting what cannot be restored; and `exposure`, one of the owner, invited
people, the public. A rule marked with a hazard is on while the config lists it.

The hook refuses a key under `data` it doesn't know, a value of the wrong shape, a hazard or an
exposure off its list, and in a pararepo a schema name other than its metarepo's at the pin.

## Tables in the systems map

Every table belongs to a [system](glossary.md#system), and its name says which:
`<system>_<objects>`, a view `<system>v_<objects>`. A system in `.jig/process/systems.json` lists
its tables under `tables`, each with its shape and the spec that added it:

```json
"tables": {"orders_line_items": {"shape": "table", "spec": "line-items"}}
```

The shape is `table` or `dataset`. A dataset is a small table kept as rows of a shared pair of
tables, read through a view of its own; the pair is offered only from a repo's sixth table of its
own on. A table the database held when the repo took the standard is listed with
`"spec": "adopted"`. The hook refuses any other shape.

No table is made without the owner's word on its shape (D10). The spec that adds tables
recommends a shape for each, with its reason, and puts them all to the owner at once before any
migration is written. On the answer, the hubnode writes each table's line into the systems map.

## The schema check

`python3 .jig/jig.py schema check` reads a schema-only dump of the development database,
`pg_dump --schema-only` of the URL in `$<url_env>`, or the file `--dump <file>` names. It fails on
each broken rule it holds (D1 to D8, D10, D13 to D15, D18, D19), one line per rule and object, and
passes on a schema that keeps them. It also searches the repo's tracked files outside the
migrations for a dataset's blank columns (`char1` to `bool5`), which only a view may name (D15),
and, with the private-data hazard listed, for the production host (D19): it hashes each
host-shaped word it finds, the URL's host too, lowercased and without a port, and compares the
hash with the config's.

A tier 2 rule on one object is silenced by a comment on it that names the rule and gives a reason:
`COMMENT ON TABLE acme.orders_x IS 'jig D2: <reason>'`. D14, the dataset pair's columns, is tier 1
and nothing silences it. A line of code that names a blank column on purpose is passed by a
comment on that line reading `jig D15: <reason>`. A `library_tables` entry naming no table the
database holds is reported under D8, as a stale exemption.

With no `pg_dump`, no URL in the variable, or a database it can't reach, the check fails and says
what it lacks. It never passes having read nothing. `.jig/process/scripts/check.sh` carries its
step commented in the quick part, so each stop runs it once uncommented. `jig survey` lists a repo
that sets `data` and doesn't run it.

## Destructive migrations

A migration that drops a table or a column, drops a schema with `CASCADE`, truncates or deletes
rows can't be undone by a second migration. Dropping a constraint, a default or `NOT NULL` removes
no data and needs no line. The hook refuses a commit whose migration holds one with no line before it:

```sql
-- jig D23: "drop the old audit table" (the owner, 2026-12-10); restore point pre-audit-drop
```

The line carries the owner's words, quoted and dated, and the name of the restore point made
first. On Neon a restore point is a branch.

## Releases and restores

A backup that has never been restored is a hope. In a repo that sets `data` and lists a hazard,
`jig release` refuses a release whose `exposure` is above the one at the last release tag until
`data.restored` holds a day after that tag (D24). Before the first release the exposure counts as
the owner's alone.

## Adopting the standard

By hand, in a repo with a database:

1. Set `data` in `.jig/process/config.json`, with at least `schema`, `app_role` and `migrations`.
2. Run `/jig:update`. It writes `rules-data.md` and installs the `database` skill into
   `.claude/skills/database/`, never over one that is there.
3. Uncomment the `jig schema check` step in `.jig/process/scripts/check.sh`.
4. List each table the database already holds under its system's `tables` with
   `"spec": "adopted"`.

Then run `jig schema check` against a development branch and fix, or mark, what it names.
