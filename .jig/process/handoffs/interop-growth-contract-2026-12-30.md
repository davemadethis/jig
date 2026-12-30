# Handoff: interop-growth-contract

Commit: 7d04926b46d40c06c35d3f6b742e2ccca03ddab5
Date: 2026-12-30
Spec: .jig/project/specs/interop-growth-contract.md
Id: 01MANGK5EEDWTG70YX95NP1B80
Deferred: .jig/process/deferred/interop-growth-contract.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
A Product folder section in `docs/interoperability.md`: what a reader may rely on in another flavor's
systems map, the shape and meaning of `layers`, `layer`, `check` and `frozen`, the export list and the
`export --check --json` result. It points at Cites and Links for dependence on another repo's text.
Differences in jig says jig has only `frozen` of the four. No code changed: jig's loader already ignores
unknown keys, and two new smoke cases hold that.

## Done-when evidence
- The section, the four keys, and `cites` and `links` as the way to depend on another repo: `docs/interoperability.md` § Product folder and its bullet in Differences in jig, read by both reviews.
- Unknown keys ignored: the new `reading-list` case in `tests/smoke.sh` § systems and the new `links` case in § links, both passing. No jig command reads another repo's map (the spec's As built), so the invented keys are in each repo's own.
- `marketing/FEATURES.md`: open. The file is gitignored; the row's text went to the hubnode with the handoff message.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` on the tree of 7d04926b: rc 0.
- Sections run: `python3 .jig/jig.py queue -- bash tests/smoke.sh systems links` on the tree of 5dd53ad6, rc 0, 76 PASS, 0 FAIL (`grep -c '^PASS'` on its output). 7d04926b changes only the page and the spec, and no smoke was rerun for it. The other sections, those `jig next` names among them, and the complete suite were not run.
- No existing test changed.

## Review
- Round 1, review-work main...5dd53ad6: 0 blocking, 3 should-fix, 3 optional; taken: 1 should-fix, 3 optional. The other two are the hubnode's and change no text here: merging `unified-exports` first, and the `marketing/FEATURES.md` row.
- Round 2, review-change 5dd53ad6..7d04926b: 0 blocking, 1 should-fix (the same row), 1 optional; deferred: 1.

## Fold-in
- [x] no code changed — nothing to fold in

## Shared files changed
- `docs/interoperability.md`: the section.
- `tests/smoke.sh`: two new cases.
- `CHANGELOG.md`: one line under Unreleased.

## Test by hand
Nothing to click: read the Product folder section.

## Left
- Merge `unified-exports` first: the section describes jig's export list and check as that job builds them, and nothing on the board enforces the order. Then `jig sync` here.
- The `marketing/FEATURES.md` row, on main.
