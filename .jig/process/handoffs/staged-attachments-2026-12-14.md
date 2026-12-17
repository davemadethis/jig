# Handoff: staged-attachments

Commit: 23a41979ab446f20cbf7cb8ba8e1fe46dfff67f7
Date: 2026-12-14
Spec: .jig/project/specs/bug-staged-attachments.md
Id: 01MA26XHYFET0R774Q6M8CEDV9
Scope: 1.0.0/release-0-21-1
Source: a repo on jig / 2026-12-11 (staged as feedback-2026-12-11-staged-attachments.md)
Deferred: .jig/process/deferred/staged-attachments.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
A staged doc `x.md` can carry its attachments in a folder `x/` beside it, and nothing is left behind.
`jig roadmap hold` tracks the folder with the doc, and `unhold` lets it go.
`jig staging resolve` moves it beside wherever the doc lands: a spec's into `specs/x/` in the same trunk commit, a new page's into a folder named for the page. Links into it are rewritten: inline, angle-bracket, reference-style, and the staging path.
`drop` removes it, and a forward carries it. A resolve that lands no doc is refused while the folder is there. The folder waits outside the tree while the commit runs, so a refused commit loses no file.
`is_spec` counts only a file directly in the specs folder.
`jig staging` lists a folder with no doc, and the hook refuses each tracked file in one by its real path.

## Done-when evidence
- hold stages doc and folder, the commit passes, no folder file read as an item: `bash tests/smoke.sh staging` → `PASS  attachments: roadmap hold stages the doc and its folder, and the commit passes, neither file in the folder read as an item`
- resolve to a spec moves `x/` to `specs/x/` in one commit, and the links resolve: `PASS  attachments: resolve to a spec moves x/ to specs/x/ in the same commit, and the doc's links still resolve`; the same for a folder made after the hold: `PASS  attachments: a held doc whose folder came after the hold resolves, the folder in the spec's commit, a reference link kept`
- a `.md` in `specs/x/` is no spec: `PASS  attachments: a .md in specs/x/ is no spec, only a file directly in the specs folder` and `PASS  attachments: a commit after the landing passes, specs/x/report.md read as no waiting spec`
- drop removes `x/` in the same commit: `PASS  attachments: drop of a held doc removes its folder in the same commit`, `PASS  attachments: a held doc whose folder came after the hold drops, the folder gone`, `PASS  attachments: drop of an unheld doc deletes its folder`
- a tracked folder with no doc is refused by the hook under its real path: `PASS  attachments: a tracked folder in staging with no doc of its name is refused by the hook, under its real path`
- `rules-staging.md` says what a staged doc's folder is and what happens to it: the new paragraph before `jig staging resolve <file>` lands it.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh staging` → 113 PASS, 0 FAIL, rc=0 (at 9b73c91)
- Sections run: staging (each round); holds, items, family_items, staging_batches, consolidate at 210ee2f for the `is_spec` change → 147 PASS, 0 FAIL

## Review
Round 1, review-work edcb849..f91be81: 1 blocking (B1: a held doc whose folder was never committed couldn't resolve, drop or forward); taken: 0 should-fix, 1 optional (O2, reference links); deferred: 1 (O1)
Round 2, review-change f91be81..25f42ad: 0 blocking; taken: 0 should-fix, 2 optional (N1, N2); deferred: 0
Round 3, review-change 25f42ad..23a4197: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 (O1, an empty temp folder after a refused commit)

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
- [x] docs/commands.md — updated: the hold line and the staging line name the attachments folder   (2 files)
- [x] docs/data.md — no change because the data rules read no staging or specs path   (1 file)
- [x] docs/hooks.md — no change because its pre-commit line says the hook runs the rules on what is staged, which holds; it lists no staging check by name   (1 file)
- [x] docs/jobs.md — no change because its one staging sentence (a branch writes the spec for a staged entry) still holds   (1 file)
- [x] docs/metarepos.md — no change because its staging sentences (files arrive and wait in a repo's staging) still hold; a forward now carries the folder too, which no sentence there contradicts   (1 file)
- [x] docs/records.md — no change because its hold, resolve and drop sentences still hold for the doc; the folder that goes with it is described in rules-staging.md and commands.md   (3 files)
- [x] docs/workflows.md — no change because its staging lines name the Feedback workflow and the family report, which this leaves as they were   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: hold, resolve, drop, forward, the `staging` list, the hook's new `attachment_rules`, `is_spec`
- `plugin/templates/jig/process/rules/rules-staging.md`: the attachments paragraph
- `plugin/skills/stage/SKILL.md`: where a stager puts attachments
- `docs/commands.md`: hold and staging lines
- `tests/smoke.sh`: the `attachments:` cases in `staging`

## Test by hand
In a scratch repo, stage `x.md` with a screenshot in `x/` and link it as `x/shot.png`. Hold it, commit, and run `jig staging resolve x.md`. The spec at `specs/x.md` should show the image, and `staging/` should be empty.

## Left
Nothing on this spec. Two optionals are in the Deferred file.
