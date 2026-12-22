# Handoff: coordinator

Commit: c2e77f5d568cc5c864d740884787c06980a2ba77
Date: 2026-12-18
Spec: .jig/project/specs/coordinator.md
Id: 01MA26XHVMQZ9CSRXCTAJH7CEB
Replaces: .jig/process/handoffs/coordinator-2026-12-18.md
Deferred: .jig/process/deferred/coordinator.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
A family's coordinator as a jig role. `/jig:coordinator` (new) runs at two levels in one coordinator repo: its hubnode coordinates the coordinators, each subnode is one family's coordinator, settling by the family's type (mono: a staged decisions item in the metarepo; poly: one-on-one with each member's hubnode; meso: the private head's hubnode alone), keeping only its last snapshot in `families/<family>/`. `/jig:introduce` (new, owner-only) connects the sessions the owner tags; each side keeps the other's session id in `introductions.json` beside the repos list, and `jig repos` now prints that path. The hubnode skill sends a change crossing a family's repos to its coordinator; the subnode skill, `rules-jobs.md` and `rules-workflow.md` state the coordinator as the subnode with no job that works in the trunk checkout in its own folder. The S1 edit (420b29df, the grant sentence) was made after the first review-change and has its own review-change, 0 findings. The fold-in edits to `docs/jobs.md` and `docs/commands.md` came with the first note (1d4c9071); a clean sync of main followed (ab3329ae), then the coordinator skill's citation of `/jig:decision-cards` became `/jig:decide` (c2e77f5d), as cards-every-turn renamed it. This note replaces the first.

## Done-when evidence
- The kept practice (blind positions, one package, facts first, one reply each and two rounds, points tagged by what they rest on, product/project/process, owner's words quoted and dated): plugin/skills/coordinator/SKILL.md, Settling a change, steps 2-6.
- What was missing (rehearsal in a throwaway copy with hooks on, one decision card per hubnode, a point resting on an owner's question placed and left): Settling a change, steps 6-8.
- Two levels, one role; finds its family through `jig repos` and `jig family`; never writes code or edits a member: coordinator SKILL.md, the opening list, Your family, Never.
- By type, mono/poly/meso: coordinator SKILL.md, How you work, by the family's type; docs/metarepos.md, Settlements.
- The folder holds only the snapshot, rewritten in place, no repo state copied, read fresh at each start: coordinator SKILL.md, Your folder and Your family.
- Writes only its folder; messages only introduced sessions, no record, no `jig send`, never the owner's word but under a grant; one card per session: coordinator SKILL.md, Messages.
- `/jig:introduce` exists, owner-only, tags not searched, per-machine ids beside the repos list, a coordinator tags every hubnode, an archived session ends it, no host tag named: plugin/skills/introduce/SKILL.md. `jig repos` prints the path: smoke `PASS  repos: the list says where introductions are kept, beside it`.
- Under a grant (`jig grant --status` in each member, the owner's line quoted, rules and merges through each hubnode, never pushes, the return summary): coordinator SKILL.md, Under a grant.
- The hubnode sends a cross-family-repo change to the coordinator, asks for `/jig:introduce`, or offers a card: plugin/skills/hubnode/SKILL.md, A family change.
- docs/workflows.md, Coordinators, describes the role; both FEATURES rows are in the trunk checkout's marketing/FEATURES.md (the hubnode's, from the rows this job sent).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → exit 0 (at ebe03f11, at 1d4c9071 and at c2e77f5d).
- `python3 .jig/jig.py queue -- bash tests/smoke.sh help` → 7 PASS, 0 FAIL at c2e77f5d, after the sync and the rename.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh staging help repos` → 172 PASS, 0 FAIL at ebe03f11. Sections run: repos, staging, help, the ones this change's smoke edits and its jig.py line touch.

## Review
Round 1, review-work at 9ad21244: 2 blocking (B1 introduce not among the owner-only skills; B2 the FEATURES rows, the hubnode's) … taken: 4 should-fix (S3-S6), 2 optional (O7, O8); deferred: 1 (O9).
Round 2, review-change 9ad21244..ebe03f11: 0 blocking; earlier findings confirmed fixed … taken: 1 should-fix (S1, at 420b29df); deferred: 0.
Round 3, review-change ebe03f11..420b29df: 0 findings.
Round 4, review-change 420b29df..c2e77f5d, waived (docs-only, the hubnode read each line against the skill): docs/jobs.md, a family's coordinator as the one subnode with no job, working in the trunk checkout in its family's folder (plugin/skills/subnode/SKILL.md, The coordinator); docs/commands.md, `/jig:coordinator` beside `/jig:subnode` (plugin/skills/coordinator/SKILL.md, the opening list), and `jig repos` saying where `/jig:introduce` keeps introductions (jig.py `cmd_repos`'s `introductions:` line); plugin/skills/coordinator/SKILL.md, `/jig:decision-cards` → `/jig:decide` (the skill's new name on trunk). 0 blocking; deferred: 0.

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
- [x] docs/commands.md — updated: `/jig:introduce` under Across chats, `/jig:coordinator` beside `/jig:subnode`, and `jig repos` saying where introductions are kept   (6 files)
- [x] docs/data.md — no change because the one jig.py line prints a path in `jig repos` and touches no data format   (1 file)
- [x] docs/hooks.md — no change because no hook reads or writes the introductions file   (1 file)
- [x] docs/jobs.md — updated: a family's coordinator as the one subnode with no job, working in the trunk checkout in its folder   (3 files)
- [x] docs/metarepos.md — updated: Settlements, a mono family's settlement as a staged decisions item   (1 file)
- [x] docs/records.md — no change because no record, ledger or staged format changed   (1 file)
- [x] docs/workflows.md — updated: Coordinators, and the Roles line names the coordinator   (4 files)

## Shared files changed
- plugin/templates/jig/jig.py: `cmd_repos` prints `introductions: <dir>/introductions.json`, which the spec has `jig repos` print (Interpreted, accepted by the hubnode).
- tests/smoke.sh: the repos check for that line; `introduce` in the owner-only skill lists of `staging` and `help`.
- plugin/skills/hubnode/SKILL.md, plugin/skills/subnode/SKILL.md, plugin/skills/help/SKILL.md: the coordinator and /jig:introduce where the spec names them, and review findings S5 and B1.
- plugin/templates/jig/process/rules/rules-jobs.md, rules-workflow.md: one sentence each, the coordinator subnode exception (review S5).
- docs/workflows.md, docs/metarepos.md, docs/commands.md, docs/jobs.md: the role described, and the fold-in.
- plugin/templates/jig/process/rules/rules-docs.md is in the shares but untouched.

## Test by hand
In a scratch config, run `python3 .jig/jig.py repos` and see the `introductions:` line. In the Claude app, type `/jig:` and see `introduce` offered as a typed command; `/jig:coordinator` is a skill the model loads.

## Left
Nothing on this job. At sync: the coordinator skill cites `rules-repos.md` and `rules-export.md`, which families brings. The gate waits until grant merges (R8).
