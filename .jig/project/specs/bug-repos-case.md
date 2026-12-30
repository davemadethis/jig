---
id: 01MAXYSCBDQ4CN79AJJZY8D639
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-repos-case.md
source: the hubnode, 2026-12-26
---

# Re-adding a repo with a path in another case keeps its entry

Source: the hubnode, 2026-12-26: a repo re-added to the repos list with a path that differs only in upper or lower case lost its designer folder. The owner, 2026-12-28: "stage a fix for the repos list bug in alpha/reported-fixes". The owner, 2026-12-28: "write the five retro fixes' specs now and build them after jig-modules".
Rests on: none

Build after `jig-modules`

## Intent
`jig repos add <name> <path>` for a repo already listed updates its path and keeps everything else its entry holds, on a disk that ignores case as on one that doesn't.

## Givens
Reproduced with a throwaway repos list at ac2d73eb, on a disk that ignores case.
- [seen] An entry with a designer folder and an alias, added again by its name with the path in another case, keeps only `path`: both are lost.
- [seen] The same path in another case under a second name leaves two entries for one checkout.
- [seen] The cause: `cmd_repos` compares resolved paths as text, and `resolve()` keeps the case that was typed. `os.path.samefile` says the two are one folder.
- [seen] Tried on a copy of `jig.py`, the correction below keeps both keys, and leaves one entry under the second name.

## Done when
- [ ] `add` in `cmd_repos` asks one function whether an entry's checkout is the folder given: the same resolved path, or, where both exist, `os.path.samefile`. All three of its comparisons use it. Source: the hubnode's report
- [ ] Added again in another case, by the same name, an entry keeps its designer folder and aliases; under another name, one entry is left, with both keys (smoke, `repos`; the two run where the test's disk ignores case, and say so where it doesn't). Source: the staged Intent
- [ ] The smoke case "repos alias: add <name> <path> re-pointing a name takes none of the old checkout's aliases" passes unchanged. Source: the existing rule
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh repos` pass. Source: AGENTS.md

## Out of scope
- The other places that compare two resolved paths: `add` is the one that writes an entry anew, so the one that drops its keys.
- Restoring a key already lost: it is in no file jig keeps.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `cmd_repos`
- `tests/smoke.sh`, or the tests by module: `repos`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- Compare the paths in lower case: rejected because on a disk that tells case apart, two checkouts would become one entry. This reason is [assumed].
- Keep the keys whenever the name matches: rejected because a name pointed at another checkout would bring the old one's designer folder, which the smoke case above forbids. This reason is [seen].

## Decisions
- Interpreted: "a repo already listed" is the same checkout. A name pointed at a different folder starts clean, as today.
- Interpreted: the new path is stored as typed, since the Intent says the path is updated, and adding the repo again from its real folder is the only way to repair a wrong spelling.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
