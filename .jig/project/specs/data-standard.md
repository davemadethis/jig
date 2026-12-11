# Data standard: ruleset, skill, schema check and the ask before a table

Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as data-standard.md)
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as rules-data.md)
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as database-skill.md)
Source: jig's sketcher, on the owner's word, 2026-12-10 (staged as data-decisions.md)
Source: jig's sketcher, on the owner's word, 2026-12-09 (staged as data-standard-scope.md)
Source: the owner, 2026-12-10, in jig's hubnode session: "start the database job ... now"

The owner, 2026-12-08: "I'd like to add a standard schema for databases and a database skill to jig."

The owner, 2026-12-08: "I care to adopt the discipline of being consistent about how things are named and organized across projects and in the general discipline of keeping a projects total number of databases to a minimum". By "databases" he means tables, as he said the next turn.

The owner, 2026-12-09: "There should be a process by which, every time a table is created, the model asks which shape is appropriate and must make a recommendation and get the owner's word before creating the table."

The owner, 2026-12-09: "we'll only add the table pair when a new table would push the repo past 5 tables and the new table is expected to have a small row count (~<25) and/or <= 5 columns." Later the same day he widened it: "if a new table would take a project past five and the new table is small or one of the other 5 are small, then a dataset pair should be created to hold one or more of the tables. That way maybe the new one goes in and an old on migrates in, or only an old one migrates to a dataset pair, etc. More flexible. It also allows us to go past 5 with or without a dataset pair if there's a good reason." And settled it: "the 6th database is when we ask the question, after that we ask every time if a new table goes in the dataset pair or it's own table." ("database" there is a table, by his earlier correction.) On the count: "only count my own."

The owner, 2026-12-09, a product family's name replaced at his word: "I would want all family products to have one schema that might be different from other projects. I think the best way to handle this would be to add "schema" to jig config so that I could make sure each family-repo uses the `familyname` schema."

The owner, 2026-12-09: "we should define schemas as well, per-project with family projects (meta/para relationships in jig) sharing one schema name."

The owner, 2026-12-09, said yes to a rule that keys never appear in URLs or public APIs, and asked for more: "consider additional rules we should add for privacy and security."

The owner, 2026-12-09, liked the owning system as a table's prefix and asked to combine it with a schema: "our format would be something like schemaname.systemname_objectname.objectname_columnname?"

The owner, 2026-12-08, on the engine: "I'd say yes and note that we use neon". On when: "I'd add it in now, towards the end". On 2026-12-10 he moved it ahead: "start the database job ... now".

The source's rules are kept verbatim in the appendix. Where the ruleset departs from them, the owner's words above are why.

## Intent
A repo with a database is held to `rules-data.md`: its agents load the `database` skill before touching the schema, the owner is asked the shape of every new table, and one check reads the schema and fails on a broken rule. The ruleset stands on its own: it cites no ruleset jig does not ship.

## Done when
**The ruleset and the skill.**
- [ ] `plugin/templates/jig/process/rules/rules-data.md` holds the text under "The files it writes" below, and is in `RULE_FILES`. `jig update --apply` and `jig init` write it into a repo whose config sets `data`, and only there, as the family rulesets go only to their kind (smoke: a repo with `data` gets it, one without gets none).
- [ ] `plugin/templates/skills/database/SKILL.md` holds the skill's text below. `/jig:update` and `/jig:init` install it into `.claude/skills/database/` in a repo whose config sets `data`, never overwriting one that is there.

