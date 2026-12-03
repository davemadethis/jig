# Handoff: records-and-ledgers

Commit: 0193612b2b2f7f3ac8ef13c2b6146b7bb980543b
Date: 2026-12-01
Spec: .jig/specs/records-and-ledgers.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
Records and ledgers, built whole. The single log, the ideas file and the four ledgers become one file per item:
- decision records in `.jig/product/decisions/NNNN-<slug>.md`, with the README index `jig merge` writes;
- ideas in `.jig/product/ideas/`;
- workarounds in `.jig/process/workarounds/`;
- buffer claims in `.jig/project/buffer/`;
- deferred findings in `.jig/process/deferred/<job>.md`;
- retros in `.jig/process/retros/vX.Y.Z.md`.

Each one gets its template and hook rules. The release notes move to a root `CHANGELOG.md`.

`jig release` refuses until the version's retro settles every deferred file, and a milestone's retro also needs its `## Workarounds`.

`jig update` (STAMP 17, two runs) converts an older repo:
- the log, the ideas, the ledgers and the changelog, with an ADR folder keeping its numbers;
- `--merge-log` writes records.

Every reader works on the records:
- `log_entries`, peers, pair lines, touches, family, claims;
- moves, pin bumps, sync, `jig decision`, `reading-list`.

An old pointer (`<log> § D-NNN`, bare `D-NNN`) is read by number through one function, `old_records`. In a repo that renumbered past an ADR folder, the old log's title from git names the record. Same-title entries map in order (r5 B1, the owner). No text is added to a record to remember an old id (the owner at r4: no `Formerly:`).

## Done-when evidence
Smoke sections run while building, each through `jig queue`:
- **Worker 1** ran the suite section by section on the build (`records-and-ledgers-work.md` in the hubnode's notes folder).
- **Final code, a7c77fd to 0193612.** `python3 .jig/jig.py queue -- bash tests/smoke.sh log_cites pin_bump moves move pointers update merge_log decisions ideas_meta metarepo folders pararepo` gave 653 PASS, 0 FAIL, `smoke rc=0`.
- **Final code, the counter's sections.** `python3 .jig/jig.py queue -- bash tests/smoke.sh ideas ideas_fold ideas_labels ledger_rows workflow cheaper_rounds sync_buffer buffer_answered claims supersede release` gave 233 PASS, 0 FAIL, `smoke rc=0`.
- **check.sh.** `python3 .jig/jig.py queue -- .jig/scripts/check.sh` gave `check rc=0`.
- **The complete suite** is left to the gate's batch, under the owner's standing rule until the next release (gated --batch).

Per spec item. The quoted names are smoke cases, in their sections:

**Decisions**
- A record is its own file, from the template, at most one page:
  - "decisions: a record is its own file, numbered, with its fields and sections, and its commit passes";
  - "decisions: a job's record over one page is refused".
- A job writes `?-<slug>.md`, numbered at merge, never reused:
  - "decisions: jig merge numbers it 0003, renaming the file and rewriting the page's citation, in the merge commit";
  - "the merge commit's message lists each number it gave";
  - log_cites, "the next record is 0003, past the idea's old id".
- The hook's M2 checks: decisions M2 (status in heading, number, status words, missing section, Replaces naming no record, superseded with no later record, a successor whose Replaces doesn't name it), plus "a record edited anywhere but its status line is refused" and "a record deleted is refused".
- The README index:
  - "the merge writes the README, a row per record with its status";
  - "the README edited by hand is refused";
  - "a record that names another under Replaces without superseding it reads as amending it in the README".
- `jig decision`, `--page`, `reading-list --claims`:
  - "decisions: jig decision 1 prints the record and names the one that supersedes it";
  - "jig decision --page lists only the records in force touching the page";
  - "reading-list --claims lists a record's file as its home…".

**Ideas**
- Template and fields, numbered at merge, never reused:
  - "ideas: jig merge numbers the idea 01";
  - "an idea with no Question section is refused";
  - "a number is never reused: the next idea after deleted 01 and 03 is 04".
- Decided or dropped:
  - "ideas: decided: deleting it with the record whose Replaces names it and its last commit passes";
  - "ideas: dropped: deleting an idea with `Dropped idea NN: <reason>` in the message passes";
  - the refusal beside them.

**Workarounds**
- Template and fields: `plugin/templates/jig/process/templates/workaround.md`.
- The hook keeps comments and records in step:
  - "R7: WORKAROUND: in code without a workaround record is refused";
  - "R7: on a branch, jig rules finds a WORKAROUND: comment a commit with hooks off left without its record" (rules).

