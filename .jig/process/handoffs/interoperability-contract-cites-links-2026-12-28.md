# Handoff: interoperability-contract-cites-links

Commit: e8e93c7ac0f6e16a51f24a9e12cbe7a8f3143e51
Date: 2026-12-28
Spec: .jig/project/specs/interoperability-contract-cites-links.md
Id: 01MANGK4YBMFCDHTY6NDPA966D
Deferred: none
Review: tier 2, effort 3
Ran: claude-opus-5-6 at medium
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-6 at medium

## Built
`docs/interoperability.md` gains four sections: Cites, Waits, Moves and Links. Read-only JSON says what
`roadmap --json` adds and how a family's roadmap reads its members' states. `cites` and `links` join the
command surface, and Differences in jig says where jig departs from the new parts.

## Done-when evidence
- Sections in the page's form: the diff. `grep -n "/01" docs/interoperability.md` finds no item id after a slash; the wait form is `<repo>:<item id>`. The one repo path is `jig/docs/interoperability.md`, the cite the spec gives for pinning the contract.
- `cites`, `links`, `<repo>:<item id>`, `moved-from:`, the `roadmap --json` additions and the held row are each on the page. Each behavior was run in throwaway repos: cites stamped, behind, changed, missing its repo; `cites path`; `open` refusing a wait, and naming a repo not reached; `staging check` with and without the sender's half; `links` and `links --all`; `roadmap --json` with a member off the machine; and a repo of another flavor.
- `marketing/FEATURES.md` is gitignored: its row is in the report to the hubnode, which writes it after the merge.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0 on e8e93c7a.
- Test sections: `repo_waits cites links meta_docs page_contract`: 112 PASS, 0 FAIL, run just before 6abd20fd; only the page has changed since, and those sections don't read it. `repos data` and `staging export`, which `jig next` names: 101 and 161 PASS, 0 FAIL, on e8e93c7a.
- The spec names a `docs` smoke section. `bash tests/smoke.sh --list` has none; the sections above ran in its place.
- No existing test or check changed.

## Review
Round 1, review-work main...6abd20fd: 1 blocking (Differences in jig missed two departures: another flavor's `head`, and a No phase entry reading `unknown`), taken with a third of the same class; taken: 1 should-fix (evidence, this note), 0 optional; deferred: 0
Round 2, review-change 6abd20fd..f4e290a9: 0 blocking; taken: 2 should-fix (one sentence too wide; evidence, this note), 0 optional; deferred: 0
Round 3, review-change f4e290a9..e8e93c7a: 0 blocking; taken: 1 should-fix (evidence, this note), 0 optional; deferred: 0

## Fold-in
- [x] no code changed — nothing to fold in

## Shared files changed
None.

## Test by hand
Read the four new sections and the Cites, Waits, moves and links, and Read-only JSON bullets of Differences in jig.

## Left
Nothing on this job. The hubnode writes the `marketing/FEATURES.md` row after the merge.
