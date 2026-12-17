# Handoff: retro-when-owed

Commit: 5e31b708348a7bc4fc4d981e7d15ff3c7a5757c0
Date: 2026-12-14
Spec: .jig/project/specs/bug-retro-when-owed.md
Id: 01MA26XHYDM3NYDMBQHZ14KVG4
Replaces: .jig/process/handoffs/retro-when-owed-2026-12-14-3.md
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
`jig release` waits on a retro only when there is something to settle: a file in `.jig/process/deferred/`, or, on a milestone, a workaround record. With neither, it releases with no retro file. A retro written anyway is held to the same per-item checks, and a milestone's `## Workarounds` section is required only when a workaround record exists. The refusal counts what waits. rules-release.md (Release, Retro), the retro and release skills, the retro template, jig.py's folder description, docs/commands.md and CHANGELOG Unreleased now say when a retro is owed.

## Done-when evidence
- No deferred file and no workaround record: a milestone releases with no retro — smoke `decisions: with nothing deferred and no workaround record, a milestone releases with no retro` PASS; a minor release with no retro is `decisions: release --minor makes v0.1.0 …` PASS (jrel writes no retro when none is asked for).
- One deferred file and no retro: refused, naming /jig:retro — `decisions: release refuses with a deferred file and no retro for its version, naming /jig:retro` PASS.
- Milestone with a workaround record and no retro: refused — `decisions: a milestone with a workaround record and no retro is refused, naming /jig:retro` PASS; a non-milestone with that record and nothing deferred releases — `decisions: a release that is no milestone, with a workaround record and nothing deferred, needs no retro` PASS.
- A retro written anyway is still checked — `decisions: release refuses while a deferred file waits that the retro doesn't name …`, `decisions: a milestone's release refuses while its retro has no ## Workarounds …`, `decisions: and while ## Workarounds has no line for a workaround record …` PASS; `decisions: a milestone's retro written anyway, with no ## Workarounds and no workaround record, releases` PASS.
- Rules, skills, docs say when a retro is required: rules-release.md Release and Retro, plugin/skills/retro/SKILL.md, plugin/skills/release/SKILL.md, plugin/templates/jig/process/templates/retro.md, docs/commands.md lines 34 and 116.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh decisions release` rc=0, PASS=68 FAIL=0 at 16b27a1.
- Test sections run: decisions, release (the retro gate's cases live in decisions).

## Review
- Round 1, review-work main..4e2cf23: 0 blocking; taken: 3 should-fix, 1 optional; deferred: 0. Should-fix: the jig.py folder description, the retro template's comment and rules-release.md Release still said every release has a retro, all three reworded. Optional: a smoke case for a milestone retro written anyway, added. The reviewer accepted the reading that `## Workarounds` is needed only when a workaround record exists.
- Round 2, review-change 4e2cf23..16b27a1: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0.
- 16b27a1..f7a2c49: no review: docs-only change, waived by the owner. The one sentence changed: docs/commands.md:116, "`python3 .jig/jig.py release` runs the repo's release and tags it, once the version's retro (`/jig:retro`) has settled the deferred findings, when any wait." It states `retro_problems`' branch in plugin/templates/jig/jig.py: with no retro file, no deferred file and no milestone workaround record, it returns no refusal.
- 5197f37..311ba61, the sync of main (pairs, then reported-fixes): no review: docs-only resolution, waived by the owner. The hand resolution in docs/commands.md keeps two sentences side by side. Line 116, this branch's: "`python3 .jig/jig.py release` runs the repo's release and tags it, once the version's retro (`/jig:retro`) has settled the deferred findings, when any wait." It states `cmd_release`, whose `retro_problems` refuses only while a deferred file or a milestone's workaround record waits. Line 117, main's: "`python3 .jig/jig.py pair` shows a [pair](workflows.md#pairs): …", unchanged from main. It states `cmd_pair`. Evidence at 311ba61: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh decisions release` rc=0, PASS=75 FAIL=0.
- 311ba61..5e31b70, the sync of main (production-host-hash, staged-attachments): no review: docs-only resolution, waived by the owner. The hand resolution in docs/commands.md keeps three sentences in a row. Line 116, main's, unchanged: "`python3 .jig/jig.py schema hash-host` reads the production database's host on standard input and writes its hash, …". It states `cmd_schema`'s hash-host. Line 117, this branch's: "`python3 .jig/jig.py release` … has settled the deferred findings, when any wait." It states `cmd_release` through `retro_problems`. Line 118, main's, unchanged: "`python3 .jig/jig.py pair` shows a [pair](workflows.md#pairs): …". It states `cmd_pair`. Evidence at 5e31b70: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh decisions release` rc=0, PASS=75 FAIL=0.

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
- [x] docs/commands.md — updated: line 34 (`/jig:retro` … waits for while any wait) and line 117 (… has settled the deferred findings, when any wait)   (3 files)
- [x] docs/data.md — no change because it doesn't describe the retro gate; the jig.py change is in retro_problems and one folder description   (1 file)
- [x] docs/hooks.md — no change because the hooks don't read retros   (1 file)
- [x] docs/jobs.md — no change because it doesn't mention the retro   (1 file)
- [x] docs/metarepos.md — no change because it doesn't mention the retro   (1 file)
- [x] docs/records.md — no change because lines 89-90 cover only a deferred file waiting, which still needs its retro   (4 files)
- [x] docs/workflows.md — no change because it doesn't mention the retro   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: `retro_problems` and the RETROS folder description.
- plugin/templates/jig/process/rules/rules-release.md: Release and Retro, the rule the owner changed (2026-12-14).
- plugin/skills/retro/SKILL.md, plugin/skills/release/SKILL.md: when the release waits on the retro.
- plugin/templates/jig/process/templates/retro.md: the closing comment (added to shares by the hubnode, e42fd74).
- docs/commands.md: lines 34 and 116.
- tests/smoke.sh: the retro gate's cases in `decisions`.
- CHANGELOG.md: one line under Unreleased, Changed.

## Test by hand
In a repo with no `.jig/process/deferred/` files, run `python3 .jig/jig.py release` with no retro: it releases. Add a deferred file: it refuses, naming /jig:retro and `1 deferred file wait`.

## Left
Nothing: the spec is built whole.