**Buffer**
- One claim a file, with its template: buffer P2 cases (sync_buffer).
- A change of mind:
  - "buffer P2: a change of mind deletes the claim and writes a new one whose Replaces names it";
  - "an open claim edited anywhere but its status line is refused".
- P2, release and sync:
  - "buffer: jig release with two open claims opens one metarepo proposal…";
  - "after the metarepo releases it, jig sync moves the pin and deletes B5 and B2 in one commit; B3 stays".

**Deferred**
- `jig handoff` writes `deferred/<job>.md`, and the note gets its `Deferred:` line:
  - "merge: A's and B's deferred files, written beside their notes, merge with no sync";
  - "C, its note and a deferred row in one commit after the review, merges with no second record";
  - cheaper_rounds' net-change cases;
  - the note template: `plugin/templates/jig/process/templates/handoff.md`.
- The old ledger moves whole: "ledger names: update moves the deferred ledger with git mv to the deferred file before records…" (ledger_rows), and log_cites, "a deferred file before records already there keeps its rows, and the old ledger's join it".

**Retros**
- The retro step writes `retros/vX.Y.Z.md`: `plugin/skills/retro/SKILL.md` § Before a release, and `templates/retro.md`.
- The release refuses with no retro, or with an unnamed deferred file:
  - "decisions: release refuses with no retro for its version, naming /jig:retro";
  - "release refuses while a deferred file waits that the retro doesn't name, data.md no name for a.md".
- A milestone's `## Workarounds`:
  - "decisions: a milestone's release refuses while its retro has no ## Workarounds, naming the section";
  - "and while ## Workarounds has no line for a workaround record, naming it".

**The changelog**
- "decisions: init writes CHANGELOG.md…";
- "release --minor makes v0.1.0, naming CHANGELOG.md's Unreleased for it";
- "a commit editing a line under ## v0.1.0 in CHANGELOG.md is refused";
- R3: "any job adds lines to CHANGELOG.md", "a job rewriting a CHANGELOG.md line is refused";
- M3 in the metarepo section.

**Handoff template**
- The `Replaces:` line, the per-round line, the smoke-sections line and the `Deferred:` line are in `plugin/templates/jig/process/templates/handoff.md`.
- workflow: "handoff: the note carries the review's tier, effort and what it ran on".

**The update and families**
- The conversion (update, log_cites, merge_log):
  - "log cites: the conversion rewrites a § D-001 citation as its record and the log named whole as the folder";
  - the IB, IA, IS and MC cases;
  - the ADR folder, with a fixture holding both: "log cites, renumbered: a bare old id names the log's record and the idea, not the folder's 0001 and 0002", "after --merge-log writes the folder's 0001, the citation still names 0004";
  - same-title: "log cites, one title twice, renumbered: D-001 names record 0004 and D-003 record 0005".
- Pararepos cite records by path, and a pin bump rewrites `§ D-NNN` (pin_bump):
  - "pin bump, renumbered: NR's release asks RR to rewrite D-001 as record 0004's path and D-002 as its idea's, never the folder's 0001";
  - "a record superseded after the conversion sends the old pointer to its successor's path";
  - folders release: "R is asked to rewrite D-002 as its successor's path, record 0003".
- `--merge-log` writes records (merge_log):
  - "merge-log records: init beside a folder of decision records writes CHANGELOG.md and no records of its own";
  - "adr-tools' layout in doc/adr and MADR's in docs/decisions list as record folders".

**Every part**
- marketing/FEATURES.md: both rows (records and ledgers; the retro gate) are in the trunk checkout. `marketing/` is gitignored, so the hubnode keeps them; r1 confirmed both, each with a why.
- Rules, skills, docs, README: r3 swept them for log text and found none outside update's conversion (r2 B3 fixed). The rules text for old ids was rewritten at r4, with no `Formerly:`.
- check.sh and the touched sections, as above.

## Review
- Round 1, review-work main...c320e45: 5 blocking, 2 should-fix, 3 optional (strike 1).
  - Taken: B1 ADR numbering, B2 the retro gate's smoke cases, B3 PROCESS_PATH, B4 old-log citations, B5 stale text, S6 retro substring, S7 R7 against trunk, O8 before-records, O10 Touches.
  - Deferred: O9, the idea-decided check against the idea's last commit.
- Round 2, review-change c320e45..52f2af1: 3 blocking, 0 should-fix, 1 optional (strike 2).
  - Taken: B1 renumbered ids resolved to the wrong record, B2 another repo's pointer read as this repo's own, B3 log text left in rules, docs and skills.
  - Deferred: O1, the pin bump listing a superseded record's citation twice.
