---
id: 01MAXYSA0FSQA15W1J8EVJ1BAC
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-password-in-message.md
source: the 0.24.0 retro, 2026-12-28
---

# No part of a database password in a message

Source: the reviews of the 0.24.0 jobs. The owner, 2026-12-28: "settle the 0.24.0 findings as listed".

## Intent

A failed connection prints no part of the password, however the URL is malformed.

## The findings

In the reviewers' words. Reproduce each on trunk before fixing it.

- **small-fixes**, round 2, optional: A password in the URL holding both a raw quote and a bad `%` prints its tail in psql's reason. Where: `plugin/templates/jig/jig.py`, `PG_NAMED`. Then: The URL is malformed twice over, and matching a quote inside a quoted text has no short rule [assumed]
- **small-fixes**, round 3, optional: The same password leak needs no bad `%`: a raw quote with an unescaped `/` prints its tail too. Where: `plugin/templates/jig/jig.py`, `PG_NAMED`. Then: Printed the same before round 2's fix; the reviewer ran psql 15 and pg_dump 15 on it, and found widening the row enough [seen]
