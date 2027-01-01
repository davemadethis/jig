# Handoff: cross-flavor-interop

Commit: 775fbef2d9c70dbfee4374b295de74ff589c87fc
Date: 2027-01-01
Spec: .jig/project/specs/cross-flavor-interop.md
Id: 01MANGK4ECZQZ76Q1HKEY4V10M
Replaces: .jig/process/handoffs/cross-flavor-interop-2027-01-01.md
Deferred: .jig/process/deferred/cross-flavor-interop.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Parts 3 and 4 of the spec's four, the writes and the docs guard. This closes the spec: part 1 merged as c40d5071, part 2 as ce358e51.

- `jig stage <file> --to <repo>` copies a file written anywhere, with its attachments, into that repo's staging folder, whichever flavor it runs, and sets the copy's `target`, its id and its destination under that repo's folder. A repo on another flavor takes it in through its launcher, `staging intake <file>`, whose refusal stands; where its trunk has no launcher the file is written there directly. `jig staging resolve` forwards the same way.
- Before anything is sent to a repo whose config says `public`, the file, its name and its attachments are searched for names that may not be there. The refusal gives the line and the kind, never the text.
- `jig staging check`, `resolve` and `stage` refuse a target with no flavor's folder, or none of its staging folder, saying what is missing.
- `jig delegate <repo> -- <command>...` runs trunk's copy of that repo's launcher, its process folder beside it, in that repo. Output and exit code are passed on. It is stopped after 600 seconds, saying what it started may still be running.
- `/jig:rig`, `/jig:decide` and `/jig:stage` say how to work in a repo whose folder is another flavor's.
- The commit hook refuses a new `.md` under `docs/` that the systems map doesn't name and that has no Invariants section, and a new one at the root that is no root document. The refusal says where a note and a report go. A page with no invariants goes in once the hubnode names it in the map on trunk and the job syncs.

## Done-when evidence
- Lookup by exact name, then alias; unknown keys kept; `/` paths: part 1, c40d5071. `bash tests/smoke.sh repos`.
- The dotfolder by the read-only look: parts 1 and 2. `bash tests/smoke.sh repos interop`.
- Staging across flavors, by launcher and by direct write, attachments and destination included: `bash tests/smoke.sh interop`, the `stage:` cases.
- A target with no dotfolder, or no staging folder, refused by `staging check`, `resolve` and `stage --to`: `interop`, the same; `/jig:stage` sends with `stage --to`.
- The envelope, waits, cites and family entries: part 2, ce358e51. `bash tests/smoke.sh interop`.
- `delegate`: `interop`, the `delegate:` cases, among them a command that writes, the time limit and `update --apply`. The three skills' dispatch is a paragraph in each, which no smoke case reads.
- The docs guard: `bash tests/smoke.sh homes`, the cases from "the hook refuses a new report under docs/" on. A layer folder has no code in jig yet, so the genre folder is the case.
- Rulesets, pages and skills: updated. `wc -w` on main and here: `rules-docs.md` 7466 and 7463, `rules-staging.md` 3409 and 3409. `marketing/FEATURES.md` is git-ignored and the trunk checkout's: its two rows are sent to the hubnode, not yet in the file.
- The quick check and the touched sections pass: below.

Runs, each through `jig queue`:
- 775fbef2: the check rc 0; `report_fixes`, 41 passed, 0 failed. Since ec0ead19 only that section's setup changes.
- ec0ead19 merged with main, the complete suite, run by the hubnode in the gate's checkout: 2,864 passed, 3 failed, all in `report_fixes`, from one setup line of this job's; they pass above.
- ec0ead19: `.jig/process/scripts/check.sh` rc 0. On the same files but for one sentence of the spec: `bash tests/smoke.sh homes python`, 132 passed, 0 failed.
- f16676d1: the check rc 0; `rules homes interop staging_batches python`, 271 passed, 0 failed.
- Its files but for one `mkdir` in `rules`: `rules staging hardware entry_globs`, 235 passed, 0 failed.
- Its source, before the last setup edits to those four sections: `r6_takes homes glossary decisions headings findings structure` with those four, 511 passed, 10 failed, all in those four; they pass above.
- Its source, before its setup edits: `survey update systems metarepo pararepo removals meta_docs page_contract boundary ideas_meta touches touches_terms owed tuneup rig_batch claims families`, no failure in these. `report_fixes` failed its three `R6 dotted` cases in that run, and wasn't rerun before the complete suite.
- 252fc640: the check rc 0; `interop staging_batches staging modules python`, 213 passed, 0 failed.
- e73840f8: `stored_paths kinds agents_lines feedback privacy rig rig_speed decide help slash_names walkthrough export export_targets release utf8 frozen no_check ideas waiting versioning repos` among others, 788 passed, 2 failed; both pass on b5d99688 (185 passed, 0 failed).
- Before e73840f8, with the same fixtures: `roadmap supersede entries close` among others, 878 passed, 1 failed, in `glossary`, which passes above.
Sections not named here are left to the complete check on main.

