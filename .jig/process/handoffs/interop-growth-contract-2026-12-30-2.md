# Handoff: interop-growth-contract

Commit: 39b71d72ed5edbb65b51dbded03291e58243cbf9
Date: 2026-12-30
Spec: .jig/project/specs/interop-growth-contract.md
Id: 01MANGK5EEDWTG70YX95NP1B80
Replaces: .jig/process/handoffs/interop-growth-contract-2026-12-30.md
Deferred: .jig/process/deferred/interop-growth-contract.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-6 at medium

## Built
A Product folder section in `docs/interoperability.md`: what a reader may rely on in another flavor's
systems map, the shape and meaning of `layers`, `layer`, `check` and `frozen`, the export list and the
`export --check --json` result. It points at Cites and Links for dependence on another repo's text.
Differences in jig says jig has only `frozen` of the four. No code changed: jig's loader already ignores
unknown keys, and two new smoke cases hold that. Since the last note: synced with `unified-exports`, and the
page says what a reader of the export result must accept, an empty `file` and a check that prints no JSON.

## Done-when evidence
- The section, the four keys, and `cites` and `links` as the way to depend on another repo: `docs/interoperability.md` § Product folder and its bullet in Differences in jig, read by the reviews.
- Unknown keys ignored: the new `reading-list` case in `tests/smoke.sh` § systems and the new `links` case in § links, both passing. No jig command reads another repo's map (the spec's As built), so the invented keys are in each repo's own.
- `marketing/FEATURES.md`: the row is in the trunk checkout's file, which git ignores.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` on the tree of 39b71d72: rc 0.
- Sections run: `python3 .jig/jig.py queue -- bash -c '.jig/process/scripts/check.sh; … bash tests/smoke.sh systems links'` on 4a086acc, the sync: rc 0, 76 PASS, 0 FAIL (`grep -c '^PASS'` on its output). 39b71d72 changes only the page and the spec after it, and no smoke was rerun. The other sections, those `jig next` names among them, and the complete suite were not run.
- The export list and its result, against `src/jig/export/export.py` and `docs/export.md` as merged: every line matches, by reading; no export was run.
- No existing test changed.

## Review
- Round 1, review-work main...5dd53ad6: 0 blocking, 3 should-fix, 3 optional; taken: 1 should-fix, 3 optional. The other two are the hubnode's and change no text here: merging `unified-exports` first, and the `marketing/FEATURES.md` row.
- Round 2, review-change 5dd53ad6..7d04926b: 0 blocking, 1 should-fix (the same row), 1 optional; deferred: 1.
- Round 3, review-change 7d04926b..39b71d72, at tier 2, effort 3 as the hubnode asked for a page edit: 0 blocking, 0 should-fix, 0 new optional; deferred: 0.

## Fold-in
- [x] no code changed — nothing to fold in

## Shared files changed
- `docs/interoperability.md`: the section.
- `tests/smoke.sh`: two new cases.
- `CHANGELOG.md`: one line under Unreleased.

## Test by hand
Nothing to click: read the Product folder section.

## Left
Nothing. `unified-exports` is on main and synced here.
