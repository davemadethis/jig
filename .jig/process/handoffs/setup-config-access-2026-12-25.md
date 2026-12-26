# Handoff: setup-config-access

Commit: 96d4ed3848d688fc3ed01376665264a50b55da65
Date: 2026-12-25
Spec: .jig/project/specs/setup-config-access.md
Id: 01MA26XHVXE525NMRH4C70X7T5
Deferred: .jig/process/deferred/setup-config-access.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
- `JIG_PATHS` (`<owner's path>=<its folder here>`, pairs separated by `;`) finds each path the repos list stores where this host keeps it, for every command that reads one. The list only ever holds the owner's own paths, whichever form was typed.
- A checkout or designer folder that can't be read is printed as unreadable with its stored path, never as `ortho`, `on request` or "nothing staged".
- `jig designer` and `jig sketcher` refuse to make a folder in place of one that isn't here, and `jig repos add` refuses to start a second list.
- `/jig:designer` and `/jig:sketcher`, Starting: asking for jig's config, a refused request, a shell that doesn't see the owner's folders, and the steps by hand. A sketcher never writes into another's folder.
- `jig.py` runs on Python 3.9 to 3.11 again. One line, on trunk before this job and in v0.23.0, stopped every command there, the reported host's 3.10 included. The spec's Given that it parses under 3.10's grammar used `ast.parse(feature_version=...)`, which accepts that line.

## Done-when evidence
Smoke ran through `jig queue`; each line names its section. `P` is a passing case.
- The translation: `stored_paths` P: kinds from the mounted checkouts with both paths and one line a mapping; `which` prints the stored path; flat mounts, whole folder names only; `designer` with and without `--folder` and `sketcher` make folders under the mount and leave no mounted path in the list (`cmp` for the sketcher); the read marks; `← here`, `inbox`, `staging resolve` and `repos add` in a mounted repo.
- Unreadable, and nothing made fresh: `stored_paths` P, run once where the stored path could be made and once under a folder that can't be written: every checkout `?` and `(unreadable here)`; pointer, default and sketcher exit 2 naming the stored path and `JIG_PATHS`, no traceback, list unchanged; the designer's facts say "not known"; `repos add` with no list exits 2 naming `JIG_CONFIG`.
- Paths that match, neither variable set: the existing `repos`, `designer`, `inbox` and `staging` cases pass, none edited.
- Tokens: `repos` P: with a key, each entry's token; with none, no token and `no_key_hint`'s line once.
- The setup: read in `plugin/skills/designer/SKILL.md` and `plugin/skills/sketcher/SKILL.md`, Starting, by the reviewer in rounds 1 to 3.
- The symptom, in a Cowork session: NOT RUN. It needs the owner (Test by hand).
- Python: `python` P: `jig.py` compiles on every Python from 3.9 found here; `repos`, `designer`, `sketcher`, `which` and `add` print the same on 3.9.6 as on the current one.
- `.jig/process/scripts/check.sh`: exit 0, at c85b7df0 or later; after it only skill text and one line of `tests/smoke.sh` could have changed.
- Sections run: `stored_paths`, `repos`, `designer`, `inbox`, `staging`, `pararepo`, `report_fixes`, `privacy`, `grant`, `cites`, `export`, `python`, `workflow`. The first `repos` run failed one case, the new token one, by the test's own mistake; fixed in 96d4ed38 and rerun, all passing.

## Review
Round 1, review-work main...9884ab07: 1 blocking (`jig.py` doesn't start before Python 3.12), 3 should-fix (a cloud session stopped at the first refusal; an older copy of jig could save the mounted path; an unreadable family repo wasn't said to be one), 2 optional. Fixed the blocking; taken: 3 should-fix, 1 optional; deferred: 1.
Round 2, review-change 9884ab07..c85b7df0: 0 blocking, 1 should-fix (a sketcher's rerun took its own folder for another's), 1 optional (ask only where the repo is in a family). Taken: both; deferred: 0.
Round 3, review-change c85b7df0..0b563ec4: 0 blocking, 0 should-fix, 1 optional. Taken: 0; deferred: 1.
Round 4, review-change 0b563ec4..96d4ed38 (one line of `tests/smoke.sh`): 0 blocking, 0 should-fix, 0 optional.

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
- [x] docs/commands.md — updated: `repos`, `JIG_PATHS`, `sketcher`   (3 files)
- [x] docs/data.md — no change because it covers `jig.py` for its own subject and says nothing of how a listed path is found   (1 file)
- [x] docs/hooks.md — no change because it covers `jig.py` for its own subject and says nothing of how a listed path is found   (1 file)
- [x] docs/jobs.md — no change because it covers `jig.py` for its own subject and says nothing of how a listed path is found   (1 file)
- [x] docs/metarepos.md — no change because it says how a family is declared and listed, not where a host keeps its checkouts   (2 files)
- [x] docs/records.md — no change because it covers `jig.py` for its own subject and says nothing of how a listed path is found   (1 file)
- [x] docs/workflows.md — no change because it covers `jig.py` for its own subject and says nothing of how a listed path is found   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: the translation and its readers; `privacy identity`, `grant` and `export` read the same list, so they go through it too.
- `plugin/skills/designer/SKILL.md`, `plugin/skills/sketcher/SKILL.md`: Starting, and the designer's Touches line on jig's config.
- `tests/smoke.sh`: the new `stored_paths` section (the spec wrote `stored-paths`; the other sections use underscores), a token case in `repos`, a compile case in `python`, and two assertions in `pararepo` and `report_fixes` whose message changed.
- `CHANGELOG.md`: a line under Added and one under Fixed. `docs/commands.md`: the `repos` and `sketcher` lines, and one for `JIG_PATHS`.

## Test by hand
The spec's Cowork check, with A1 to A6 answered: the owner's, after this job is released and the test repo updated, since it runs that repo's own `.jig/jig.py`. It was not run. The steps went to the hubnode with this note.

## Left
The Cowork check above. On trunk, the hubnode adds `stored_paths` and `plugin/skills/sketcher/**` to the metarepos system.
