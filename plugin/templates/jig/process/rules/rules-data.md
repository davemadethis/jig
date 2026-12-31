# Data rules

## Data

How a repo's relational database is named, shaped and protected. The DDL, the templates and the check's queries are in the `database` skill, which ships with jig. The engine is PostgreSQL.

Examples use a schema `acme` and a system `orders`.

## How a rule is held

A rule is one line with five parts: its ID, its tier, the rule with its reason, what holds it, and when that runs.

- **Tier 1, never.** No exception, and nothing can silence it.
- **Tier 2, must unless marked.** It blocks, unless a marker names the rule and gives a reason: on an object, a `COMMENT ON` it reading `jig D<n>: <reason>`; in a migration, a comment line `-- jig D<n>: <reason>`; on a line of code a search holds (D15), a comment on that line reading `jig D<n>: <reason>`.
- **Tier 3, should.** Nothing blocks; the reviewer may raise it. A rule held only by prose is tier 3.

"When" names one or more of five points: commit (the hook), stop (the quick check), review, gate (the quick check and the tests the job touches), release. A tier 3 rule runs at review.

## Hazards and exposure

Before a repo's first release, the owner and the model assess its risk together and record two facts in its config.

- **Hazards** (`hazards`): what the product could harm once someone relies on it. Any of: private data, credentials, money, legal limits, a physical device, an open network port, deleting what cannot be restored.
- **Exposure** (`exposure`): who relies on it today. One of: the owner, invited people, the public.

A rule marked with a hazard is on while the config lists it. Exposure rises only at a release, on the owner's word, once each hazard's gate passes (`rules-release.md`, Hazards and exposure).

## Names

- **D1** [2] Every table and view lives in the schema named in the repo's config, never in `public`. A family shares one schema name, which its head's config gives, with a database of its own or not; a member with no database names none. Why: a product family reads as one namespace wherever its tables sit. Held by the schema check; at stop.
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
- **D19** [2] (private data) No agent session holds a production credential. A session in the repo works on the development database or a branch of it, and a chat session's database connector is read-only. Why: an agent with production access is one mistaken command from lost data, and customers' rows do not belong in a session. `jig schema setup` marks the development database's schema with the comment `jig development <mark>`, the mark random, and records the mark in the clone, untracked, in `.git/jig/dev-database`; a branch copies the comment, and a database built from the migrations never carries it, since the hook refuses a migration holding `jig development`. The development database and its branches are never a branch, copy or restore of production, and staging and production are never copied, restored or promoted from the development database or its branches: they are built from the migrations. Held by the schema check, which fails when the schema it reads doesn't carry the mark this clone records, and when a tracked file outside the migrations holds a PostgreSQL URL with a password, unless that line reads `jig D19: <reason>`; at stop. In a clone with no mark recorded the check says which database this is went unchecked, and runs the rest. A chat's connector is the owner's to set, and no check sees it.
- **D20** [2] A row that belongs to a user or customer carries that owner's key, not null, and every read and write is scoped by it. Why: one missing filter shows one customer another's data. Held by a test in which one owner asks for another's row and gets nothing; at gate.
- **D21** [2] (private data) Each column that holds personal data is listed on its system's page with why it is kept; with no reason it is not added. It is never logged. One person's data can be exported and deleted. Why: what is not listed cannot be found when someone asks for it back. Held by a test that deletes a person and finds nothing left; at gate.
- **D22** [3] (credentials, money) A password is stored only as the auth library's hash, a token or API key hashed or encrypted, a payment card number never. Why: a copy of the database must not be a copy of the keys. Held by the reviewer; at review.
- **D26** [2] The schema changes only through a migration committed in the repo; nothing alters it by hand. Why: a change made in place is lost when the database is built again from the migrations, and strands the rows already stored. Held by a test that builds an empty database from the migrations alone and finds its schema equal to the development database's, leaving out the schema's `jig development` comment (D19), which only the development database carries; at gate.
- **D23** [2] A migration that drops a table or column, or deletes rows, is marked with the owner's word, and a restore point is made first. Why: these cannot be undone by a second migration. Held by the hook, on the migration's text: a line `-- jig D23: <the owner's words, quoted and dated>; restore point <name>`; at commit.
- **D24** [2] (any hazard, or going public) Before exposure rises, the database has been restored once from its backup, and the date is recorded in the config. Why: a backup that has never been restored is a hope. Held by `jig release`; at release.

Interpreted: D2's view prefix follows the source's `abcv`. The owner's example, `<project>_customv_accounts`, puts the `v` before the last underscore; D2 reads that as the `v` closing the prefix.
Interpreted: D7 reads the source's "a cardinality of one on all _ID columns" as unique for primary keys and indexed for foreign keys.
Interpreted: D25 and D12's sentence on the pair's own tables are the stager's wording of what the owner answered. D25 sits with the shapes, out of number order, so no other rule is renumbered.
Interpreted: D16 is the stager's wording of a rule the owner accepted. D17 to D24 are the stager's, written at his request for privacy and security rules. He has seen them, asked about D18 and D19, agreed to D19 switching on with a hazard, and kept the hazards; he has not ruled on each.
Interpreted: every "Why" is the stager's, and so is each detail the owner's words in `data-standard.md` do not state: "never in `public`" (D1), "right after" (D6), the three shapes named and a spec's tables asked at once (D10), and the rule on `char1` (D15). The source's "unsigned" is dropped because PostgreSQL has no unsigned integers.
Interpreted: D26, "How a rule is held" and "Hazards and exposure" are the drafter's, so the ruleset cites no ruleset jig does not ship; the last two follow the staged code ruleset's words. D26 sits before D23, out of number order. D18 names the schema check as its holder, and runs at stop, for the same reason.