- Round 3, review-change 52f2af1..c2c61d3: 1 blocking, 1 should-fix, 2 optional (strike 3). This started Bug: `.jig/specs/bug-records-and-ledgers.md`, the root cause being one old-id map read by every reader, with the counter counting the old sequence.
  - B1 (an idea's old id reused) and S1 (`ideas.md` as process) were taken in the bug's fix round, and O2 and O3 with them.
- Round 4, review-change c2c61d3..84e40d9 (the bug role's fix round): 1 blocking, 3 should-fix, 2 optional. A fresh worker took it from the investigator's brief, under the owner's rulings.
  - No `Formerly:` anywhere: old ids resolve by number, with git history for a renumbered repo.
  - Taken: B1 (a pararepo's old pointer into a converted metarepo is a rewrite to the record's path, followed to its successor), S1 (no bare-id listing in records or ideas), S2 (only `D-1` to `D-999`), S3 (assumes `D-`; removing `decision_prefix` is its own staged spec), O1 (the smoke message).
  - O2 was dropped by the owner.
- Round 5, review-change 84e40d9..a7c77fd: 1 blocking, 2 should-fix, 2 optional (worker 2's strike 1). All taken on the owner's rulings:
  - B1: same-title entries map in chronological order;
  - S1: no `§` listing in records or ideas;
  - S2: no old log in history means no old ids, and the pointers fixture got an old log;
  - O1: one docs line, commit a title change before converting.
  - O2 was dropped by the owner.
- Round 6, review-change a7c77fd..0193612, after the clean sync 48e3d72: 0 blocking, 0 should-fix, 1 optional.
  - Deferred: O1, the same-title swap when a shifted number equals the other id.
- Deferred: 3 rows in `.jig/ledgers/deferred.md` (r1 #9, r2 O1, r6 O1), each with its rank and reason. This repo runs the installed release, whose ledger is still that file.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: `/jig:retro`, `init`, `update`, `decision`, `release` and `move` describe records, ideas, the retro and the changelog, not the log   (18 files)
- [x] docs/hooks.md — updated: the R7 line names a workaround record, not a ledger row   (1 file)
- [x] docs/jobs.md — updated: jobs add decision records, ideas and changelog lines; a workaround is a record in `.jig/process/workarounds/`   (1 file)
- [x] docs/metarepos.md — updated: pararepos cite a record by its path, ideas by theirs, and the buffer is one claim a file, deleted when the metarepo takes it   (2 files)
- [x] docs/records.md — updated: the records and ledgers sections, the retro gate, the conversion, and commit a title change before converting (r5 O1)   (7 files)
- [x] docs/workflows.md — no change because it names no log, ledger, row or file this job changed; its roles, steps and gates are unchanged   (4 files)
- [x] UNOWNED tests/claims.py — no page needed because the repository's own tooling, its build, CI, release and dev scripts, needs none (the smoke's claim writer)
- [x] UNOWNED tests/records.py — no page needed because the repository's own tooling, its build, CI, release and dev scripts, needs none (the smoke's record writer, ulog's)

## Shared files changed
- `plugin/templates/jig/jig.py`: every reader and writer of the log, the ideas file, the ledgers and the changelog; the hook rules; merge numbering; the release's retro gate; the update's conversion; old ids.
- `tests/smoke.sh`, plus `tests/records.py`, `tests/claims.py` and `tests/jrel.sh`: every section that wrote log entries or ledger rows now writes records; new cases for each done-when.
- `plugin/templates/jig/process/rules/*`: rules-decisions.md becomes the records' rules; release, handoff, workflow, pararepo, metarepo, jobs, docs and staging follow.
- `plugin/templates/jig/process/templates/*`: the decision, idea, workaround, buffer, deferred, retro and handoff templates.
- `plugin/templates/AGENTS.md`: the decisions, workarounds and deferred lines (the retired lines are listed for update).
- `plugin/skills/*`: retro, release, worker, reviewer, hubnode, update, drafter and investigator (the spec's list), plus adopt, decision-cards, designer, feedback, init, redocument, rig, stage and survey, which described the log or a ledger row.
- `docs/*.md` and `README.md`: describe records and ledgers.
- `.jig/ledgers/deferred.md`: this job's three deferred rows.

## Test by hand
- Copy a repo on 0.18's layout with a single log, an ideas file and ledgers. Run `/jig:update` twice. Check that the records and ideas read right, that `CHANGELOG.md` holds the release history, and that the second run's citations name record paths.
- In a converted repo, run `jig decision 1`, `jig decision --page docs/<page>.md` and `jig reading-list --claims`. Check that they read as the log did.
- Before cutting a release, run `jig release --minor` with a deferred file and no retro. It should refuse, naming `/jig:retro`.

## Left
None: the spec is built whole. Three optionals are deferred with their reasons, and the complete suite runs in the gate's batch.
