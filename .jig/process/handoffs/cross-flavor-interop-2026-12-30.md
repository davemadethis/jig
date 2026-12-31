# Handoff: cross-flavor-interop

Commit: 4fcb2992d90c33e3e840f8f119d57c6a5fa0011f
Date: 2026-12-30
Spec: .jig/project/specs/cross-flavor-interop.md
Id: 01MANGK4ECZQZ76Q1HKEY4V10M
Partial: yes
Deferred: .jig/process/deferred/cross-flavor-interop.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Part 1 of the spec's four. Parts 2 to 4 (the reads, the writes, the docs guard) are not in it.

- A typed repo name finds the repo listed under exactly that name, else exactly that alias. A miss is refused and lists the names. A privacy token still finds its repo.
- A repo's trunk name, `head`, family name and `data.schema` are read from the config of whichever flavor it runs, on trunk.
- A family is whoever names the same head, on any flavor, in the privacy search too (the owner, 2026-12-30, in the spec's Decisions).
- `jig repos rename` of a repo on another flavor keeps its old names as aliases and doesn't write in that flavor's config.

What stops resolving: a name typed in another case than the listed one; and the name a repo's own config gives it, where that is neither its listed name nor an alias. Each is mended with `jig repos alias <repo> <alias>`, which now takes an alias that differs from the listed name only in case. A spelling without its punctuation never resolved; its refusal now lists the names instead of the near one.

What the commit hook and the push now let through that main refuses:
- The names of a repo whose trunk holds another flavor's config naming this repo's head: the owner's ruling.
- A name main's lookup matched to two repos. For example, the list holds `hall`, `porch` and `shed`; `porch`'s config names `hall` as its head, and `shed`'s config calls itself `porch`. In `hall`, main matches `porch` to both `porch` and `shed`, so it can't tell the family and refuses the text "porch". Exact lookup finds `porch` alone, which is in the family, so it passes. `shed` is refused in both.

## Done-when evidence
Items of the spec that part 1 builds:
- Exact lookup: `bash tests/smoke.sh repos`, `inbox`, `staging`, `designer`: another case, a config's own name and an alias of two repos are refused.
- Any flavor's config: `bash tests/smoke.sh repos families cites`: a member and a head on another flavor are in the family's line, `data.schema` is compared with that head's, and a cite is read on the trunk that flavor's config names.
- Families in the privacy search: `bash tests/smoke.sh privacy`: a repo on another flavor naming the same head passes; one naming another head or none is refused with its token; another family's name is refused in each state of its checkout the reviews found, but for the three deferred rows.

Runs, through `jig queue`:
- On 4fcb2992's files: `.jig/process/scripts/check.sh` rc=0; `bash tests/smoke.sh privacy repos families designer data links export_targets touches` rc=0, 410 passed, 0 failed.
- A comparison of the names main's `jig.py` and this one refuse, over 1,200 random states of two listed repos: more refused in 423, fewer in 22, no errors. Of the 22, 17 are the owner's ruling and 5 the exact lookup. It didn't generate the three states in the deferred file.

Sections last run before 4fcb2992, all passing then:
- `cites`, `export`, `family`, `pararepo`: on round 2's fixes, before the last two changes to how a repo's trunk config is chosen.
- `inbox`: on 1d5e5c36. `staging`, `grant`, `family_items`, `metarepo`: on 25be5fb7.
- `stored_paths`, `kinds`, `repo_waits`, `staging_batches`, `feedback`, `entries`, `rig`, `glossary`, `modules`: only on part 1's first commit, b5b0eba3.

Main failed 61 cases before c0a75a8c, in touches, privacy, designer, inbox, staging and export_targets: their test repos lacked keys that `jig repos add` requires.

Existing tests changed, all in `tests/smoke.sh`:
- `tests/smoke.sh § touches, designer, privacy, export_targets`: the configs of their test repos give `flavor`, `version` and `trunk` ← docs/interoperability.md § Declaration (c0a75a8c)
- `tests/smoke.sh § repos`: a repo listed under another name isn't found by its config's name ← docs/interoperability.md § Registry
- `tests/smoke.sh § repos`: a rename by case only keeps the old spelling as an alias; the next case's expected aliases follow ← docs/interoperability.md § Registry
- `tests/smoke.sh § repos`: an alias in upper case or without punctuation is refused, listing the names ← docs/interoperability.md § Registry
- `tests/smoke.sh § staging`: a target in another case is refused ← docs/interoperability.md § Registry
- `tests/smoke.sh § inbox`: the message to `AP` is to `ap`, and `inbox check` refuses `AP` ← docs/interoperability.md § Registry
- `tests/smoke.sh § inbox`: five cases removed: an alias, and a rename, equal to another checkout's board name; a board name and an alias differing only in case (two); a second clone sharing a board name ← docs/interoperability.md § Registry: a config's own name is no longer looked up
- `tests/smoke.sh § inbox`: a name two entries answer to is now one alias on both, with the refusal's new text; the staging case after it uses that alias ← docs/interoperability.md § Registry
- `tests/smoke.sh § inbox`: the checkout calling itself what another entry answers to gives the four keys ← docs/interoperability.md § Declaration
- `tests/smoke.sh § designer`: `APP` and `a_pp` are one case now, `APP` refused, listing app ← docs/interoperability.md § Registry

## Review
Round 1, review-work main...3c853ebc: 1 blocking (another family's name passed when its repo's checkout had no config out, or two), 2 should-fix, 2 optional; taken: 2 should-fix, 2 optional; deferred: 0
Round 2, review-change 3c853ebc..1d5e5c36: 1 blocking (the same, through a branch whose other flavor names another trunk), 1 should-fix, 1 optional; taken: 1 should-fix, 1 optional; deferred: 0
Round 3, review-change 1d5e5c36..4fcb2992: 0 blocking, 3 should-fix; taken: 0; deferred: 3, each fixed first in part 2

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/board.md — no change because it doesn't say how a repo's trunk name is read   (1 file)
- [x] docs/commands.md — no change because no command, action or flag was added, renamed or dropped   (2 files)
- [x] docs/decisions.md — no change because only a refusal's wording changed   (1 file)
- [x] docs/designers.md — no change because only a docstring changed in its code, and it doesn't say how a repo's name is matched   (2 files)
- [x] docs/family.md — no change because its three keys, the family's line and which names stay plain are as it says, on any flavor   (3 files)
- [x] docs/interoperability.md — updated   (2 files)
- [x] docs/messages.md — no change because it doesn't say how the repo a message names is matched   (2 files)
- [x] docs/privacy.md — no change because it says what is searched and how to answer a find, and both stand   (1 file)
- [x] docs/registry.md — updated   (2 files)
- [x] docs/staging.md — no change because it doesn't say how a target's name is matched   (2 files)

## Shared files changed
- `src/jig/registry/registry.py`, `src/jig/commands/main.py`: the exact lookup, its refusal, and aliases on a rename.
- `src/jig/board/board.py`, `src/jig/family/family.py`, `src/jig/family/names.py`: any flavor's config read on trunk, for the trunk name and the family.
- `src/jig/privacy/search.py`: the family it searches by, and which names a checkout's own config may let pass.
- `src/jig/designers/designers.py`, `src/jig/decisions/touches.py`: a docstring, and one refusal's wording.
- `docs/interoperability.md`, `docs/registry.md`, `CHANGELOG.md`, `rules-inbox.md`, `rules-staging.md`, `rules-repos.md`, and the repos, designer, feedback and relay skills: they said how a name was matched or whose config was read.
- `plugin/templates/jig/jig.py`: the build. `tests/smoke.sh`: the cases above.

## Test by hand
Nothing needs a person. To see it: `jig repos which <a listed name in another case>` is refused and lists the names, and `jig repos` shows a member on another flavor in its family's line.

## Left
- First in part 2: the three rows in the deferred file, with those three states added to the comparison and it run again.
- Part 2, the reads; part 3, the writes and the skills' dispatch; part 4, the docs guard.
