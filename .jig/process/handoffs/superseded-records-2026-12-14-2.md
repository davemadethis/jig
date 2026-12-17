# Handoff: superseded-records

Commit: 267ca3da8494347e2cac95d0adda8c08a2ab82a5
Date: 2026-12-14
Spec: .jig/project/specs/superseded-records.md
Id: 01MA26XHZ7V95VPSR2W5ZK1F96
Replaces: .jig/process/handoffs/superseded-records-2026-12-14.md
Deferred: .jig/process/deferred/superseded-records.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
A superseded decision record is deleted, and git keeps it; M2 and `jig update` agree.
- M2 accepts deleting a record in the commit adding a record whose `## Replaces` names it, or in any later commit once its status names a successor on disk or in git's history (a chain leaves in one commit). A Replaces may name a record the folder once held (`records_in_history`, `git log -m`), never a number it has never held. An amended record (named by Replaces, in force) is still never deleted.
- `jig update` lists each record on disk whose status says `superseded by`: "D-NNNN is superseded by D-MMMM: remove it; git keeps it".
- `jig decision <n>` reads a deleted record from git, naming the record that superseded it (records_log reads the latest record naming a deleted one under Replaces as its superseder). A pararepo's pointer to a deleted record is named with its successor.
- The decisions README text, the rules (decisions, docs Homes, jobs R3, metarepo M2 row, pararepo), the decision template, the update, worker and stage skills, docs/records.md, docs/glossary.md, docs/commands.md and a CHANGELOG line say the same.


## Done-when evidence
- M2 accepts deleting A replaced by B (same commit, or later once A's status names B, B on disk or in history): `bash tests/smoke.sh decisions` PASS "superseded: git rm of 0001, its status naming 0002, commits", "superseded: a new record whose Replaces names 0003, with 0003 deleted in the same commit and no status edit, passes", "superseded: git rm of the chain's two records in one commit passes, and update then lists neither", "superseded: a record whose status names a successor already deleted is listed, and its git rm commits"; merge_log PASS "a later job deleting the superseded record 0002 passes".
- M2 still refuses a deletion no record replaces: PASS "decisions: a record deleted with no record replacing it is refused", "superseded: deleting 0002, which 0004 only amends (0002 in force), is refused".
- Replaces naming a deleted record passes, a never-held number is refused: PASS "superseded: a later record whose Replaces names deleted 0001 passes: git's history holds it", "decisions M2: Replaces naming a number the folder has never held is refused".
- Supersession needs no status edit; an amendment still amends: the 0003 case above; PASS "decisions: a record that names another under Replaces without superseding it reads as amending it in the README".
- `jig update` lists, `git rm` commits, the next dry run lists nothing: PASS "superseded: update's dry run lists 0001, superseded by 0002 and still on disk, to remove", "superseded: the next dry run lists no superseded record", "superseded: update lists both records of a chain still on disk". The single log's entries are no longer read by `superseded_kept`.
- `jig merge`'s README lists only records on disk, numbering reuses no number: PASS "superseded: jig merge's README lists only records on disk, and the next record takes 0009, reusing no deleted number".
- Rules, skill, docs, jig.py texts: edited (Built); `grep -rn "never deleted" plugin/ docs/` finds only the changelog's own line and redocument's cited-claim line.
- trim.md: the superseded_kept bullet and its reports' Source lines were already gone on trunk (809841f); this job dropped the 12-03 ruling's "drop the wrong remove line in trim" clause. update-1-0.md keeps the 12-04 report's other sections.
- marketing/FEATURES.md is gitignored, in the trunk checkout only: the row text is in the shared notes as superseded-records-features-row.md, for the hubnode. CHANGELOG.md: `## Unreleased` `### Changed` line.
- Sections run: `jig queue -- .jig/process/scripts/check.sh` rc=0; at 0738f1e the 80 sections `jig next` names, 2667 PASS 0 FAIL; at 3c37ec1 decisions supersede pararepo pararepo_commands pin_bump log_cites, 227 PASS 0 FAIL. tests/redocument-fixture.sh fails on main too (it copies plugin/templates/jig/docs-page.md, absent on main); tests/roadmap.py is a helper, no test.


## Review
- Round 1, review-work 5512aa2..0738f1e (ran at medium): 1 blocking (B1: a superseded chain couldn't leave: M2 refused deleting a record whose successor was gone, and update stopped listing it) fixed in 3c37ec1; taken: 1 should-fix (a test of a pararepo pointer to a deleted record), 1 optional (the six shared files in Touches); deferred: 0.
- Round 2, review-change 0738f1e..a494a5e (high): 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 (meta_citations follows no chain of deleted records).
- Round 3, a494a5e..267ca3d: no review: docs-only change, waived by the owner. The one sentence: docs/commands.md, `jig decision <n>`: "a deleted one is read from git, with the record that superseded it", stating `cmd_decision`'s branch for an id its folder no longer has (`removed_entry` returns the record whose Replaces names it, from `records_log`'s superseder for a deleted record), tested by "superseded: jig decision 1 reads the deleted record from git, naming the record that superseded it".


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
- [x] docs/commands.md — updated: `jig decision` reads a deleted record from git, with the record that superseded it   (4 files)
- [x] docs/data.md — no change because no line of it names decision records, M2 or Replaces   (1 file)
- [x] docs/hooks.md — no change because no line of it names decision records, M2 or Replaces   (1 file)
- [x] docs/jobs.md — no change because it says only that any job may add records, which still holds   (3 files)
- [x] docs/metarepos.md — no change because it says a decided idea's record is what to cite, and a deleted buffer claim's replacement, both still true; it states nothing on a superseded record staying   (3 files)
- [x] docs/records.md — updated: a record is deleted once replaced, git keeping it; the README lists records on disk; update lists one still on disk; `jig decision` reads a deleted one from git   (4 files)
- [x] docs/workflows.md — no change because no line of it names decision records, M2 or Replaces   (2 files)

## Shared files changed
- plugin/templates/jig/jig.py: M2 (`record_rules`), `records_in_history`, `superseded_kept`, `records_log`, `removed_entry`, `cmd_decision`, `meta_citations`, the README text and comments.
- tests/smoke.sh: new cases in sec_decisions and sec_supersede, three existing cases changed to match the new rule.
- Rules, the decision template and skills (rules-decisions, rules-docs, rules-jobs, rules-metarepo, rules-pararepo, decision.md, update, worker and stage skills): each stated the old rule.
- docs/records.md, docs/glossary.md, docs/commands.md: the pages describing records and `jig decision`.
- CHANGELOG.md: the Unreleased line. .jig/project/specs/trim.md: the superseded ruling's clause. The job's own spec: Done when and Touches, as the review asked.


## Test by hand
In a repo with a record superseded the old way (status `superseded by NNNN`, still on disk): `/jig:update` lists it under Repo files to review; `git rm` it and commit (the hook passes); `jig decision <its number>` prints it from git and names its successor.


## Left
Nothing on this job's spec. The hubnode applies the FEATURES row from the shared notes in the trunk checkout.

