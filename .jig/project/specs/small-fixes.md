---
id: 01MANH1A1DNY19V08V64YHZP3F
kind: spec
target: this
change: new
destination: .jig/project/specs/small-fixes.md
source: the owner, the v0.22.0 and v0.23.0 retros, 2026-12-16 and 2026-12-24 (four staged requests)
joined-from: 01MAMQ9S3T83JG0RHY17A1BWPS, 01MA26XHW5A7YTMH7F4RTXJNJ2, 01MA26XHW56B1S5B5V9QBGZNBV, 01MA26XHW573WCVR3N9M56GE5G
---
# small-fixes: four faults the last two retros staged

Source: the owner, jig hubnode session, 2026-12-24 (the v0.23.0 retro; staged as queue-test-waits.md): "stage one fix for both timed tests"
Source: the owner, jig hubnode session, 2026-12-16 (the v0.22.0 retro; staged as schema-setup-hides-ip.md): "dev-database-only: stage the IP fix"
Source: the owner, jig hubnode session, 2026-12-16 (the v0.22.0 retro; staged as rig-partial-wave-pool.md): "waves: stage the partial-wave wording"
Source: the owner, jig hubnode session, 2026-12-16 (the v0.22.0 retro; staged as privacy-check-split-lines.md): "pairs: stage the added-lines gap"

## Intent
A smoke case stops failing under load, a failed `jig schema setup` prints no address, the rig skill says which sessions a partial wave starts, and the privacy check finds a name that a line break splits.

## Done when

From queue-test-waits:
- [ ] In `tests/smoke.sh`, section `queue`, the case `tokens: a run's block file holding 0 counts as no tokens` writes its 0 only after the run's `jig queue --token -- true` has returned: the run's command touches a file next, and the case waits for that file in place of `upto … 'tokens 0'`. Its assertion is unchanged.
- [ ] The cause is shown gone: in a scratch copy with `time.sleep(0.2)` before `want = take_token(` in `cmd_queue` and `sleep 1` before the run's `--token`, the case passes ten times in ten. Trunk's case fails there about half the time.

From schema-setup-hides-ip:
- [ ] A failed `jig schema setup` prints neither the URL, its host nor the server's address, and still prints psql's reason (`password authentication failed …`). Smoke, section `data`: the stand-in `psql` fails with each of these on standard error, and the output holds none of the names or addresses:
  - `connection to server at "dev-17.db.example.test" (192.0.2.7), port 5432 failed: FATAL: …`
  - the same with an IPv6 address, `(2001:db8::7)`
  - `connection to server at "192.0.2.7", port 5432 failed: FATAL: …`, which a URL with `hostaddr` gives

From rig-partial-wave-pool:
- [ ] `plugin/skills/rig/SKILL.md` § 3, block 4, says what "start only some of them" starts: no pool. Each spec chosen is asked as block 5, a job of its own: its worker starts when it opens, and every later session when `jig next` names its step. `grep -n 'no pool' plugin/skills/rig/SKILL.md` prints that one line.

From privacy-check-split-lines:
- [ ] In a repo with a public remote, a commit is refused when a name the check looks for is split by one line break and at least one of the two lines is added. Smoke, section `privacy`, with another repo's two-word name: the added line above an unchanged one, the added line below an unchanged one, and both lines added.
- [ ] The pre-push check finds the same three in the commits it would send (smoke).
- [ ] The refusal names the file, the line the name starts on, and what to write instead, as for any find.
- [ ] A find counts across a break only when it crosses it, and a name split over two unchanged lines never blocks a commit (smoke).
- [ ] `rules-workflow.md` (What a push may hold) and `docs/hooks.md` (pre-commit) say a line is read with its neighbours, each in the sentence that says what is searched.

For the job:
- [ ] `CHANGELOG.md`, Unreleased, has a Fixed line for `jig schema setup` and one for the privacy check.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh queue data privacy` pass.

## Out of scope
- `grant: an --until grant is live until its time, then ends with reason time`, the other timed test the owner's words cover: commit 13edf9b2 already fixed it. The case sets its time a day ahead and reads no clock.
- The pool a whole wave starts, and the plan of one: `wave-plan` and `rig-embeds-wave-plan` build those.

## Touches
- `plugin/templates/jig/jig.py` (`schema_setup`; the added-line search: `commit_finds`, `staged_lines`, `privacy_scan`, `sent_lines`, `diff_added`)
- `plugin/skills/rig/SKILL.md` (§ 3, block 4)
- `plugin/templates/jig/process/rules/rules-workflow.md` (What a push may hold), `docs/hooks.md`
- `tests/smoke.sh` (`queue`, `data`, `privacy`)
- `CHANGELOG.md`

## Alternatives considered
- Queue: wait with `upto` on the listing the case asserts, the staged proposal. Rejected: the wait can end on the same early zero, before the run has any block, so the case can pass without testing a block file that holds 0. [seen: the token count goes 0, 1, 10, 0 as a run starts]
- Schema setup: hide only an address in parentheses. Rejected: with `hostaddr` in the URL, libpq writes the address in the quotes, where the host goes. [seen: psql 15]
- Schema setup: print no reason at all. Rejected: a wrong password and an unknown host need different fixes, and the reason is what tells them apart. [seen: psql's text for each]
- Privacy: join only the lines a commit adds, as the check did before `privacy-tokens`. Rejected: it is the gap the owner staged. [seen: the finding's words]

## Decisions
- `[seen]` Queue, the cause. The staged file assumed the listing read before the queue took in the emptied block file. It doesn't: the wait above the case matches the moment after the run takes its slot and before it is granted its block, when the count is also 0. The case then lists once, while the block is held. With the grant delayed by 0.1 to 0.3 seconds, trunk's case failed 7 times in 12, listing `tokens 10`, and the case as Done when has it passed 12 in 12.
- `[seen]` Schema setup, still there. Against a local server that refuses the password, `jig schema setup` printed `connection to server at "<host>" (127.0.0.1), port … failed: FATAL: …`. This settles the staged file's "libpq's format wasn't probed".
- `Interpreted:` (amended after reviews 1 and 2) whatever psql says, no host or address is printed, and every line it printed is, since the reason can stand above the last. The fix replaces with `<hidden>` everything in quotes, in any language's marks, every word holding a digit or an inner dot or colon (`pg_hba.conf` apart), and each host the URL names. `jig schema check` prints pg_dump's reason through the same function, since it printed the same address.
- `[seen]` Rig, still there: block 4 says "each then asked as below" and names no sessions. Only a whole wave's start opens the pool (§ 4, Start a wave).
- `[seen]` Privacy, still there, and wider than staged. The code that joined added lines went with the private-words list in `privacy-tokens` (5c83dc1c), so each line is now searched alone, and a name split over two added lines passes too. A full name in its usual capitals is caught by its first or last name alone. What passes is another repo's name of two or more words, and a full name in lower case.
- `Interpreted:` (amended after reviews 1 and 2) two lines are read as one with the break as a single space, or as nothing where a hyphen or underscore stands at it or a dot starts the second line (a dot ending the first is a sentence's), each line's own indentation dropped. A comment mark between the parts is not dropped, so that name is not found.
- `Interpreted:` `jig privacy history --replacements` writes a split name as a pattern matching across that one break, since a literal line would never match it.
- `Interpreted:` a split name is looked for in the lines of files, at commit and at push. The owner's words name "the added-lines gap", and the push already repeats the commit's search. Commit and tag messages, release notes and an export's files are searched one line at a time, as on trunk.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