Existing tests changed, all in `tests/smoke.sh`:
- helpers `stage` and `ulog`: the shared page they write has an Invariants section ← spec, The `docs/` guard
- § rules, § staging: pages are flat with an Invariants section ← the same
- § r6_takes, § glossary, § headings, § owed, § entries, § close, § hardware (the G1 job's pages), § decisions (notes.md): a page committed through the hook has an Invariants section; in § glossary an expected line number follows ← the same
- § rules, § metarepo, § homes, § roadmap, § page_contract, § hardware, § glossary (README.md), § decisions (store.md), § findings, § headings (CHANGELOG.md): setup that adds an unmapped file runs with hooks off, as a file from before the rule ← spec, Out of scope (strays already on trunk)
- § metarepo (GLOSSARY.md), § entry_globs (DECISIONS.md), § r6_ints (the docs repo's shared page): there from the first commit ← the same
- § homes, "form: a lone unnamed folder page": it is on trunk and is changed, where it was added new, which the hook now refuses ← spec, The `docs/` guard
- § report_fixes, `R6 dotted`: the page is docs/a.md, flat with an Invariants section, and moves to docs/b.md; it was docs/a/a.md, alone in its folder ← the same
- § merge_derived: the derived and undeclared files are `.txt`, not new root `.md` ← the same
- § privacy: an unrelated file is other.txt, not a root other.md ← the same
- § staging, § repos: the target repos have a config and a staging folder ← spec, Done when (a repo without them is refused)
- § interop: the stand-in launcher passes its words on to hook.sh ← needed by the new cases

## Review
Rounds 1 to 12 are in the notes of parts 1 and 2.
Round 13, review-work of b5d99688: 2 blocking, both fixed in 252fc640: the stage skill asked for less access than its commands read, and `delegate <repo> -- update --apply` deleted that repo's templates. taken: 2 should-fix (the time limit's message; the FEATURES rows, sent to the hubnode), 0 optional; deferred: 1. Its three scope questions were ruled by the hubnode, 2026-12-31: one rule for every file under `docs/`, the root list kept and `not_docs` named in the refusal, and nothing for a launcher with no `staging intake`.
Round 14, review-change of f16676d1: 0 blocking. taken: 1 should-fix, in ec0ead19 (a file flat in `docs/` of a docs-only repo whose map lists no genres); deferred: 1.
Round 15, review-change of ec0ead19: 0 blocking, no findings.
Round 16, review-change of 775fbef2, blocking findings only: 0 blocking.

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
- [x] docs/commands.md — updated   (3 files)
- [x] docs/family.md — no change because how another repo's launcher is asked and run is in interoperability.md, updated   (2 files)
- [x] docs/hooks.md — updated   (1 file)
- [x] docs/interoperability.md — updated   (1 file)
- [x] docs/pages.md — no change because what the hook refuses by home is in hooks.md and `rules-docs.md`, both updated   (3 files)
- [x] docs/privacy.md — no change because it covers commits and pushes, and both stand; the search of a file sent to another repo is in staging.md, updated   (1 file)
- [x] docs/registry.md — no change because the list and what it says of a flavor stand; only the repos skill's words changed   (1 file)
- [x] docs/rig.md — no change because the picture and the cards are as it says; the skills gained a paragraph on a repo of another flavor   (2 files)
- [x] docs/staging.md — updated   (3 files)

## Shared files changed
- `src/jig/family/delegate.py` (new, with its line in `scripts/build_jig.py`), `src/jig/family/ask.py`: running another repo's launcher.
- `src/jig/staging/staging.py`, `src/jig/privacy/search.py`, `src/jig/commands/main.py`: sending a file, its search, and the two commands.
- `src/jig/pages/checks.py`, `src/jig/hooks/rules.py`: the docs guard.
- `docs/commands.md`, `hooks.md`, `interoperability.md`, `staging.md`, `rules-docs.md`, `rules-staging.md`, `templates/page.md`, `CHANGELOG.md`, and the rig, decide, stage and repos skills: they describe it.
- `plugin/templates/jig/jig.py`: the build. `tests/smoke.sh`: the cases above.

## Test by hand
Nothing needs a person. To see it: `jig delegate <repo> -- status` prints that repo's own status; a commit adding `docs/report.md` is refused, saying where a report goes.

## Left
- The FEATURES rows for parts 3 and 4 go into `marketing/FEATURES.md` in the trunk checkout, the hubnode's.
- The hook lets a new second rulebook, or a copy of jig's rules, into a genre folder; `jig survey` lists it. Deferred, for the owner's word.
- A repo whose launcher has no `staging intake` refuses every file sent to it: that flavor's to add.
