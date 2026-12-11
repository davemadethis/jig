# 0003. No table is created without the owner's word on its shape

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
