# Handoff: roles-help-holds

Commit: ca7582ce354c71478e80824211757a37a6e27bf2
Date: 2026-11-28
Spec: .jig/specs/roles-help-holds.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- role-names: the roles are drafter, investigator, worker, reviewer and checker, with skills to match;
  steps unchanged; old `roles` keys and `## Roles` lines are still read, and `jig update --apply`
  rewrites them and jig's retired AGENTS.md lines.
- help: `/jig:help`, the commands a person types, the phrases for the rest, and what the repo needs now.
- roadmap-holds: a scope is a container that holds staged docs and specs in order; No phase holds
  entries; `jig roadmap hold|unhold`; held docs tracked and kept in step by the hook (a `Scope:` line
  its holder doesn't hold is refused, naming the hold command); resolve and drop of a held file in one
  commit; states derived from entries (a scope holding a spec is taken); rig orders what's ready in a
  scope, then staged docs held then loose, then each No phase entry as one question (start it now or
  place it); `jig update --apply` converts 0.17 roadmaps (a taken scope holds its spec alone, an
  untaken one a doc of its text, waits on items kept as `No phase/<entry>`); a placed entry's waits
  follow it as `<phase>/<scope>/<entry>`; a moved page moves no scope, its `touches` re-pointed (bare,
  or as the move's pointer, checked on that repo's trunk); the pararepo sweep refuses, naming the
  proposal; the splitting rule is gone.
- bug-holds-record-readers: the investigator's correction for the job's third strike, with its
  readers inventory, and the drafter's line on listing a record's readers.

## Done-when evidence
- Every item, both specs: `python3 .jig/jig.py queue -- .jig/scripts/check.sh; echo "check exit $?"` printed `check exit 0` at ca7582c's code.
- role-names and help: `jig queue -- bash tests/smoke.sh workflow next svg help update_roles cheaper_rounds staging slash_names agents_lines role_line consolidate pararepo family_report rig_batch pin_bump designer inbox release` printed 538 PASS, 0 FAIL (c43a2dd's code; those parts unchanged since).
- holds, conversion, rulings 1a/3a, forks 4/5, rig order: `jig queue -- bash tests/smoke.sh holds holds_update rig rig_batch roadmap close family movein move moves staging roadmap_edit labels phase_types sweep next workflow consolidate pararepo metarepo` printed 939 PASS with 2 FAIL, both stale state expectations, fixed; then roadmap and labels printed 185 PASS, 0 FAIL (bda71c9).
- fork 2 and the bug spec's rounds: `jig queue -- bash tests/smoke.sh move rig rig_batch holds boundary movein family roadmap moves holds_update` printed 520 PASS, 0 FAIL (445ccaf); `jig queue -- bash tests/smoke.sh move rig family holds` printed 197 PASS, 0 FAIL, and `move` alone 81 PASS, 0 FAIL, at ca7582c's code.
- The complete suite is the checker's, at the gate.

## Review
The full reports are `.git/jig/notes/roles-help-holds-reviews.md`, rounds 1 to 7.
- Round 1, review-work at c43a2dd: 1 blocking (a moved scope landing in No phase as an old-shape item), fixed. Should-fix 1, 3, 5 taken; 2, 4, 6, 7 went to the owner and were built as his rulings 1a, fork 2, 3a and fork 4. Optional a, c, d taken; b, e deferred. taken: 7 should-fix, 3 optional; deferred: 2.
- Round 2, review-change c43a2dd..1db92c7: 1 blocking (a moved scope's held doc left behind), fixed. taken: 1 should-fix, 1 optional; deferred: 1 (O2, moot under fork 2).
- Round 3, review-change 1db92c7..c7bdb67: 0 blocking. taken: 1 should-fix, 1 optional; deferred: 2 (O1 help routing; O2, moot under fork 2).
- Round 4, review-change c7bdb67..70717e2: 2 blocking, strike 3; the investigator's bug-holds-record-readers spec took every finding with the owner's answers. taken: 3 should-fix, 3 optional; deferred: 0.
- Round 5, review-change 70717e2..9227598: 3 blocking (B1 self waits, B2 a No phase spec dropped from rig's graphs, B3 a proposal re-pointing another's sections), fixed on the owner's picks. taken: 4 should-fix, 4 optional; deferred: 0.
- Round 6, review-change 9227598..445ccaf: 0 blocking. taken: 1 should-fix, 1 optional; deferred: 4 (O2, O3, O4, O5).
- Round 7, review-change 445ccaf..ca7582c: 0 blocking, 0 should-fix. taken: 0 should-fix, 0 optional; deferred: 2 (O1; O2 folded into round 6's O4 row).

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
- [x] docs/commands.md — updated   (27 files)
- [x] docs/hooks.md — no change because it names the hooks and what they guard in general terms; the new refusals are rules-roadmap's and records.md's   (1 file)
- [x] docs/jobs.md — updated   (7 files)
- [x] docs/metarepos.md — updated   (2 files)
- [x] docs/records.md — updated   (12 files)
- [x] docs/workflows.md — updated   (14 files)
- [x] UNOWNED tests/roadmap.py — no page needed because it is the smoke suite's roadmap fixture helper, the repository's own tooling
- The owner's rulings both bug specs rest on: roles-help-holds' Decisions (2026-11-27 and 2026-11-28: the refusal naming `jig roadmap hold`; 1a; 3a; fork 4, "phase and scopes are just containers"; fork 2, "the page can move without any scope or roadmap item being affected"; rig's order, "get what's ready going then line up more"), and bug-holds-record-readers' Decisions (question 1 "option b then", question 2 "never both, but either should be offered", question 3 "add it in this job", rounds 5 and 6 "Yes, send both" and "Yes, both").

## Shared files changed
- plugin/templates/jig/jig.py: the roles, the holds records, their hook checks, commands, conversion, rig order and the move rules live there.
- plugin/templates/jig/rules/**, plugin/templates/jig/templates/**, plugin/templates/AGENTS.md: the renamed roles and the holds rules.
- plugin/skills/**: the renamed role skills, `/jig:help`, and the rig, hubnode, stage, update, drafter and investigator text.
- plugin/.claude-plugin/plugin.json: its description names the roles.
- scripts/roles_svg.py, assets/**: the roles diagram redrawn with the new names.
- docs/**, README.md, AGENTS.md: the names and the holds as the pages describe them.
- tests/**: the smoke sections for roles, help, holds, the conversion, rig and moves; tests/roadmap.py's fixture helper.
- .jig/decisions.md: the Unreleased Added, Changed and Breaking lines.

## Test by hand
- In a 0.17 repo: `jig update` then `jig update --apply`; `jig roadmap show` lists each scope's entries, and `/jig:rig` offers a scope's ready spec first, then staged docs, then each No phase entry as start-now-or-place.
- `/jig:help` in a jig repo and outside one names the right next command.

## Left
Nothing on this job. The findings not taken have their rows in `.jig/ledgers/deferred.md`.
