---
id: 01MA26XHVYJQ625RJK84VR3PVB
kind: spec
target: this
change: new
destination: .jig/project/specs/survey-page-paths.md
source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-survey-never-reads-page-against-code): "`jig survey` never reads a page against the code it describes"
joined-from: 01MA2X4QX4XVR1AY7026Q7XTFM
---
# survey-page-paths: survey lists each path a page names that no longer exists

Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-survey-never-reads-page-against-code): "`jig survey` never reads a page against the code it describes"
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-survey-never-reads-page-against-code.md)

## Intent
`jig survey` lists, per page, each backticked repo path the page names that doesn't exist on trunk, as a report, so a page that drifted from its code is found.

## Done when
- [ ] A page naming `src/gone.py` in backticks is listed by `jig survey` after the file is deleted, with the page and the line; a backticked command on the same page is not (smoke).
- [ ] It refuses nothing; the survey skill says what to do with a listed path (fix the page, or the code moved and the page follows).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `survey` smoke section pass while building.

## Out of scope
- Identifiers a page names (functions, classes): a pattern can't tell one from a word.
- Links: `link_targets` already checks them.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_survey`)
- `plugin/skills/survey/SKILL.md`
- `tests/smoke.sh` (`survey`)

## Alternatives considered
- A hook refusal: rejected, since a page may name a file a job is about to add. [assumed]

## Decisions
- Interpreted: a "repo path" is a backticked string with a `/` or a file extension that resolves under the repo root; anything else is left alone.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
