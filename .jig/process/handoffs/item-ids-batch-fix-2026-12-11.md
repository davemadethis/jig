# Handoff: item-ids-batch-fix

Commit: 908d93788f2b171343e057fd7d5b9509fb05178b
Date: 2026-12-11
Spec: .jig/project/specs/item-ids-batch-fix.md
Deferred: .jig/process/deferred/item-ids-batch-fix.md
Review: tier 2, effort 2
Ran: claude-opus-5-5, effort unconfirmed: high was set after its first turn began

## Built
The 20 smoke cases the 0.21.0 batch check failed on 347f0af pass again. Each was a fixture that committed an item the old way; none was a fault in jig.py, so jig.py and CHANGELOG.md are unchanged.
- sync_buffer (sync, and 6 pointers cases that cascaded from it): spec s.md was inum'd on branch d4, where `jig item id` refuses, and the plain merge to main was refused, leaving SM mid-merge. Now it is numbered and committed on main before d4 branches.
- buffer_answered (withdraw ×4, answered P2, buffer cites): the Python step rewrote w.md whole and dropped its header, so the commit and the revert failed. It now replaces only the proposal line.
- init_old_board, removals, slash: the update fixtures committed unnumbered items; `byhand`, the release notes' hand migration, now runs before the update commit, as the other update cases do.
- family D (5): meta's move-in proposal held pd's No phase u and v by name. It now carries Delta alpha/x, and meta holds sx, u and v by pd's ids, as `jig move-in`'s proposal does.

## Done-when evidence
- Each of the 20 cases passes: `jig queue -- bash tests/smoke.sh init_old_board sync_buffer buffer_answered removals slash_names` → 111 PASS, 0 FAIL; `jig queue -- bash tests/smoke.sh family` → 51 PASS, 0 FAIL. Each fix is named above as a fixture; no jig.py fault was found.
- No case deleted or weakened: the diff is tests/smoke.sh +13 −6, every assertion unchanged (the round 1 review confirmed this case by case).
- `jig queue -- .jig/process/scripts/check.sh` → rc 0; `jig queue -- bash tests/smoke.sh pointers items family_items` → 64 PASS, 0 FAIL.
- Sections run: init_old_board, sync_buffer, buffer_answered, pointers, removals, slash_names, family, items, family_items.

## Review
Round 1, review-work d97fa9b..f8a4138: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 (O1, a comment's wording, by the hubnode).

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
- [x] no code changed — nothing to fold in

## Shared files changed
- tests/smoke.sh: the failing cases' fixtures live there.

## Test by hand
Nothing: the change is test fixtures only.

## Left
Nothing on this job.
