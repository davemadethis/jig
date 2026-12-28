---
name: database
description: Model a PostgreSQL database to jig's data rules (rules-data.md) - schema and names, the owner's word on every new table, the dataset pair, roles and keys. Only for a repo whose jig config sets `data` - load it there before adding or changing a table, view, index, role or migration.
platform: PostgreSQL 15+ (the owner's apps run on Neon)
verified: false
sources:
- a senior database administrator's modeling rules, given by the owner 2026-12-08
---

If this repo holds `.claude/skills/database/SKILL.md`, read that instead and stop: it is the repo's own version (to make one, copy this folder there without this line).

<!-- Examples use schema `acme`, system `orders`. -->

## Set up once

- One database per app; a family's repos share one only on the owner's word (D25).
- `python3 .jig/jig.py schema setup` creates the schema named in the repo's config and marks it as the development database (D19). On a database that already holds tables it asks for `--existing`: run that only on the owner's word that this is the development database. Set the roles' `search_path` to it (`alter role <role> in database <db> set search_path to acme;`), so a name written without a schema lands there. The auth library's documentation says its migrations follow `search_path`; not yet tried here.
- Two roles: one owns the schema and runs migrations; the app's role gets `select, insert, update, delete` on tables and nothing else (D18).
- Connect with TLS, verifying the server.
- A library's tables (an auth library's) stay as the library makes them; list them in the config (D8).
- The repo's config: `data` with `schema`, `app_role`, `library_tables`, `migrations`, and `url_env`. `python3 .jig/jig.py schema check` reads the database at `$<url_env>` in the quick check.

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
- `char1`..`bool5`: empty typed slots. Each dataset uses the ones it needs and its view names them.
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
- Don't connect to staging or production from a session once the product holds private data. Use the development database or a branch of it (D19).
- Don't change the schema except by a committed migration (D26).
- Don't drop or delete in a migration without the owner's word and a restore point (on Neon, a branch), written on the line `-- jig D23: <the owner's words, quoted and dated>; restore point <name>`.

## Open

- Which system owns the dataset pair in a repo with several systems.
- What `foreign_key` holds for a dataset with no parent record, since it is `not null`.
