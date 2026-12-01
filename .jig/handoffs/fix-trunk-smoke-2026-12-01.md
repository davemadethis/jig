# Handoff: fix-trunk-smoke

Commit: 2dfa5b2536889d08ee95a7944c7a495ce1973d02
Date: 2026-12-01
Spec: .jig/specs/fix-trunk-smoke.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: no review: two test lines, waived by the owner 2026-12-01

## Built
The smoke cases trunk failed after records-and-ledgers, queue-machine-wide and systems-map merged on their touched sections pass again. Each was a test still expecting the old layout, fixed in the test; jig.py is unchanged. The seven stale cases:
1. board_split, "init: config.json holds the settings…": asserted stamp 16. records-and-ledgers raised `STAMP` to 17 without updating it. It now reads `jig.STAMP`.
2.-4. touches, "fold-in: a pararepo entry touching the metarepo's page gets a pair line…", "gate: conflicts with no resolution is refused", and "gate: answered narrows…": records-and-ledgers' `jig handoff` writes `deferred/<job>.md` beside the note. The case deleted only the note before handing off again, so the untracked deferred file made the second handoff refuse ("commit everything first"), and the two gate cases failed after it. The case now removes `deferred/lock.md` too.
5.-6. check_levels, "release: after check.sh --full and jig checked on trunk HEAD, it passes" and "release: --force still overrides the batch's owed check": queue-machine-wide's batch cases and records-and-ledgers' retro gate together. Jobs L to O each left a deferred file, and `tests/jrel.sh` wrote a retro only when none waited, so the release refused "no retro". They failed alone too, not only in a parallel set. jrel.sh's retro now names each waiting deferred file and deletes it, as a retro does.
7. roadmap, "migration: an older plugin's update refuses the folded repo…": grepped `^STAMP = 16` (records-and-ledgers' bump; found at review). It now matches the plugin's current `STAMP` line.

Also hardened, though it passed: update's split-board case asserted stamp 17, and now reads `jig.STAMP`. docmap's stale stamp-16 case was rewritten away on trunk by systems-map; the sync took trunk's side.

## Done-when evidence
Smoke sections run: there is no `init` section. Init's case lives in board_split, and board_split, touches, check_levels and release stood in for the spec's `smoke.sh init touches release`.
- Each failing case named with its cause and merge: under Built.
- The init stamp case agrees with `STAMP`: it reads `jig.STAMP`. records-and-ledgers' layout is stamp 17, which update's case also asserts now through `jig.STAMP`.
- touches, three cases: pass, test fixed (the code's refusal of a dirty tree is right).
- release, two cases in a large parallel set: they shared no state with another section. Their cause was the deferred files within check_levels itself. They pass in the 38-section set below.
- On 2dfa5b2: `python3 .jig/jig.py queue -- .jig/scripts/check.sh` gave `check rc=0`. `python3 .jig/jig.py queue -- bash tests/smoke.sh roadmap update board_split touches check_levels release` gave 442 PASS, 0 FAIL, `smoke rc=0`.
- On 7b55fe6, synced with main after systems-map: `python3 .jig/jig.py queue -- bash tests/smoke.sh systems next queue holders movein versioning page_contract decisions touches findings structure report_fixes cheaper_rounds boundary glossary release board_split rules metarepo merge_log homes supersede family update sync_buffer folders update_roles phase_types meta_docs check_levels ideas headings hardware removals sweep log_cites pin_bump` (38 sections) gave 1423 PASS, 0 FAIL, `smoke rc=0`.

## Review
- Round 1, review-work main...7b55fe6: 0 blocking, 1 should-fix, 2 optional. All three taken at 2dfa5b2: the roadmap migration case's stamp; update's split-board case reads `jig.STAMP`; the spec's `init` section named above.
- Round 2, the review-change of 2dfa5b2: waived by the owner ("Skip this review and merge"), recorded by the hubnode.
- Deferred: none.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] no code changed — nothing to fold in

## Shared files changed
- `tests/smoke.sh`: the seven stale cases' expectations, above.
- `tests/jrel.sh`: the smoke's release helper settles waiting deferred files in the retro it writes.

## Test by hand
Nothing: the change is to tests. The complete check before the release runs the whole suite on trunk.

## Left
None.
