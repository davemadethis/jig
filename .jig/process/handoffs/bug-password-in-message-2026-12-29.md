# Handoff: bug-password-in-message

Commit: ebc84c9a88c95d5b54012b0c3c4bd3a466569fbb
Date: 2026-12-29
Spec: .jig/project/specs/bug-password-in-message.md
Id: 01MAXYSA0FSQA15W1J8EVJ1BAC
Deferred: .jig/process/deferred/bug-password-in-message.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
- `pg_reason` hides each quoted piece of the URL before it splits the message into lines, so a quote mark or a line break in the password no longer ends the hidden part early. A quoted list of the URL's hosts or ports, joined by commas, counts as a piece.
- `psql` and `pg_dump` run with their own messages in English (`pg_env`: `LC_MESSAGES=C`, an `LC_ALL` value moved to `LC_CTYPE`).
- Two `Interpreted:` lines in the spec's Decisions say both.

## Done-when evidence
- Hiding before the split: `hide_quoted` in `src/jig/data/data.py`. Real psql 15 and pg_dump 15, random passwords, `fuzz2.py` in a scratch folder, 1000 runs a seed for three seeds, ten languages: no part of a password printed. The reviewer's own runs, 9092 and 834: none.
- The six URLs and the French message, with a stub `psql`: `PASS  schema setup: a password holding a quote mark, a bad percent escape or a line break is printed in no part, in French either`.
- A reason that quotes no piece of the URL: `PASS  schema setup: a sign-in refused with %22 in the password prints the server's reason`; the section's existing cases pass unchanged.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh data`: exit 0, 55 PASS (`grep -c ^PASS`).
- The six URLs with real psql 15, its reason through the built `pg_reason`: `S3a"TAILx%zz` gives `psql: error: invalid percent-encoded token: <hidden>`; `abc"TAILx/word`, `Secret/"`, `Secret/"S`, `SECRET/%22` and `Se<line break>cret/x` each give `psql: error: invalid integer value <hidden> for connection option <hidden>`.
- English messages: real psql 15 with `LANG` or `LC_ALL` set to `ka_GE.UTF-8` gives `could not translate host name <hidden> to address`; a sign-in refused by a throwaway local server still gives `FATAL:  password authentication failed for user <hidden>`. `PASS  schema setup, schema check: psql and pg_dump are told to speak English and keep the person's encoding, LC_ALL set or not`.
- Sections run on ebc84c9a: data, help, slash_names, walkthrough, modules. Not run: the full suite, and the sections of the systems that depend on data.
- Existing tests changed: none; three cases added in `tests/smoke.sh`, section `data`.

## Review
Round 1, review-work main..08e20a09: 1 blocking (a comma-joined list of hosts or ports was not hidden), fixed; 1 scope question (Georgian prints a host with no quote marks), answered by the hubnode and built as the English messages; taken: 0 should-fix, 0 optional; deferred: 1.
Round 2, review-change 08e20a09..ebc84c9a: 0 blocking, 0 should-fix; its 1 optional is round 1's, still deferred.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because it lists `jig schema`'s actions and flags, and none changed   (1 file)
- [x] docs/data.md — no change because it says only that a failed check says what it lacks, and nothing about hiding or the messages' language   (1 file)

## Shared files changed
- `src/jig/data/data.py`, and `plugin/templates/jig/jig.py` built from it: the fix.
- `tests/smoke.sh`: three cases in `data`.
- `CHANGELOG.md`: one line under Unreleased, Fixed.

## Test by hand
With `DATABASE_URL='postgresql://app:S3a"TAILx%zz@127.0.0.1:1/x'` and `psql` on PATH, in a repo that sets `data.schema`: `jig schema setup` ends with `invalid percent-encoded token: <hidden>`.

## Left
Nothing.
