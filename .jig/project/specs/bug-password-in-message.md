---
id: 01MAXYSA0FSQA15W1J8EVJ1BAC
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-password-in-message.md
source: the 0.24.0 retro, 2026-12-28
---

# No part of a database password in a message

Source: the reviews of the 0.24.0 jobs (small-fixes, rounds 2 and 3). The owner, 2026-12-28: "settle the 0.24.0 findings as listed". The owner, 2026-12-28: "write the five retro fixes' specs now and build them after jig-modules".
Rests on: none

Build after `jig-modules`

## Intent
A failed connection prints no part of the password, however the URL is malformed.

## Givens
Run at ac2d73eb with psql 15 and pg_dump 15, on made-up URLs and a closed port.
- [seen] Password `S3a"TAILx%zz`: both tools quote it in their reason, and jig prints `invalid percent-encoded token: <hidden>TAILx%zz"`.
- [seen] Password `abc"TAILx/word`: jig prints `invalid integer value <hidden>TAILx<hidden>port"`. No bad `%` is needed.
- [seen] `”` and `»` in the password do the same. Of 13 URLs tried, 6 printed a tail, with each tool.
- [seen] The cause: `PG_NAMED` hides from one quote mark to the next, so a quote inside the password ends the hidden part early. `pg_reason` hides the whole URL and its known parts, but the tools quote pieces cut elsewhere.
- [seen] The correction below, tried on 18 such URLs with each tool, printed no part of a password, and kept reasons such as "Connection refused".

## Done when
- [ ] `pg_reason` first hides each part of the URL that holds a quote mark, split at `/ : @ ? & = ,`, both as written and percent-decoded, the longest first; `PG_NAMED` then runs as now. With a stub `psql` printing each tool text above, no part of the password is in jig's output (smoke, `data`). Source: small-fixes, rounds 2 and 3
- [ ] A reason that quotes no part of the URL prints as before: the `data` section's existing cases pass unchanged. Source: the same
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh data` pass. The worker also runs both URLs above with a real `psql` where one is installed, and shows the output. Source: AGENTS.md

## Out of scope
- Refusing a malformed URL before connecting: the tools already refuse it, and their reason is what the person needs.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `pg_reason`, beside `PG_NAMED`
- `tests/smoke.sh`, or the tests by module: `data`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- Widen `PG_NAMED` to hide from a line's first quote mark to its last: rejected because a line that quotes two things, such as a host and a user, loses the reason between them. This reason is [assumed].
- Print no reason at all: rejected because the `data` section holds that the server's own reason is shown. This reason is [seen].

## Decisions
None beyond the lines above.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
