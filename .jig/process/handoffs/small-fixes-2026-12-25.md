# Handoff: small-fixes

Commit: 0a245eb7220824f3779ee88885d22364a485ec5c
Date: 2026-12-25
Spec: .jig/project/specs/small-fixes.md
Id: 01MANH1A1DNY19V08V64YHZP3F
Replaces: .jig/process/handoffs/small-fixes-2026-12-04.md
Deferred: .jig/process/deferred/small-fixes.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Four faults the last two retros staged.
- The timed queue case waits for the run's own mark file, not for a token count that is also 0 before the block is granted.
- A failed `jig schema setup` or `jig schema check` prints no host or address: `pg_reason` prints every line psql or pg_dump wrote, with whatever stands in quotes, any word holding a digit or an inner dot or colon, and each host the URL names as `<hidden>`.
- The rig skill says "start only some of them" opens no pool, and which sessions start when.
- The privacy check reads each added line with its neighbours, at commit and at push, so a name one line break splits is refused. `jig privacy history --replacements` writes such a name as a pattern that matches across that one break.

## Done-when evidence
- Queue case: PASS "tokens: a run's block file holding 0 counts as no tokens", its assertion unchanged (smoke `queue`, at a2cd9e7d and at the sync 5ff0a287).
- Queue cause: a scratch copy with both delays, the case run ten times each way: new 10 of 10 pass; trunk's 3 of 10 fail (the spec says about half).
- Schema setup: PASS "a failed connection prints psql's reason, and neither the URL, its host nor the server's address" (the spec's three forms); PASS "psql's reason in another language, or in other words, prints no host or address either"; PASS "a URL that doesn't parse, or names its hosts beside the first, fails with psql's reason and prints no host".
- Schema check, beyond the spec's list: PASS "with the database unreachable it fails, giving pg_dump's reason and no host or address"; PASS "pg_dump's reason keeps every line, with a URL that doesn't parse too".
- Rig: `grep -n 'no pool' plugin/skills/rig/SKILL.md` prints one line, 117 when run at a2cd9e7d.
- Privacy, commit and push, file, line and token named: PASS "a name one line break splits is refused by the commit and the push, at the line it starts on", four cases: the added line above, the added line below, both added, broken at its own hyphen.
- Privacy, what passes: PASS "a name split over two unchanged lines never blocks, nor one whole on the unchanged line beside an added one, nor two sentences".
- `rules-workflow.md` and `docs/hooks.md` say it in the sentence on what is searched; `CHANGELOG.md`, Unreleased, has both Fixed lines.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at cf1fdf1d: exit 0.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh data privacy` at cf1fdf1d: exit 0, 133 PASS, 0 FAIL.
- Sections run: queue, data, privacy; merge_after_sync, inbox, spaces and autostart at 5ff0a287, for the first sync. `queue` was not rerun after 5ff0a287: no later commit of this job changes the queue or its section.

## Review
Round 1, review-work a2cd9e7d: 0 blocking; 3 should-fix (addresses printed in other languages and in other messages; a name broken at its own hyphen), taken; 4 optional: taken: 3 should-fix, 2 optional; deferred: 2, one of them closed in round 2
Round 2, review-work of the whole job at d779abe7: 0 blocking; 2 should-fix (the reason lost above the last line; a crash on a URL that doesn't parse), taken; 2 optional (a full stop joining two sentences; rare leaks), taken but for the password's tail: taken: 2 should-fix, 2 optional; deferred: 1
Round 3, review-change d779abe7..4f41f3f5: 0 blocking; 0 should-fix; 1 optional (the deferred password row is too narrow), added as a row: taken: 0 should-fix, 0 optional; deferred: 1

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because it states neither what a failed connection prints nor how the search or the replacements file spells a name
- [x] docs/data.md — no change because it says what the check reads and names, not what a failed connection prints
- [x] docs/hooks.md — updated: pre-commit's sentence says an added line is read with its neighbours
- [x] docs/jobs.md — no change because it describes neither the privacy search nor the schema commands
- [x] docs/metarepos.md — no change because it describes neither the privacy search nor the schema commands
- [x] docs/records.md — no change because it describes neither the privacy search nor the schema commands
- [x] docs/workflows.md — no change because it says nothing of what a partial wave starts, nor how a line is searched

## Shared files changed
- `plugin/templates/jig/jig.py`: the added-line search (`diff_lines`, `line_spans`, `staged_lines`, `sent_lines`), the replacements line, and `pg_reason`.
- `tests/smoke.sh`: cases in `queue`, `data` and `privacy`.
- `plugin/skills/rig/SKILL.md`: § 3, block 4.
- `plugin/templates/jig/process/rules/rules-workflow.md`: the first sentence of What a push may hold.
- `docs/hooks.md`: pre-commit's sentence.
- `CHANGELOG.md`: two Fixed lines.

## Test by hand
- With `$DATABASE_URL` naming a host that isn't there, `jig schema setup` gives psql's reason with `<hidden>` where the host stood.

## Left
- The replacements pattern as it is now was not run through git-filter-repo: round 1's reviewer ran the earlier `\s+` form, and it worked.
