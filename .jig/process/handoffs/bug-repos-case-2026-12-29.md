# Handoff: bug-repos-case

Commit: eaddb9fa49dc64c380fa4b8171bb69e420209dfb
Date: 2026-12-29
Spec: .jig/project/specs/bug-repos-case.md
Id: 01MAXYSCBDQ4CN79AJJZY8D639
Deferred: .jig/process/deferred/bug-repos-case.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`jig repos add` for a listed repo, its path given in another case on a disk that ignores case, updates the path and keeps the rest of the entry (designer folder, aliases). Under another name it leaves one entry, with both keys. One new function, `is_checkout` in `src/jig/registry/registry.py`, says whether an entry's checkout is a given folder, and `add`'s three comparisons use it.

## Done-when evidence
- One function, three comparisons: `grep -n is_checkout src/jig/commands/main.py` prints the import and the three uses in `add`.
- Added again in another case, `python3 .jig/jig.py queue -- bash tests/smoke.sh repos stored_paths`, exit 0: `PASS  repos add: the same name with the path in another case keeps the designer folder and aliases` and `PASS  repos add: another name with the path in another case leaves one entry, with both keys`. By hand, main's `jig.py` left `{'cased': ['path']}` and two entries in the same two cases. Not run: the test's line for a disk that tells case apart; the reviewer tried the behavior itself on such a disk.
- The existing rule, same run: `PASS  repos alias: add <name> <path> re-pointing a name takes none of the old checkout's aliases`, unchanged.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0; `repos`: exit 0, above.
- Sections run on c06be617, the last commit that changes code or tests: repos, stored_paths, help, slash_names, walkthrough, modules. Both runs exit 0, and only the spec changed after that commit.
- Existing tests changed: none.

## Review
Round 1, review-work main...c06be617: 0 blocking, 0 should-fix, 1 optional, 1 scope question; taken: 1 optional; deferred: the scope question's behavior, which the hubnode ruled stays as it is here.
Round 2, review-change c06be617..eaddb9fa: 0 blocking, 0 should-fix, 1 optional; taken: 0; deferred: 1.

## Fold-in
- [x] docs/commands.md — no change because no command, action word or flag changed, only which entry `add` takes for the same checkout   (2 files)
- [x] docs/registry.md — no change because it says nothing of how `add` matches a folder to an entry   (1 file)

## Shared files changed
- `src/jig/registry/registry.py`, `src/jig/commands/main.py`: the fix, and `plugin/templates/jig/jig.py`, their build.
- `tests/smoke.sh`: two cases added in `sec_repos`.
- `CHANGELOG.md`: one line under Unreleased, Fixed.

## Test by hand
On a Mac, with `JIG_CONFIG` naming a throwaway list: add a repo, give it an alias, add it again by the same name with its folder in another case, and run `jig repos`. The alias is still there.

## Left
Nothing.
