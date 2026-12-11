# 0004. The data standard is written for PostgreSQL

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
