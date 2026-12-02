# Handoff: bug-board-name-follows-registry

Commit: e3851429445c2ed8336cb615d79cd1855f1afcc0
Date: 2026-12-01
Spec: .jig/specs/bug-board-name-follows-registry.md
Source: another repo hubnode session / 2026-11-24 / the owner (owner) (staged as feedback-another repo-2026-11-24-board-name-follows-registry.md): The board kept `"name": "another repo"` in the repo's `.jig/config.json` until it was edited by hand. Also noticed: `jig repos` has `add` and `rename` but no way to remove an entry, so removing one meant editing repos.json by hand.
Source: another repo hubnode session / 2026-12-01 / the owner (owner) (staged as feedback-another repo-2026-12-01-repo-names-and-aliases.md)
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- A repo's listed name in `jig repos` is its name. `repos add` (both forms) and `repos rename` write it into the checkout's board `name` (and, in a metarepo, `meta.json`'s), on trunk only, staged for the owner to commit. The old name becomes an alias unless it differs only in case. Off trunk, nothing is written and a line names each file still on the old name. A file with unstaged edits is refused, named.
- `jig repos remove <name|alias>` deletes an entry and changes nothing in the checkout. The two refusals that used to send you to hand-edit repos.json now name it.
- A release's pin bumps and the staging forward match a pararepo's `para.json` `meta`, and a pararepo's own name in `pararepos`, by any name the metarepo answers to, case ignored, so an old name kept as an alias keeps pararepos working.
- `jig init --para --location` never writes in the metarepo. A typed name its entry doesn't answer to joins that entry as an alias, and the listed name stays.
- The registry keeps every key an entry holds (already true; now tested).

## Done-when evidence
All at e385142 (main e199d63 merged), through `jig queue`:
- `python3 .jig/jig.py queue -- .jig/scripts/check.sh` → rc=0.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh repos` → rc=0, 48 PASS, 0 FAIL. One line per Done-when item:
  - the fix fires: "repos add --name: the board takes the listed name, staged, nothing committed", "…the board's old name is an alias, and finds the checkout"
  - rename and rename back: "repos rename: the board follows, and the old names are aliases", "repos rename back: the entry's own name is never its alias"
  - alias leaves the board: "repos alias: the board is untouched"
  - the report's sequence: "repos: re-adding a moved checkout under a new name is refused, naming jig repos remove", "repos remove: deletes the stale entry, nothing in the checkout changes", "repos add after remove: the board's name is the new one, staged"
  - off trunk: "repos add off trunk: registered, the board unchanged, the line names its name and main"
  - remove: "repos remove: an unknown name exits 2 with the unknown-repo text", "repos remove: by an alias, it deletes the entry the alias names, and the board is untouched"
  - metarepo: "repos rename in a metarepo: board and meta.json take the name, both staged", "…the old name, as an alias, and the new one find the checkout"
  - pin bumps and forward after a rename and a case-only rename: "…a release still counts a pararepo citing the old name as its own", "…a forward into a pararepo citing the old name is accepted", "repos rename by case only: a release and a forward still count a pararepo citing the old case as its own" (twice). A negative run with the old compares put back failed these 4.
  - case only: "repos rename by case only: no alias added, and the name in any case still finds it"
  - unstaged edits: "repos rename: unstaged edits in the board refuse the write, naming the file; nothing is staged"
  - init --para: "init --para --location: a name the metarepo doesn't answer to becomes an alias of its entry, and nothing is written in it"
  - unknown keys: "repos: keys an entry holds that jig doesn't know survive add and rename"
  - the existing sec_repos observables, including "repos rename: the repo's own name still finds it": all PASS

## Review
- review-work of ea2dd2f: 1 blocking, 2 should-fix, 2 optional, all fixed at 3453b81. B1: the pin-bump and forward compares use `names_this_repo`. S1: `init --para` skips the board update. S2: the FEATURES rows. O1: the off-trunk line names the file. O2: unstaged edits refuse the write.
- review-change of 3453b81: 0 blocking, 1 should-fix, 2 optional. S1 (init --para renamed the metarepo's entry) and O1 (a pararepo's own name in `pararepos`, case ignored) fixed at e385142. O2 (`"this"` in this_repo_names) skipped on the hubnode's word: it can't happen.
- review-change of e385142: 0 blocking, 0 should-fix, 2 optional. Both deferred on the hubnode's word, rows in .jig/ledgers/deferred.md: an existing entry's `kind` isn't set by `init --para`, and forward's other two target compares stay case-sensitive.

## Fold-in
- [x] docs/commands.md — updated: the `/jig:repos` line adds `remove`, and says a listed name is written into the board on trunk, staged   (2 files)
- [x] docs/hooks.md — no change because it says nothing about `jig repos`, repo names or pararepo matching; the hooks are unchanged   (1 file)
- [x] docs/jobs.md — no change because it says nothing about `jig repos` or repo names   (1 file)
- [x] docs/metarepos.md — no change because its sentences on `init --para` and pin-bump requests still hold; it doesn't say how a pararepo's `meta` is matched, which is what changed   (3 files)
- [x] docs/records.md — no change because it says nothing about `jig repos` or repo names   (1 file)
- [x] docs/workflows.md — no change because it says nothing about `jig repos` or repo names   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: the repos commands, `board_follows`, the init --para registration, and the pin-bump and forward compares.
- plugin/templates/jig/process/rules/rules-inbox.md: the typed-name paragraph states the board rule and `remove`.
- plugin/skills/repos/SKILL.md: the board rule and `remove` replace "a rename is an alias in this list only".
- tests/smoke.sh: sec_repos cases.
- .jig/decisions.md: Unreleased Added and Fixed lines (shared on the hubnode's word).
- .jig/ledgers/deferred.md: the two deferred optionals.
- docs/commands.md: the `/jig:repos` line.
- marketing/FEATURES.md (gitignored, for the hubnode to apply on trunk): rows 142 and 143, as complete lines, are in the shared notes file `bug-board-name-follows-registry-features.md`.

## Test by hand
In a repo on main with a committed board, run `jig repos add repo --name other`. `git diff --cached` shows `.jig/process/config.json` with `"name": "other"`, and `jig repos` lists the old name as an alias. Then `jig repos remove other` drops the entry and leaves the checkout as it is.

## Left
Nothing on this job. FEATURES rows 142 and 143 wait for the hubnode to apply them on trunk.
