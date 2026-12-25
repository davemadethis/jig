# Handoff: record-and-handoff

Commit: 3bc70a9d5ebf336ba11e331d457c75ac83e3a9ae
Date: 2026-12-25
Spec: .jig/project/specs/record-and-handoff.md
Id: 01MA26XHVWVVKHNXBFHJNMYDNV
Deferred: .jig/process/deferred/record-and-handoff.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Designers and sketchers each keep a record and a handoff, told apart by one test. The owner types
`/jig:checkpoint` to bring both up to date. A sketcher may stage its own ready sketch on the owner's
word, and `jig designer` prints what it staged until the designer marks it.

## Done-when evidence
Commands, each through `jig queue`: `.jig/process/scripts/check.sh` rc 0; `claude plugin validate ./plugin`
"Validation passed", rc 0; `bash tests/smoke.sh designer help staging slash_names` rc 0, no FAIL. They ran on
the merge af2b716d; the commit after it only joins two `### Added` headings in `CHANGELOG.md`.

- The record-or-handoff test: designer skill, The record; sketcher skill, The record and the handoff. Read by the reviewer.
- A sketcher's `record.md`, ending with `## Change log`, and `handoff.md`: PASS "sketcher: --name ideas makes sketches/ideas/ with record.md, its Change log last, and handoff.md".
- Move handoff material out; handoff read first, then the record: both skills, Starting step 4 and the test's paragraph.
- Both commands create what is missing and overwrite nothing: PASS "leaves ideas' record and handoff as they were; --name ideas again creates nothing", and "--product with no --folder makes <parent>/fw-widget/ with its parts". Neither file is a sketch: PASS "record.md, handoff.md and hidden files are no sketch".
- The hand steps that divide `note.md`: `CHANGELOG.md`, Unreleased, Changed, for the release notes. No conversion code.
- `/jig:checkpoint` carries the owner's instruction word for word (the sentence searched for in the skill and the spec, one match each), the handoff line, and the five steps in order. PASS "help: /jig:help names every skill the plugin ships" and "help: the person-only list is the skills the specs name".
- Update points: designer skill, Keeping it; sketcher skill, The record and the handoff.
- A sketcher may stage: the sketcher, designer and stage skills and `rules-inbox.md`. `## Staged` lines: sketcher skill, Staging.
- `jig designer` prints a staged file, its target and date until the fourth mark: PASS "designer prints a file a sketcher's record lists under Staged", "the fourth mark, with the date listed, stops that line only", "one mark answers one line", "with every staging marked, designer prints none".
- `record.md` named wherever `note.md` was: no `note.md` left in `plugin/`.
- The feature rows: added to `marketing/FEATURES.md` by the hubnode during the job, as the worker sent them.

Sections run: designer, help, staging, slash_names.

## Review
Round 1, review-work to 479feffd: 0 blocking, 2 should-fix, 2 optional; taken: 2 should-fix, 2 optional; deferred: 0.
Round 2, review-change 479feffd..3bc70a9d, the sync of main included: 0 blocking, 0 should-fix, 2 optional; taken: 0; deferred: 2.

## Fold-in
- [x] docs/commands.md — updated   (6 files)
- [x] docs/data.md — no change because it says nothing of designers or sketchers   (1 file)
- [x] docs/hooks.md — no change because it says nothing of designers or sketchers   (1 file)
- [x] docs/jobs.md — no change because it says nothing of designers or sketchers   (1 file)
- [x] docs/metarepos.md — no change because it says only what a designer and a sketcher are for, which still holds   (3 files)
- [x] docs/records.md — no change because it says nothing of designers or sketchers   (2 files)
- [x] docs/workflows.md — no change because it says nothing of designers or sketchers   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: `sketches`, `sketch_marks`, `sketch_folders`, `print_sketcher_staged`, `cmd_designer`, `cmd_sketcher`.
- `tests/smoke.sh`: the `designer` section, and the owner-typed skill list in two places.
- `plugin/skills/stage/SKILL.md`, `plugin/templates/jig/process/rules/rules-inbox.md`: a sketcher may stage.
- `plugin/skills/help/SKILL.md`, `docs/commands.md`: the new skill.
- `docs/glossary.md`: the Designer and Sketcher entries.
- `CHANGELOG.md`: its lines under Unreleased.

## Test by hand
In a sketcher's chat, type `/jig:checkpoint`: it asks before quoting you, then writes `record.md` and `handoff.md`.

## Left
Nothing in the spec. `README.md` says the designer stages a ready sketch and doesn't say a sketcher may; the release brings it up from the notes.
