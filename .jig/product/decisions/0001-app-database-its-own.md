# 0001. An app's database is its own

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
