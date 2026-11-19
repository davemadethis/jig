# Handoff: docs-structure-evidence

Commit: a91dbcb38df4c7bf9f0c89cf0dfe26bf16007c36
Date: 2026-11-13
Spec: .jig/specs/docs-structure-evidence.md
Source: jig hubnode side session (another repo survey), 2026-11-12, raised by the owner (staged as feedback-another repo-2026-11-12-update-leaves-old-contract-enforcers.md): docs tooling enforces the old shape, and nothing in jig noticed that another repo's 22 "part" pages may not be subsystems.
Review: tier 2, effort 2
Ran: claude-opus-5-5 at unknown

## Built
The only change since a715d71, whose note is `.jig/handoffs/docs-structure-evidence-2026-11-12.md`, is the sync with main at 003083b (merge-log-conversion and branch-log-old-side), in merge commit a91dbcb. Its one hand resolution is the UNITS line in `tests/smoke.sh`: main's `merge_log` section is kept whole, with `structure` added back after `homes`. Everything the job delivers is as that note's Built says: old-contract holders, page levels from evidence (`--levels`), structure maps, and "subsystem" for a docs level.

## Done-when evidence
- On a91dbcb: `bash tests/smoke.sh` gives 1093 PASS, 0 FAIL, rc 0, with `structure` 11 PASS and `merge_log` 20 PASS. `claude plugin validate ./plugin` passes, and so does `.jig/scripts/check.sh`.
- Each spec item's evidence (another repo before and after, this checkout's empty holder list, the redocument fixture's seed, the greps) is in `.jig/handoffs/docs-structure-evidence-2026-11-12.md`. The sync changes none of the code it ran.

## Review
- The hubnode reviewed the resolution with `git show --cc a91dbcb -- tests/smoke.sh`: main's merge_log section is kept whole, and `structure` is back in UNITS, nothing else. Review recorded at a91dbcb.
- The three adversarial review rounds, their fixes and the 11 DEFERRED rows are in `.jig/handoffs/docs-structure-evidence-2026-11-12.md`.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each Undefined entry on those pages has
     its own line: keep one answer, built, untouched or departed: <why>. Built means the
     entry is deleted from the page in this change. The gate refuses an unanswered line. An
     UNOWNED file has no page covering it: add it to docmap in the board, or say why it
     needs none. -->
- [x] UNOWNED plugin/templates/jig/jig.py — no page needed because its documentation is `plugin/templates/jig/RULES.md`, updated in this job (the subsystem definition, the levels and holders paragraph, and `jig survey [--json] [--levels]`). The sync brought main's own jig.py changes, which their own notes answer.

## Shared files changed
- `tests/smoke.sh`: the sync's UNITS-line resolution. This job's `structure` section sits beside main's new `merge_log` section, and both are in UNITS.
- The rest, and why this job touched each, are in `.jig/handoffs/docs-structure-evidence-2026-11-12.md`.

## Test by hand
- `bash tests/smoke.sh --list` names both `structure` and `merge_log`.
- The rest is as in `.jig/handoffs/docs-structure-evidence-2026-11-12.md`.

## Left
- Nothing on this spec. The DEFERRED rows are its follow-ups.