**The config and the map.**
- [ ] `.jig/process/config.json` takes an optional `data`: `schema`, `app_role`, `library_tables`, `migrations` (globs), `url_env` (the variable holding the development database's URL, `DATABASE_URL` when unset), `production_host`, `restored` (a date). It takes optional top-level `hazards` (a list) and `exposure` (one value), from the lists in `rules-data.md` (Hazards and exposure). All three are in `BOARD_OPTIONAL`: the layout's `STAMP` stays, and `jig update` converts nothing. The hook refuses an unknown key under `data`, a wrong type, a hazard or an exposure off its list, and in a pararepo a schema name other than its metarepo's, naming both (smoke, each).
- [ ] A system in `.jig/process/systems.json` takes `tables`: `{"<table or view>": {"shape": "table" | "dataset", "spec": "<spec name>" | "adopted"}}`. `SYSTEM_FIELDS` has it, `rules-systems.md` (The map) says it, and the hook refuses another shape (smoke).

**The ask before a table (D10).**
- [ ] `/jig:drafter`: a spec that adds a table recommends a shape for each new table with its reason (D10, D12, D13), puts every table of the spec to the owner at once (to the hubnode from a subnode, as a decision card from the hubnode's own session), quotes the answer under Decisions, and lists each table's `tables` line for the hubnode, before any migration is written.
- [ ] `/jig:hubnode`: on the owner's answer, it writes those `tables` lines into `.jig/process/systems.json` on trunk, as it writes a system's line.

**The schema check.**
- [ ] `python3 .jig/jig.py schema check [--dump <file>]` reads a schema-only dump: the file given, else `pg_dump --schema-only` of the database at `$<url_env>`. On a fixture holding one fault per rule it holds (D1 to D8, D10, D13 to D15, D18, D19) it fails, naming each rule and the object; on a clean fixture it passes. A `COMMENT ON` an object reading `jig D<n>: <reason>` silences a tier 2 rule on that object, and never D14 (smoke, each).
- [ ] With `pg_dump` missing, `url_env` unset or the database unreachable, `jig schema check` fails and says what it lacks; it never passes having read nothing (smoke: no `pg_dump` on `PATH`).
- [ ] D15's code search: the check fails on a tracked file outside `data.migrations` naming `char1` to `char5`, `num1` to `num5`, `datetime1` to `datetime5` or `bool1` to `bool5` (smoke).
- [ ] `plugin/templates/jig/process/scripts/check.sh` carries the step, commented, in its quick part, as it carries the build lines. `jig survey` lists a repo whose config sets `data` and whose `check.sh` doesn't run `jig schema check` (smoke).

**The hook and the release.**
- [ ] On commit, the hook refuses a migration (a file `data.migrations` matches) holding `drop table`, `alter table … drop`, `truncate` or `delete from` with no line `-- jig D23: <the owner's words, quoted and dated>; restore point <name>`, naming the file and line; with the line it passes (smoke, both).
- [ ] `jig release`, in a repo whose config sets `data` and lists a hazard, refuses a release whose `exposure` is above the one at the last release tag until `data.restored` holds a date after that tag, naming D24; once it does, it releases (smoke, both).

**The records, the docs and the checks.**
- [ ] The five decision records under "The files it writes" are in `.jig/product/decisions/` as `new-<slug>.md`, and `jig merge` numbers them.
- [ ] `docs/data.md`, the data system's page, says what the standard holds for a repo: the config, the map's `tables`, `jig schema check`, the D23 refusal, the D24 release step, and the hand steps to adopt it (set `data`, run `/jig:update`, uncomment the check step, list the database's existing tables as `adopted`). `docs/commands.md` has a line for `jig schema check`; `docs/hooks.md` names the D23 refusal; `CHANGELOG.md` has Unreleased lines with the hand steps; `marketing/FEATURES.md` has a row, written before the feature.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`, the new `data` smoke section and each section that lists the shipped rulesets pass while building.
- [ ] By hand, the owner's: in one app's repo on a Neon development branch, set `data`, run `jig schema check`, and see it name each rule the schema breaks.

## Out of scope
- Engines other than PostgreSQL.
- Changing any existing repo's schema. Each repo does that in a job of its own.
- The tests of D20, D21 and D26, and the linter of D17. Each repo writes its own; jig holds the rule.
- Row-level security. D20 holds isolation with a test; the database enforcing it is a later step, when an app has real tenants.
- The rest of the code ruleset: the staged `rules-code.md`, once specced, is the home for "How a rule is held" and "Hazards and exposure", which `rules-data.md` states until then, and its spec moves them and leaves pointers. Its C18 keeps every store but a database, whose rule is D26. A first release refused without hazards recorded is its work too.
- A chat's database connector. It is the owner's to set read-only, and no check sees it.
- A glossary term. `docs/data.md` defines a dataset where it uses one; `docs/glossary.md` stays as it is.

## Touches
- `plugin/templates/jig/process/rules/rules-data.md` (new)
- `plugin/templates/skills/database/SKILL.md` (new)
- `plugin/templates/jig/jig.py`: `BOARD_OPTIONAL` (`data`, `hazards`, `exposure`), `RULE_FILES` and the rule a ruleset goes only where `data` is set, `SYSTEM_FIELDS` (`tables`), `jig schema check` (new), the hook (the config's `data`, a system's `tables`, D23), `jig survey` (the check step), `jig release` (D24)
- `plugin/templates/jig/process/rules/rules-systems.md` (The map: `tables`)
- `plugin/templates/jig/process/scripts/check.sh` (the commented step)
- `plugin/skills/drafter/SKILL.md`, `plugin/skills/hubnode/SKILL.md`, `plugin/skills/update/SKILL.md`, `plugin/skills/init/SKILL.md`
- `tests/smoke.sh` (a new `data` section), `tests/fixtures/data/**` (new: dumps and migrations)
- `docs/data.md` (new), `docs/commands.md`, `docs/hooks.md`, `CHANGELOG.md`, `marketing/FEATURES.md`
- `.jig/product/decisions/new-table-names-and-schema.md`, `.jig/product/decisions/new-owner-word-on-table-shape.md`, `.jig/product/decisions/new-dataset-pair-from-sixth-table.md`, `.jig/product/decisions/new-app-database-its-own.md`, `.jig/product/decisions/new-postgresql-only.md` (new)
- Systems: a new system, data: its page docs/data.md; its code jig.py, the data ruleset and the database skill's folder; its tests the `data` smoke section; it depends on records. Its line in the systems map is the hubnode's, written on trunk before the first commit adding the ruleset, which the hook refuses in no system. Changed: commands (`jig schema check`, the skills), hooks (D23, the config), records (the map's `tables`, release).
- Process, by the Homes test of the docs rules: the ask before a table is a procedure a role follows, so it goes in the drafter's and the hubnode's skills; the rule itself is D10 in the ruleset.

## Alternatives considered
- The source's dataset model as a must for every small table. Rejected because the database cannot check a reference into a dataset, and a dataset's view costs the same migration a small table does. Reason is assumed: no repo was read.
- The project's name as a table prefix, as the source has it. Rejected for a schema plus the owning system's prefix, on the owner's word above — reason is [seen: the owner, 2026-12-09].
- Citing C18 of `rules-code.md` and building after it — rejected because that ruleset is staged, unspecced and unordered, a rule citing a file jig doesn't ship is held by nothing, and the owner wants this first — reason is [seen: `plugin/templates/jig/process/rules/` on trunk; the owner, 2026-12-10].
- `jig survey` holding D19 — rejected because survey is an inventory run now and then, never in the session's environment at each stop, where the URL the session holds can be read — reason is [seen: `/jig:survey`'s description].
- Hazards kept under `data` in the config — rejected because hazards are the repo's, not its database's, and the code ruleset reads the same two facts; two places would drift — reason is [seen: the staged `rules-code.md`, Hazards and exposure].
- The schema check replaying the migrations — rejected because jig would parse SQL in stdlib Python, the most code, and D18 and D19 would lose their holder: grants, owners and the session's URL aren't in the migrations — reason is [assumed].
- The schema check querying the live catalog through `psql` — rejected because, exact as it is, the smoke would then need a running PostgreSQL — reason is [assumed].

## Decisions
- The migration rule lives in `rules-data.md`, as D26, for the database; it cites no C18. The owner, 2026-12-10: "start the database job ... now", which rules out waiting for `rules-code.md`. The database case has a holder of its own (a test building a database from the migrations), and D23 sits beside it. When `rules-code.md` lands, its C18 keeps other stores and points here.
- `rules-data.md` states the rule shape and tiers, and hazards and exposure, as sections of its own, with `hazards` and `exposure` as top-level config keys from `rules-code.md`'s lists, until that ruleset's spec takes them home. The owner, 2026-12-09: "I like the hazards idea, keep it." With "start the database job ... now" (2026-12-10), the hazards ship with this job and do not wait for `rules-code.md`.
- Interpreted: the schema check reads a schema-only dump of the development database (`pg_dump --schema-only`): it is stdlib Python reading text, it holds grants and owners for D18, it sees the session's URL for D19, and fixtures are dump files the smoke needs no database for. The owner's words say nothing on it; the other two ways are under Alternatives considered.
- Interpreted: the `Interpreted:` lines that close `rules-data.md` say what in it is the stager's. D17 to D24 are the stager's; the owner has seen them and not ruled on each. Row-level security out of scope, and one decision card for a spec's tables, are the stager's too.
- Interpreted: the standard is a ruleset in the shape of `rules-code.md`, with the DDL in the skill.
- Interpreted: the skill template's `framework` and `peripheral` fields are left out; they describe firmware.
- D21, D22 and D24 lean on the hazards of `rules-code.md`. The owner, 2026-12-09: "I like the hazards idea, keep it."
- D19 switches on with the private-data hazard, and a chat's connector is read-only while a repo session keeps its access. Interpreted: "to a branch" in the rule is the stager's narrowing of "keep it in code". He is setting his own connector read-only now, whatever the hazard. The owner, 2026-12-09: "I agree, lets just make neon read-only in chat and keep it in code and adapt D19 to fit". Interpreted: the rule moved from tier 1 to tier 2 with that, since a hazard switches it on.
- "Small" is both limits, 25 rows and five columns. The owner, 2026-12-09, told the "and/or" was left loose: "I'd fix it anyway, good fix". Interpreted: fixing it to "and" is the stager's choice of direction. On the object's name going in the key only, not every column: "good fix". On a referenced table never being a dataset (D13): "agreed".
- The owner, 2026-12-09, asked whether the dataset pair's own two tables count toward the five: "no". Asked whether one database per app is the default, a family sharing one on his word (D25): "yes".
- Open, the owner's: the items under Open in the skill. He is asking the administrator what `foreign_key`, `group_name` and `sql` hold. The skill says to ask him before using them, so nothing here waits on it.
- Interpreted: D19 is held by the schema check, which runs in the session's own environment at each stop, and fails when the URL it reads, or a file in the checkout, names `data.production_host`. This answers the staged spec's open question whether `jig survey` can hold it: it can't (Alternatives).
- Interpreted: D18 runs at stop, since the check holding it runs in the quick check; the staged rule said gate.
- Interpreted: the D23 marker is a SQL comment line, `-- jig D23: <the owner's words, quoted and dated>; restore point <name>`, and a tier 2 rule's marker on an object is a `COMMENT ON` it reading `jig D<n>: <reason>`, since a dump keeps comments and drops the migration's text. Both name the rule and give a reason, as `rules-code.md`'s markers do.
- Interpreted: `rules-data.md` and the skill go only to a repo whose config sets `data`, so a repo with no database loads no data rules.
- Interpreted: a table the database held when its repo took the standard is listed with `"spec": "adopted"`, so D10's check passes without a spec no one wrote.
- Interpreted: the records' Touches name `docs/data.md`, the page this job writes; staged, they named none, as there was no page.
- Interpreted: D26 is on in every repo with a database, with no hazard, since a database's rows outlive every deploy.
- Interpreted: `data-standard-scope.md` is replaced by the roadmap change proposed with this spec: a scope of its own in 1.0.0, started now, that `1.0.0/release-1-0` waits on.

Kept separate from cards-every-turn: the owner, 2026-12-10, started this job on its own, ahead of the rest of 1.0.0: "start the database job ... now"
Kept separate from hubnode-guardrails: the owner, 2026-12-10, started this job on its own, ahead of the rest of 1.0.0: "start the database job ... now"
Kept separate from pairs: the owner, 2026-12-10, named them as two jobs: "start the database job and the public/private pair jobs now"

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4

## The files it writes

### `plugin/templates/jig/process/rules/rules-data.md`

~~~markdown
# Data rules

## Data

How a repo's relational database is named, shaped and protected. The DDL, the templates and the check's queries are in the `database` skill. The engine is PostgreSQL.

Examples use a schema `acme` and a system `orders`.

## How a rule is held

A rule is one line with five parts: its ID, its tier, the rule with its reason, what holds it, and when that runs.

- **Tier 1, never.** No exception, and nothing can silence it.
- **Tier 2, must unless marked.** It blocks, unless a marker names the rule and gives a reason: on an object, a `COMMENT ON` it reading `jig D<n>: <reason>`; in a migration, a comment line `-- jig D<n>: <reason>`; on a line of code a search holds (D15), a comment on that line reading `jig D<n>: <reason>`.
- **Tier 3, should.** Nothing blocks; the reviewer may raise it. A rule held only by prose is tier 3.

"When" names one or more of five points: commit (the hook), stop (the quick check), review, gate (the complete check), release. A tier 3 rule runs at review.

## Hazards and exposure

Before a repo's first release, the owner and the model assess its risk together and record two facts in its config.

- **Hazards** (`hazards`): what the product could harm once someone relies on it. Any of: private data, credentials, money, legal limits, a physical device, an open network port, deleting what cannot be restored.
- **Exposure** (`exposure`): who relies on it today. One of: the owner, invited people, the public.

A rule marked with a hazard is on while the config lists it. Exposure rises only at a release, on the owner's word.

## Names

- **D1** [2] Every table and view lives in the schema named in the repo's config, never in `public`. A metarepo and its pararepos share one schema name. Why: a product family reads as one namespace wherever its tables sit. Held by the schema check; at stop.
- **D2** [2] A table is `<system>_<objects>`, for the system that owns it (`rules-systems.md`); a view is `<system>v_<objects>` (`acme.orders_line_items`, `acme.ordersv_open_orders`). Why: the name says whose page and tests go with it, and tells a view from a table. Held by the schema check; at stop.
- **D3** [2] The first column of every table is its primary key: an auto-incrementing integer of at least 32 bits, not null. Why: a key with no meaning never changes when the data does, integers join cheaply, and every table reads the same way. Held by the schema check; at stop.
- **D4** [2] The primary key is `<object>_id`, for the one object a row holds (`line_item_id`). Why: the key says what it identifies wherever it appears. Held by the schema check; at stop.
- **D5** [2] `_id` is reserved. A column ending `_id` is a primary key, or a foreign key to one. Any other identifier takes a qualifier and no underscore before `id` (`large_bookid`). Why: `_id` then always means a key. Held by the schema check; at stop.
- **D6** [2] A foreign key carries the name of the key it points to, and sits right after its own table's primary key. Why: a join is readable from the column names alone. Held by the schema check; at stop.
- **D7** [2] Every `_id` column is indexed, and a primary key's index is unique. Why: PostgreSQL indexes no foreign key itself, and without one every join and every delete of a parent scans the child. Held by the schema check; at stop.
- **D8** [2] A table a library creates and owns keeps the library's names and keys, and is listed in the repo's config. D1 to D7 pass it by. Why: renaming it breaks the library's upgrades. Held by the schema check, from the list; at stop.
- **D9** [3] Constraints are `<table>_pkey`, `<table>_<column>_key`, `<table>_<column>_fkey`. Why: an error message names the rule that failed. Held by the reviewer; at review.

## Shapes

- **D10** [2] No table is created without the owner's word on its shape. The spec that adds it recommends one of three, with its reason: a table of its own, rows in a table that exists, or a dataset. All of a spec's new tables are asked at once, before the migration is written, and each is listed under its system's `tables` in the systems map with its shape and its spec. Why: the owner sees every table without watching every job. Held by the schema check, which fails on a table the systems map does not list with its shape and its spec; at stop.
- **D11** [3] A table is made for a kind of thing, never for one customer, variant or instance of it. Variants are rows, and a view gives each its own picture. Why: ten tables of ten rows are one table. Held by the reviewer; at review.
- **D12** [3] From a project's sixth table of its own on, the question of D10 includes the dataset pair (the `database` skill): each new table goes into the pair or is a table of its own. The pair suits a small table, about 25 rows or fewer and five columns or fewer, and an old small table may move in on the same word. Before the sixth, no dataset. The pair's own two tables are not counted. Why: generic columns cost clarity, and are worth it only once tables pile up. Held by the reviewer; at review.
- **D13** [2] Whatever another table points to is a table of its own, never a dataset. Why: the database cannot check a reference into a dataset. Held by the schema check, which fails on a foreign key into the dataset rows; at stop.
- **D14** [1] Where the dataset pair exists it has exactly the skill's columns, named as given whatever D5 and D6 say. Why: every dataset reads through one shape. Held by the schema check; at stop.
- **D15** [2] Every dataset has a view named as its table would have been, and code never names `char1` or its siblings outside a view. Why: the view is the only place a dataset's meaning is written. Held by the schema check, and a search of the code for those names; at stop.
- **D25** [3] An app has a database of its own. The repos of one family may share one, on the owner's word. Why: separate databases keep backups, restores, permissions and migrations apart, and let an app be moved or dropped cleanly. Held by the reviewer; at review.

## Privacy and security

- **D16** [3] A key never appears in a URL, a public API or anything a user can read or guess. What the outside may name carries a random `<object>_uid`. Why: counting keys leak how many there are and invite walking through them. Held by the reviewer; at review.
- **D17** [2] SQL is never built from input: values travel as parameters. Text stored in the database is never run as SQL. Why: one built string is an injection. Held by the linter where it can, else the reviewer; at stop or at review.
- **D18** [2] The running app connects as a role that reads and writes rows and nothing more. It does not own the schema; migrations run as another role. Why: a stolen credential or an injected query cannot then alter or drop anything. Held by the schema check, which reads what the app's role owns and is granted; at stop.
- **D19** [2] (private data) No agent session holds a production credential. A session in the repo works on a development database or a branch, and a chat session's database connector is read-only. Why: an agent with production access is one mistaken command from lost data, and customers' rows do not belong in a session. Held by the schema check, which fails when the URL it reads or a file in the checkout names the production host in the config; at stop. A chat's connector is the owner's to set, and no check sees it.
- **D20** [2] A row that belongs to a user or customer carries that owner's key, not null, and every read and write is scoped by it. Why: one missing filter shows one customer another's data. Held by a test in which one owner asks for another's row and gets nothing; at gate.
- **D21** [2] (private data) Each column that holds personal data is listed on its system's page with why it is kept; with no reason it is not added. It is never logged. One person's data can be exported and deleted. Why: what is not listed cannot be found when someone asks for it back. Held by a test that deletes a person and finds nothing left; at gate.
- **D22** [3] (credentials, money) A password is stored only as the auth library's hash, a token or API key hashed or encrypted, a payment card number never. Why: a copy of the database must not be a copy of the keys. Held by the reviewer; at review.
- **D26** [2] The schema changes only through a migration committed in the repo; nothing alters it by hand. Why: a change made in place is lost when the database is built again from the migrations, and strands the rows already stored. Held by a test that builds an empty database from the migrations alone and finds its schema equal to the development database's; at gate.
- **D23** [2] A migration that drops a table or column, or deletes rows, is marked with the owner's word, and a restore point is made first. Why: these cannot be undone by a second migration. Held by the hook, on the migration's text: a line `-- jig D23: <the owner's words, quoted and dated>; restore point <name>`; at commit.
- **D24** [2] (any hazard) Before exposure rises, the database has been restored once from its backup, and the date is recorded in the config. Why: a backup that has never been restored is a hope. Held by `jig release`; at release.

Interpreted: D2's view prefix follows the source's `abcv`. The owner's example, `<project>_customv_accounts`, puts the `v` before the last underscore; D2 reads that as the `v` closing the prefix.
Interpreted: D7 reads the source's "a cardinality of one on all _ID columns" as unique for primary keys and indexed for foreign keys.
Interpreted: D25 and D12's sentence on the pair's own tables are the stager's wording of what the owner answered. D25 sits with the shapes, out of number order, so no other rule is renumbered.
Interpreted: D16 is the stager's wording of a rule the owner accepted. D17 to D24 are the stager's, written at his request for privacy and security rules. He has seen them, asked about D18 and D19, agreed to D19 switching on with a hazard, and kept the hazards; he has not ruled on each.
Interpreted: every "Why" is the stager's, and so is each detail the owner's words in `data-standard.md` do not state: "never in `public`" (D1), "right after" (D6), the three shapes named and a spec's tables asked at once (D10), and the rule on `char1` (D15). The source's "unsigned" is dropped because PostgreSQL has no unsigned integers.
Interpreted: D26, "How a rule is held" and "Hazards and exposure" are the drafter's, so the ruleset cites no ruleset jig does not ship; the last two follow the staged code ruleset's words. D26 sits before D23, out of number order. D18 and D19 name the schema check as their holder, and D18 runs at stop, for the same reason.
~~~

### `plugin/templates/skills/database/SKILL.md`

~~~markdown
---
name: database
description: Model a PostgreSQL database to jig's data rules (rules-data.md) - schema and names, the owner's word on every new table, the dataset pair, roles and keys. Load before adding or changing a table, view, index, role or migration.
platform: PostgreSQL 15+ (the owner's apps run on Neon)
verified: false
sources:
- a senior database administrator's modeling rules, given by the owner 2026-12-08
---

<!-- Examples use schema `acme`, system `orders`. -->

## Set up once

- One database per app; a family's repos share one only on the owner's word (D25).
- `create schema acme;` with the name from the repo's config. Set the roles' `search_path` to it (`alter role <role> in database <db> set search_path to acme;`), so a name written without a schema lands there. The auth library's documentation says its migrations follow `search_path`; not yet tried here.
- Two roles: one owns the schema and runs migrations; the app's role gets `select, insert, update, delete` on tables and nothing else (D18).
- Connect with TLS, verifying the server.
- A library's tables (an auth library's) stay as the library makes them; list them in the config (D8).
- The repo's config: `data` with `schema`, `app_role`, `library_tables`, `migrations`, `url_env` and `production_host`. `python3 .jig/jig.py schema check` reads the database at `$<url_env>` in the quick check.

## Before adding a table

Stop and put the shape to the owner (D10). Recommend one, with the reason:

1. **Rows in a table that exists.** It is the same kind of thing as an existing table, for another customer or variant (D11).
2. **A table of its own.** The usual answer. Always, when another table will point to it (D13).
3. **A dataset.** Offered only from the project's sixth table of its own on, and then every time (D12). It suits a small table. The pair's own two tables are not counted toward the five.

Then the table, its shape and its spec go under its system's `tables` in the systems map.

## A table

```sql
create table acme.orders_line_items (
  line_item_id bigint generated always as identity not null,
  order_id bigint not null,
  line_item_uid uuid not null default gen_random_uuid(),
  quantity integer not null,
  constraint orders_line_items_pkey primary key (line_item_id),
  constraint orders_line_items_line_item_uid_key unique (line_item_uid),
  constraint orders_line_items_order_id_fkey foreign key (order_id)
    references acme.orders_orders (order_id)
);
create index orders_line_items_order_id_idx on acme.orders_line_items (order_id);
```

Add the `_uid` column only where the outside names the row (D16).

## The dataset pair

Created once per database, the first time the owner chooses a dataset. The source's DDL, its missing commas and brackets restored:

```sql
create table acme.orders_dataset_headers (
  dataset_header_id bigint generated always as identity not null,
  primary_key text not null,
  group_name text not null,
  verbose_name text null,
  sql text null,
  constraint orders_dataset_headers_pkey primary key (dataset_header_id),
  constraint orders_dataset_headers_primary_key_key unique (primary_key)
);

create table acme.orders_dataset_rows (
  dataset_row_id bigint generated always as identity not null,
  dataset_header_id bigint not null,
  foreign_key bigint not null,
  group_order integer null,
  char1 text null, char2 text null, char3 text null, char4 text null, char5 text null,
  num1 numeric null, num2 numeric null, num3 numeric null, num4 numeric null, num5 numeric null,
  datetime1 timestamp with time zone null, datetime2 timestamp with time zone null,
  datetime3 timestamp with time zone null, datetime4 timestamp with time zone null,
  datetime5 timestamp with time zone null,
  bool1 boolean null, bool2 boolean null, bool3 boolean null, bool4 boolean null, bool5 boolean null,
  notes text null,
  constraint orders_dataset_rows_pkey primary key (dataset_row_id),
  constraint orders_dataset_rows_dataset_header_id_fkey foreign key (dataset_header_id)
    references acme.orders_dataset_headers (dataset_header_id)
);
create index orders_dataset_rows_dataset_header_id_idx on acme.orders_dataset_rows (dataset_header_id);
create index orders_dataset_rows_foreign_key_idx on acme.orders_dataset_rows (foreign_key);
```

What the columns hold, as far as is known:
- `char1`..`bool5`: blank typed slots. Each dataset uses the ones it needs and its view names them.
- `primary_key`: the name the dataset's key would have had as a table.
- `group_order`: probably the order of rows within a dataset. A reading, not the source's word.
- `foreign_key`: probably the key of the record a row belongs to, such as the customer whose custom fields these are. A reading. The database cannot check it.
- `group_name`, `sql`: unknown. Ask the owner before using either. Never run what `sql` holds (D17).

## Adding a dataset

In one migration: insert the header row, insert the rows, create the view. The view returns the dataset itself:

```sql
create view acme.ordersv_custom_fields
with (security_invoker = true) as
select
  r.dataset_row_id as custom_field_id,
  r.foreign_key as customer_id,
  r.char1 as label,
  r.char2 as value
from acme.orders_dataset_rows r
  join acme.orders_dataset_headers h on h.dataset_header_id = r.dataset_header_id
where h.primary_key = 'custom_field_id';
```

## Don't

- Don't create a table before the owner has answered on its shape.
- Don't read or write `char1`..`bool5` outside a view.
- Don't name a non-key column with `_id`, or put a key in a URL.
- Don't drop `security_invoker = true`: without it a view runs with its owner's rights.
- Don't connect to production from a session once the product holds private data. Use a branch (D19).
- Don't change the schema except by a committed migration (D26).
- Don't drop or delete in a migration without the owner's word and a restore point (on Neon, a branch), written on the line `-- jig D23: <the owner's words, quoted and dated>; restore point <name>`.

## Open

- Which system owns the dataset pair in a repo with several systems.
- What `foreign_key` holds for a dataset with no parent record, since it is `not null`.
~~~

### `.jig/product/decisions/new-table-names-and-schema.md`

~~~markdown
# ?. A table is named schema.system_objects, and a family shares one schema

- **Date:** 2026-12-10
- **Status:** in force
- **Touches:** docs/data.md

## Context

A database administrator's rules, which the owner brought, put the project's name in front of every table. The owner has several product families, each with several repos. The owner, 2026-12-09: "we should define schemas as well, per-project with family projects (meta/para relationships in jig) sharing one schema name." The stager proposed the owning system as the table's prefix; he said he liked that and asked whether the two could combine as "schemaname.systemname_objectname.objectname_columnname".

## Decision

Always, a repo's own table lives in the schema named in that repo's jig config and is named `<system>_<objects>` for the system that owns it; a metarepo and its pararepos share one schema name.

Interpreted: a view joins a `v` to the system prefix, `<system>v_<objects>`, after the administrator's `abcv`; the owner's own example put the `v` before the last underscore. A primary key is `<object>_id`, and the object's name goes in the key only, not in every column. The owner, 2026-12-09, of that last reading: "good fix".

## Consequences

Interpreted: these are the stager's.

- A table's name says which system's page and tests go with it.
- The repo's own tables never live in `public`, so each tool that makes tables must be pointed at the schema.
- A library's own tables keep the library's names and are exempt. The owner said yes to that exemption.

## Replaces

nothing
~~~

### `.jig/product/decisions/new-owner-word-on-table-shape.md`

~~~markdown
# ?. No table is created without the owner's word on its shape

- **Date:** 2026-12-10
- **Status:** in force
- **Touches:** docs/data.md

## Context

The owner wants to decide on each table without monitoring every job. The owner, 2026-12-09: "There should be a process by which, every time a table is created, the model asks which shape is appropriate and must make a recommendation and get the owner's word before creating the table."

## Decision

When work would add a table, the model recommends its shape and the owner answers before the table is made.

A table is made for a kind of thing, never for one customer, variant or instance of it. The stager proposed that rule and the owner, 2026-12-08, said he liked it.

Interpreted: the recommendation carries its reason. The shapes offered are a table of its own, rows in a table that exists, or, where the next record allows it, a dataset. The tables of one piece of work are asked together; he said "every time a table is created" and did not say whether together or one by one.

## Consequences

Interpreted: these are the stager's.

- Every table has the owner's word behind it.
- It costs the owner a question whenever work adds tables.

## Replaces

nothing
~~~

### `.jig/product/decisions/new-dataset-pair-from-sixth-table.md`

~~~markdown
# ?. A dataset pair is offered only from a repo's sixth table on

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
~~~

### `.jig/product/decisions/new-app-database-its-own.md`

~~~markdown
# ?. An app's database is its own

- **Date:** 2026-12-10
- **Status:** in force
- **Touches:** docs/data.md

## Context

The stager asked: is one database per app a rule, as the default, with a family allowed to share one on the owner's word? The owner, 2026-12-09: "yes".

## Decision

Always, an app's database is not shared with another app; the repos of one family may share one on the owner's word.

Interpreted: an app may have more than one database of its own; the owner said some of his products could.

## Consequences

Interpreted: these are the stager's.

- Backups, restores, permissions and migrations stay apart, and an app can be moved or dropped cleanly.
- The schema and system names keep tables apart where a family does share.

## Replaces

nothing
~~~

### `.jig/product/decisions/new-postgresql-only.md`

~~~markdown
# ?. The data standard is written for PostgreSQL

- **Date:** 2026-12-10
- **Status:** in force
- **Touches:** docs/data.md

## Context

The administrator's DDL is PostgreSQL. The stager asked whether the standard should cover PostgreSQL only for now. The owner, 2026-12-08: "I'd say yes and note that we use neon".

## Decision

Always, the data ruleset and the database skill are written for PostgreSQL; the owner's apps run on Neon.

## Consequences

Interpreted: these are the stager's.

- A repo on another engine has no data standard until one is written for it.
- Rules may lean on what PostgreSQL has, such as schemas.

## Replaces

nothing
~~~

## Appendix: the source, verbatim

```
Relational Data Modeling Rules
(hereinafter “abc” replaced by whatever schema/project actual data resides in)
The first column in each table, the primary key, shall be an auto-incrementing integer, unsigned >= 32-bit not null
The first column name will reflect the object the table represents and have a _ID suffix, an _ID suffix being reserved only for primary keys. If ID is used in a column other than the primary key due to analyst modeling it should be preceded by an additional identifier e.g. LARGE_BOOKID. This ensures _ID is always representing a primary key or is a foreign key used in a related table e.g. header_id appearing in a line item table after line_item_id.
Indexes should always provide a cardinality of one on all _ID columns
Small tables – typically configuration values – having a small row count (~<25) and/or <= 5 columns
should exist in a parent/child model, e.g. abc_dataset_headers and abc_dataset_rows, where the header row defines what the dataset represents (essentially a pseudotable) and its abc_dataset_headers.header_id is the foreign key to locate all its child records in abc_dataset_rows
should exist within a generic table structure that supports typecasting of the payload data via five character, numeric, datetime and Boolean columns i.e.
create table abc_dataset_headers (
  dataset_header_id bigint generated always as identity not null,
  primary_key text not null,
  group_name text not null,
  verbose_name text null,
  sql text null,
  constraint abc_dataset_headers_pkey primary key (dataset_header_id),
  constraint abc_dataset_headers_primary_key_key unique (primary_key)
)
create table abc_dataset_rows (
  dataset_row_id bigint generated always as identity not null,
  dataset_header_id bigint not null,
  foreign_key bigint not null,
  group_order integer null,
  char1 text null,
  char2 text null,
  char3 text null,
  char4 text null,
  char5 text null,
  num1 numeric null,
  num2 numeric null,
  num3 numeric null,
  num4 numeric null,
  num5 numeric null,
  datetime1 timestamp with time zone null,
  datetime2 timestamp with time zone null,
  datetime3 timestamp with time zone null,
  datetime4 timestamp with time zone null,
  datetime5 timestamp with time zone null,
bool1 boolean null,
bool2 boolean null,
bool3 boolean null,
bool4 boolean null,
bool5 boolean null
notes text null,
constraint abc_dataset_rows_pkey primary key (dataset_row_id),
constraint abc_dataset_rows_dataset_header_id_fkey foreign KEY (dataset_header_id) references abc_dataset_headers (dataset_header_id)
Each row in abc_dataset_headers is to be accompanied by a matching view, prefix abcv for view, delivering the pseudotable, named as the table would appear and transposing the columns to the same effect, e.g.
create view abcv_account_types
with
  (security_invoker = true) as
select
  a.account_id,
  a.account_type_id,
  abc_rows.char1 as account_type,
  abc_rows.char2 as identifier
from
  abc_accounts a
  join abc_dataset_rows abc_rows on a.account_type_id = abc_rows.dataset_row_id
  join abc_dataset_headers abc_hdrs on abc_hdrs.dataset_header_id = abc_rows.dataset_header_id
where
  abc_hdrs.primary_key = 'account_type_id'::text;
An Index should also be provided on the abc_dataset_rows.foreign_key column and one can be useful on abc_dataset_rows.group_order if desired
General rules can be established to migrate tables in and out of the dataset_ model; row count, column count or significance may change as model design advances
```
