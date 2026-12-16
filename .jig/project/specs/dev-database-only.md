# dev-database-only: D19 checks that a session's database is the development one jig set up

Source: the owner, jig hubnode session, 2026-12-16 (staged as dev-database-only.md)
Scope: 1.0.0/release-0-21-1

The owner, 2026-12-16: "I want jig to set up the database, and [the deployment tool] to host and deploy it. What achieves that?" Asked whether a development database differs from staging, and told staging goes with production (the deployment tool hosts it, deploys to it and holds its credentials) while jig sets up and checks only the development side: "This is the way to do it."

What it asks:
- D19's host check is positive: the database a session uses must be the development database (or a branch of it) that jig set up. Any other database, staging and production included, is refused, and jig never holds or hashes production's or staging's address.
- jig records the development database when it sets it up, somewhere untracked on the machine, never in tracked config.
- No 1Password, no key and no call to another tool: jig needs nothing from the deployment tool, and the deployment tool nothing from jig.
- With no development database recorded (CI, a fresh clone), D19's host check says it didn't run, and the rest of the check runs.

To find out before drafting: how jig's database setup records the development database today, and what D19's scan of tracked code becomes (for example, no database URL with credentials in it), in place of a search for the production host.

`privacy-tokens` removes the production-host hash first, so until this lands D19 has no host check.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
