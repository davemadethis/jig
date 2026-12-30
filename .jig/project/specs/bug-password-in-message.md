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
- [seen] A line break in the password does it too: `Se<line break>cret/x` prints `"Se; cret<hidden>port"`, because `pg_reason` splits the message into lines before it hides anything.
- [seen] The cause: `PG_NAMED` hides from one quote mark to the next, on one line, so a quote mark or a line break inside the password ends the hidden part early.
- [seen] Two sets of 400 random passwords (capitals no message prints, parted by quote marks, slashes, percent escapes, backslashes, line breaks and the URL's own marks), the same with both tools: today's code printed part of 89 and 75 of them, the correction below of none, nor of 150 or more with psql in each of ten other languages. Both kept the reason of a refused connection, an unknown host and a failed sign-in.

## Done when
- [ ] Before it splits the message into lines, `pg_reason` hides each quoted text that is a piece of the URL, as written or percent-decoded, its quote marks with it. From each quote mark the text runs to the last later one that still leaves a piece of the URL between them, so a quote mark or line break inside is no end. Between `«` and `»`, one space at each end is left out, as French messages pad them; no other space is. Line breaks compare as Python's text mode reads them, and a socket's own `/.s.PGSQL.<port>` ending is left out. `PG_NAMED` then runs as now. Source: small-fixes, rounds 2 and 3
- [ ] With a stub `psql` printing what the real one prints for `postgresql://app:<password>@127.0.0.1:1/x`, no part of the password is in jig's output for `S3a"TAILx%zz`, `abc"TAILx/word`, `Secret/"`, `Secret/"S`, `SECRET/%22` and `Se<line break>cret/x`, nor for the French `jeton encodé en pourcentage invalide : « S3a"TAILx%zz »` (smoke, `data`). Source: the same
- [ ] A reason that quotes no piece of the URL prints as before, a failed sign-in with `%22` in the password included (smoke, `data`, with its existing cases unchanged). Source: the same
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh data` pass. The worker also runs those six URLs with a real `psql` where one is installed, and shows the output. Source: AGENTS.md

## Out of scope
- Refusing a malformed URL before connecting: the tools already refuse it, and their reason is what the person needs.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `pg_reason`, beside `PG_NAMED`
- `tests/smoke.sh`, or the tests by module: `data`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- Leave out the spaces at the ends of any quoted text: rejected because Russian messages then print part of a password. This reason is [assumed], from the review of this spec.
- Hide from the first quote mark to the last when the URL holds one: rejected because a valid password with `%22` in it, refused at sign-in, then prints "connection to server at" and no reason. Taken line by line, it also printed part of 40 and 41 of the same passwords, each with a line break in it. This reason is [seen].
- Hide each part of the URL that holds a quote mark, then run `PG_NAMED`: rejected because it takes the tool's own quote marks too, and printed passwords that are hidden today (`Secret/"`). This reason is [seen].
- Print no reason at all: rejected because the `data` section holds that the server's own reason is shown. This reason is [seen].

## Decisions
Interpreted: "a piece of the URL" in the first Done when line includes a list joined by commas, each part of it a piece of the URL: libpq gathers a URL's hosts, and its ports, into one list each and quotes the whole when a `%` escape in it is bad. Seen with psql 15: password `Se"A%zz,BQ:TT/x` printed `<hidden>A%zz,TT"`.

Interpreted: "however the URL is malformed" holds in every language by having `psql` and `pg_dump` print their own messages in English: jig runs both with `LC_MESSAGES=C`, and where `LC_ALL` is set, takes it out and gives its value to `LC_CTYPE`. Seen with psql 15 and pg_dump 15: Georgian prints a host with no quote marks, and with these variables both print English, whether `LANG` or `LC_ALL` asked for Georgian. A server's own words may still come in its language; they come after a connection, so they quote no piece of a malformed URL.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
