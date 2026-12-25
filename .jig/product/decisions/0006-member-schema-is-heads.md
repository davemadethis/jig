# 0006. A table is named schema.system_objects, and a family's member shares its head's schema

- **Date:** 2026-12-25
- **Status:** in force
- **Touches:** docs/data.md

## Context

A database administrator's rules, which the owner brought, put the project's name in front of every table. The owner has several product families, each with several repos. The owner, 2026-12-09: "we should define schemas as well, per-project with family projects (meta/para relationships in jig) sharing one schema name." The stager proposed the owning system as the table's prefix; he said he liked that and asked whether the two could combine as "schemaname.systemname_objectname.objectname_columnname".

A family is now any repos naming one head, a docs-only repo or not, and some hold no database. The owner, 2026-12-24: "Every repo with a database keeps a schema, members must match their head".

## Decision

Always, a repo's own table lives in the schema named in that repo's jig config and is named `<system>_<objects>` for the system that owns it; a member of a family with a database names the schema its head names. A member with no database names none, and isn't asked for one.

Interpreted: a view joins a `v` to the system prefix, `<system>v_<objects>`, after the administrator's `abcv`; the owner's own example put the `v` before the last underscore. A primary key is `<object>_id`, and the object's name goes in the key only, not in every column. The owner, 2026-12-09, of that last reading: "good fix".

## Consequences

Interpreted: these are the stager's.

- A table's name says which system's page and tests go with it.
- The repo's own tables never live in `public`, so each tool that makes tables must be pointed at the schema.
- The head names the family's schema even where it has no database itself: until it does, a member is refused one.
- A library's own tables keep the library's names and are exempt. The owner said yes to that exemption.

## Replaces

0005
