# Handoff: bug-docs-only-and-designer-folder

Commit: 8e9dd12a22a5756c76442e6060ebc226289e8b4d
Date: 2026-12-29
Spec: .jig/project/specs/bug-docs-only-and-designer-folder.md
Id: 01MAXYSB5B6S9HM8XBX0QX8F0J
Deferred: .jig/process/deferred/bug-docs-only-and-designer-folder.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
- Before the first release `jig release` makes, a docs-only repo's trunk is judged (M4) from the remote's copy of trunk, as this clone last saw it, and from the start where the remote has none. The remote is the one a plain `git push` goes to: the one trunk tracks, else `origin`, else the first listed.
- `has_database` in `src/jig/board/board.py` says a repo has a database: its config sets `data` and it isn't docs-only. `data_repo`, the survey and D24 read it.
- Without `--folder`, `jig designer` refuses, with nothing made, where a `JIG_PATHS` pair names the designer's own folder and it is missing.

## Done-when evidence
Sections run on the tree committed as 8e9dd12a: `python3 .jig/jig.py queue -- bash tests/smoke.sh metarepo data survey designer stored_paths report_fixes`: exit 0, 286 PASS (`grep -c ^PASS` of its output), no FAIL.
1. `metarepo`: PASS for a direct commit refused with no trunk on the remote; a published one no longer refusing a push after a merge; one not yet pushed refused by the push, the release and the push of a hand-made tag on it; origin read with another remote listed first and none tracked; the tracked remote read before origin, and the release passing.
2. `git diff main...8e9dd12a -- plugin/templates/jig/process/rules`: M4 in `rules-docs.md`, and `rules-release.md`, give both starting points.
3. `data`: PASS for the head with no survey line and no `rules-data.md`, and for its exposure rising with no D24 while money's gate still holds; the existing case of a member's schema against its head's passes.
4. `git diff main...8e9dd12a -- docs/data.md plugin/templates/jig/process/rules/rules-release.md`: both name a repo with a database, and The config says a docs-only repo has none.
5. `designer`: PASS for the missing mount refused with nothing made, and for the mount there taking its parts.
6. `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0; the smoke run above holds the four sections the spec names.
Existing tests or checks changed: none.
Not run: every other smoke section `jig next` names, and the complete suite.

## Review
Round 1, review-work main...8e9dd12a: 0 blocking, 0 should-fix, 2 optional; taken: 0 should-fix, 0 optional; deferred: 2.

## Fold-in
- [x] docs/board.md — no change because it describes the config and the map, and says nothing of which repos have a database   (1 file)
- [x] docs/commands.md — no change because no command, flag or skill changed   (1 file)
- [x] docs/designers.md — no change because it says where a designer's folder lives, not when one is refused; `docs/registry.md` says the refusal, and it now holds for this case too   (1 file)
- [x] docs/jobs.md — no change because it says nothing of a docs-only trunk's history   (1 file)
- [x] docs/pages.md — no change because the changed file is `rules-docs.md`, whose M4 the page doesn't restate   (1 file)
- [x] docs/release.md — no change because it says "a database has to have been restored", which is still so   (2 files)
- [x] docs/survey.md — no change because it names no database line   (1 file)

## Shared files changed
- `src/jig/jobs/docs_only.py`, `src/jig/board/board.py`, `src/jig/survey/survey.py`, `src/jig/release/release.py`, `src/jig/designers/designers.py`: the three fixes; `plugin/templates/jig/jig.py` is their build.
- `rules-docs.md`, `rules-release.md`, `docs/data.md`: the sentences the spec names.
- `tests/smoke.sh`: cases added at the end of `metarepo`, `data` and `designer`.
- `CHANGELOG.md`: three lines under Unreleased, Fixed.

## Test by hand
Nothing beyond the smoke cases.

## Left
Nothing.
