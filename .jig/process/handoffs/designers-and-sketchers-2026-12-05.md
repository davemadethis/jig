# Handoff: designers-and-sketchers

Commit: c35f8f85e7020c4353cb39cc56ea3a4b02dada7b
Date: 2026-12-05
Spec: .jig/project/specs/designers-and-sketchers.md
Source: a product repo's design session / 2026-12-04 / the owner (staged as feedback-2026-12-04-designers-per-product.md): we need a way to add additional designers to repos for one or more hardware products in those repos
Source: a product repo's design session / 2026-12-04 / the owner (staged as feedback-2026-12-04-sketchers.md): Sessions that aren't the designer (with the responsibility to track the record and all that) but which can also come up with features and store files in their own sub-folders of each designer's folder
Deferred: .jig/process/deferred/designers-and-sketchers.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
A designer per product (`jig designer <repo> --product <name>`, `product_designers` on the repo's
entry, each with its own folder; no two pointers name one folder), designers for metarepos with a
pararepo designer's word standing over theirs on a product or repo ruling, and sketchers
(`jig sketcher <repo> [--product] --name <slug>`, a new `sketcher` skill started from a sentence)
writing in `sketches/<slug>/` of a designer's folder, marked by the designer in
`record/sketches.md`. `jig repos` prints a line per designer. Skills, `rules-inbox.md`
(Designers), docs and CHANGELOG say the same; the spec's Open line is the owner's "Ask me (a)".


## Done-when evidence
- Designers, metarepos, sketchers and marks (18 items): `python3 .jig/jig.py queue -- bash tests/smoke.sh designer` → 41 PASS, 0 FAIL at c35f8f8, one smoke line per item (the old "a metarepo is refused" line retired, as the spec says).
- Sketcher skill (no `disable-model-invocation`, no `<`/`>`; owner-only list unchanged): smoke `staging` and `help` → PASS at f62a59b ("only the skills that change the repo ... are user-only", "no skill description holds angle brackets", "help names every skill a person types").
- Sketcher and designer skill text, rules-inbox, stage, hubnode, help, repos, docs: in the diff (f62a59b, 95a57f4, c35f8f8).
- `grep -rniE "has no designer|designers stage to it|for one product repo" plugin docs` → nothing (rc 1).
- FEATURES.md row and riggers row: in the trunk checkout's (gitignored) `marketing/FEATURES.md`.
- CHANGELOG: three Added lines under Unreleased.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0 at c35f8f8.
- The by-hand item (a fresh session loads the sketcher skill from "you're the sketcher for the widget in fw"): not run; the owner's, after merge.
- Sections run: `designer`, `staging`, `help`.


## Review
Round 1, review-work main...95a57f4: 0 blocking, 1 should-fix, 2 optional; taken: 1 should-fix, 1 optional; deferred: 1
Round 2, review-change 95a57f4..c35f8f8: 0 blocking, 0 should-fix, 0 optional; taken: 0; deferred: 0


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
- [x] docs/commands.md — updated (`/jig:designer --product`, `/jig:sketcher`, `jig designer --product`, `jig sketcher`)   (7 files)
- [x] docs/hooks.md — no change because it says nothing of designers, sketchers or the repos list; the change to its files is only `jig designer`/`jig sketcher`   (1 file)
- [x] docs/jobs.md — no change because it says nothing of designers, sketchers or the repos list; the change to its files is only `jig designer`/`jig sketcher`   (1 file)
- [x] docs/metarepos.md — updated (Design sessions: a metarepo's designers, secondary, sketchers)   (4 files)
- [x] docs/records.md — no change because it says nothing of designers, sketchers or the repos list; the change to its files is only `jig designer`/`jig sketcher`   (2 files)
- [x] docs/workflows.md — no change because it says nothing of designers, sketchers or the repos list; the change to its files is only `jig designer`/`jig sketcher`   (2 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `cmd_designer`, new `cmd_sketcher` and helpers beside it, `cmd_repos`' list, the two parsers and dispatch.
- `plugin/skills/hubnode/SKILL.md`: one sentence appended to the inbox paragraph (the precedence).
- `plugin/templates/jig/process/rules/rules-inbox.md`: the Designers section only.
- `docs/commands.md`, `docs/glossary.md` (Designer, new Sketcher), `docs/metarepos.md` (Design sessions), `tests/smoke.sh` (`designer` section), `CHANGELOG.md` (three Added lines).


## Test by hand
In a fresh session, say "you're the sketcher for the widget in fw" (a repo with a widget product designer): it should load the sketcher skill and run `jig sketcher fw --product widget --name <slug>` itself.


## Left
Nothing on this spec but the owner's by-hand check above.

