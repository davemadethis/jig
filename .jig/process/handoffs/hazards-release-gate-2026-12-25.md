# Handoff: hazards-release-gate

Commit: 04ebe3caaeeac69ee448fa62040ec7698973a224
Date: 2026-12-25
Spec: .jig/project/specs/hazards-release-gate.md
Id: 01MANGK6EXS7HX5D3VW46B1YDW
Deferred: .jig/process/deferred/hazards-release-gate.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`jig release` refuses a first release until the config records `hazards` (`[]` counts) and `exposure`. When exposure rises, or a first release goes past the owner, each hazard has a gate: the privacy search over trunk's whole history for private data, credentials and any release to the public; D24 for a database; the owner's dated sign-off, in the new config key `hazard_signoffs`, for every hazard but private data. Cites rows, the assessment and the gates print in one list, in that order. `--force` gets past the gates alone among those, and the release commit names each one skipped.
A release's privacy refusal now names each find's place and kind, never its text; `jig privacy` shows the text.
A repo already released owes nothing until it records either key.

## Done-when evidence
- First release refused on a missing key, `[]` allowed; gates on a first release above the owner and on a rise, no matched text printed, the bypass in the release commit; the listed smoke cases: `python3 .jig/jig.py queue -- bash tests/smoke.sh release data privacy export` at 04ebe3ca → 203 PASS, 0 FAIL, exit 0. Sixteen `hazards:` cases call `jig release` directly, not through `tests/jrel.sh`.
- `rules-release.md` documents the gate: section Hazards and exposure; the file is under 200 lines.
- `marketing/FEATURES.md`: the row is in the trunk checkout (untracked there), updated by the hubnode.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at 04ebe3ca → exit 0.
- Sections run earlier, for the changed release wrapper, on the first commit's content (6902b91b) and not rerun since: decisions, cites; metarepo, staging, pararepo, pararepo_commands, entry_globs, sync_buffer, buffer_answered, pointers, removals (351 PASS); r6_takes, r6_ints, ledger_rows, report_fixes, feedback, homes, check_levels, family, family_report, meta_shape, roadmap, roadmap_edit, phase_types, waiting, versioning (572 PASS); ideas_meta, ideas_labels, supersede, touches, touches_terms, glossary, pin_bump, moves, move, movein, family_items, families, export, spaces (400 PASS); 0 FAIL in each.

## Review
Round 1, review-work b0ab7248..fc251cd1: 0 blocking; taken: 4 should-fix (credentials checked by nothing; matched text printed with a remote; a failed search outside the list; a shallow clone passing), 4 optional (the release skill, the `--force` note, a repo already released, the FEATURES row); deferred: 0
Round 2, review-change fc251cd1..04ebe3ca: 0 blocking, 0 should-fix; taken: 0; deferred: 4 optional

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
- [x] docs/commands.md — updated: `release --force`'s row   (2 files)
- [x] docs/data.md — updated: `hazard_signoffs`, D24 when going public, the pointer to the gates   (2 files)
- [x] docs/hooks.md — no change because it describes what a refused push prints, which stays as it was; only a release's refusal changed   (1 file)
- [x] docs/jobs.md — no change because it names neither a release nor the privacy search   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of what a release refuses   (1 file)
- [x] docs/records.md — no change because its Releases section describes the scripts a release runs, not its refusals   (3 files)
- [x] docs/workflows.md — no change because it names neither a release refusal nor the privacy search   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: the assessment, the gates, `hazard_signoffs`, and the release's privacy refusal.
- tests/smoke.sh: the `hazards:` cases in `release`; the D24, notes-file and decisions cases fitted to the gate.
- tests/jrel.sh: the release wrapper records an assessment where one is asked for, as it writes a retro.
- plugin/templates/jig/process/rules/rules-release.md, rules-data.md; docs/data.md, docs/commands.md; CHANGELOG.md: the gate, D24's wider reach, the `--force` row.
- plugin/skills/release/SKILL.md: the assessment and sign-off dates are the owner's to give.
- marketing/FEATURES.md: the row, by the hubnode.

## Test by hand
In a scratch repo with a release protocol, `jig release --version 0.1.0` refuses naming `hazards` and `exposure`. Record `["money"]` and `the public`: it refuses on the privacy search or passes it, and names money's missing sign-off. Date it in `hazard_signoffs` and it releases.

## Left
Nothing on the spec; four optionals in the deferred file. For the owner: credentials taking a sign-off beside the search is the hubnode's reading of the spec (its `Interpreted:` line), which the owner may overrule.
