# bug-records-and-ledgers: one old-id map, written at conversion, read by every reader and the counter

Source: review-change r3 of `records-and-ledgers` at 9ad137b, 2026-11-30 (the job's third blocking review): "An idea's old id gets reused by the next decision record, and old pointers then resolve to that record."
Bug-for: records-and-ledgers

## Why
1. Q: Why does `ideas.md § D-002` resolve to a new record 0002? A: `old_records` maps an old id to the record with that number, and the counter gave 0002 out, since it never read ideas.md.
2. Q: Why does each reader map old ids by number? A: The conversion builds the full old id → file map (`renames`), uses it once for this repo's own text, and keeps only part of it (`Formerly:`, renumbered decisions).
3. Q: Why did three reviews each find a new hole? A: Five readers each re-derive the map from file numbers, with their own idea patch. The number matches the old id only for unrenumbered decisions. Root.

## Givens
- [seen] Repro (scratchpad `bug/run.sh`, after r3's): log D-001 accepted, ideas.md D-002 open, `jig update --apply`. Files: `decisions/0001-cited.md`, `ideas/02-an-open-question.md`. No `Formerly:` line anywhere.
- [seen] Same repro: `highest_in_history(DECISIONS)` is 1. With `0002-something-else.md` added, `thing_of` returns it for both `ideas.md § D-002` and `decisions.md § D-002`.
- [seen] Same repro: `old_log_citations` names the idea for `ideas.md § D-002` and record 0002 for `decisions.md § D-002`. Two readers disagree about one id.
- [seen] Same repro: `old_log_view` lists `D-0001`, `D-0002 Something else` and `idea-02`. A pointer `§ D-002` finds the new record.
- [seen] `converted()` (jig.py:17171) builds `renames` for every converted decision and idea (17259-17262). Only `record_citations` reads it (17451), and nothing writes it down. `Formerly:` is written only when `renumbered` (17232).
- [seen] The readers that re-derive the map:
  - `old_records` (6967), by number unless any record has `Formerly:`;
  - `thing_of` (7594), with its own ideas fallback, and only for `OLD_IDEAS`;
  - `old_log_citations` (17389), with its own `ideas` dict;
  - `old_log_view` (6978), with ideas as `idea-NN`, used by `body_at`, `body_now` and `meta_citations`' `meta_text`;
  - the pin bump's `records_by_number` (10443). Its regex at 10469 matches only `OLD_LOG`, so `M/…/ideas.md § D-NNN` never gets a "now".
- [seen] `highest_in_history(DECISIONS)` (7969) reads `OLD_LOG`'s history only. The base counter read both files (`d97c8db jig.py:18245`). The job's own `record_plan` still counts both: `held = log + ideas`, "one counter names an entry or an idea" (19476-19478).
- [seen] `moving_record` (22285) copies every field, `Formerly:` included. A renumbered record moved to another repo then switches that repo's `old_records` to its Formerly-only branch, so every old id there names that one record or nothing.
- [seen] `record_shape` (7207) checks only the template's required fields, so an idea with a `Formerly:` field passes the hook.
- [seen] The smoke's `tests/records.py` writes numbered records with no `Formerly:`. Cases in `pointers` (smoke.sh:3960) and `pin_bump` (12904, 12923) cite `decisions.md § D-NNN` of repos it builds, and expect them to resolve.
- [seen] `PROCESS_PATH` (4088) exempts `(product/)?decisions(.md|/)` and `product/ideas/`, but not `product/ideas.md` (S1, also in the repro's output).
- [seen] `converted()`'s metarepo note (17318) counts pages whose text holds `OLD_LOG` anywhere, including `P/.jig/product/decisions.md`. `old_log_citations` skips those under `OWN_PATH` (O2).
- [assumed] No repo was converted by an earlier build of this job, since none merged. So no records exist with old ids and no `Formerly:` line, and a Formerly-only reader loses nothing.
- [seen] Bare old ids (`D-002` with no path) are rewritten nowhere. `renames[e["id"]]` is set but `log_cites_rewritten` reads only the `§` form and the bare path. `norm_id` reads `D-002` as `D-0002`.

## One layer up
- Sibling: `record_plan` (`--merge-log`) counts the log and the ideas as one sequence, as the base did. Only the decisions counter lost it.
- Sibling: `Formerly:` already exists for exactly this, the old id carried on the file that holds it now. It was written for one case (renumbered decisions), and read with a by-number fallback that is right only when no case applies.
- Structural difference: the map exists once, at conversion, and is complete there. Everywhere after, it's guessed from file names. Ideas and renumbering are the two ways the guess fails. The third is a moved-in record's `Formerly:`.
- Existing pattern: a record carries its own facts in fields (Status, Replaces), never edited but the status line. Writing the old id there is that pattern, with no new file or ledger.

## Correction
A correction. Every reader reads old ids through one function, by number, since the conversion kept each entry's number; where a folder of records held the number already, the old log's title in git names the record (the owner at r4: no `Formerly:`). The counter counts the old sequence whole, as the base did, so no new record ever takes an old id's number.

## Intent
Every old id from the single log (`D-NNN`, a decision or an idea, from `decisions.md` or `ideas.md`) names exactly one file after conversion, read the same way by every reader in this repo and in its pararepos. No record a job adds later ever takes an old id's number.

## Done when
The owner's r4 rulings, 2026-11-30, replace this section's first form, which wrote the map on each converted file as `Formerly:`: "dont use formerly anywhere, we shouldn't add more text anywhere that's just to make it through a conversion, simplify dont complicate. If the numbers resolve then they're fine as it is."

**No `Formerly:`.**
- [ ] The conversion writes no `Formerly:` field, `moving_record` and `tests/records.py` neither drop nor write one, and no reader reads one. A converted entry keeps its old number: `D-002` is record `0002`, or idea `02` when it was an idea (smoke: log_cites, moves).

**One reader, by number.**
- [ ] `old_records` is the one map, `old id number → file`, over records and ideas, every reader's: `thing_of`, `old_log_citations`, `old_log_view` (and so `body_at`, `body_now`, `meta_text`) and `meta_citations`. A number names one file, since the log and the ideas file ran one sequence and the counter still counts it.
- [ ] A repo whose folder of records held a number already gave the log's entries the next ones (the owner's r1 ruling). The old log at its last revision, from git history, gives each old id's title, which names the record: never text added to a record. A record added after conversion holds no old id, so `old_log_view` leaves it out (smoke: log_cites, pin_bump).

**The counter.**
- [ ] `highest_in_history` counts the ids the old log's and ideas file's history held, for records and ideas alike, so no record or idea a job adds takes an old id's number. The first record after r3's repro is 0003 (smoke: log_cites).

**The symptom, gone (smoke, r3's repro as a case).** A log with D-001 accepted and ideas.md holding D-002 open, converted, then a record merged and a page citing both:
- [ ] the record is `0003-…`, not 0002;
- [ ] `thing_of` gives `ideas/02-…md` for both `ideas.md § D-002` and `decisions.md § D-002`;
- [ ] `jig update` lists both citations with "rewrite it as `.jig/product/ideas/02-…md`".

**B1 (r4, accepted): a pararepo's old pointer into a converted metarepo.**
- [ ] `meta_citations` reads `M/<old log or ideas file> § D-NNN`, at a pin where M has records, by number through `old_records`, as `pointer_gap` reads it, and reports a rewrite, never a missing row: "cites `M/<old file> § D-001`, the log M converted to records: now `M/<path>`". A record superseded since is followed to its successor.
- [ ] The pin bump lists it once, at the conversion release, with the path, and again only when the path changes (a record superseded after conversion: its successor's path) (smoke: pin_bump, the renumbered NR/RR case and a record superseded after conversion).

**Bare old ids (the owner: "renumber").**
- [ ] The conversion rewrites a bare old id (`D-002`, no path) in this repo's own text wherever the thing holding it now has another id: a renumbered decision becomes its record's id (`D-0004`), an idea its idea's (`idea-02`). An id that names its own record already stays as written. It skips fenced code blocks and a `§ <id>`.
- [ ] S2 (r4): the rewrite and the listing touch only the old short form, `D-1` to `D-999`, never a record's `D-####`, so the metarepo note and the listing count the same thing (smoke: log_cites).
- [ ] S1 (r4): `jig update` lists each bare old id still in this repo's text that `old_records` can't place, or that names something under another id now, outside the records and ideas folders, which are never edited (smoke: log_cites).
- [ ] S3 (r4): the prefix is always `D-`: the old-id code assumes it and adds no prefix handling. Removing `decision_prefix` is its own staged spec.

**r3's other findings.**
- [ ] S1: `PROCESS_PATH` exempts `(product/)?ideas.md` as it does `decisions.md`: the old ideas file is product, not process (the owner).
- [ ] O2: `converted()`'s metarepo note counts only pages `old_log_citations` would list.

**Every part.**
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` passes, and so do the touched sections: log_cites, pin_bump, moves, move, pointers, update, merge_log, decisions, ideas_meta, metarepo, folders, pararepo.

## Out of scope
- r1 #9 and r2 O1 stay deferred, on the hubnode's word.
- A pointer to an idea that a later record decided and deleted is reported as gone, as spec line 174 says. It isn't followed to the record whose Replaces names it.

## Touches
- `plugin/templates/jig/jig.py`: `converted`, `log_cites_rewritten`, `record_citations`, `old_records`, `old_log_view`, `thing_of`, `old_log_citations`, the pin bump in `stage_pin_bumps`, `highest_in_history`, `moving_record`, `PROCESS_PATH`, `meta_header`
- `tests/smoke.sh`, `tests/records.py`

## Alternatives considered
- Patch each reader for ideas (r3's own suggestion: count ideas, map ideas in or beside `old_records`) — rejected because that's the pattern that left a hole in each round. Five readers keep five derivations and the next case finds a sixth — [seen: r1-r3, the readers' separate idea fallbacks above].
- One map file written at conversion (`.jig/product/decisions/formerly.md`) — rejected because it's a new file every reader must find at every rev and pin, and it can drift from the records. No new ledger is the owner's rule — [seen: record_shape takes extra fields; the owner's memory "reuse existing processes"].
- `Formerly:` on every converted record and idea, read by every reader (this spec's first form) — rejected by the owner at r4: "dont use formerly anywhere, we shouldn't add more text anywhere that's just to make it through a conversion, simplify dont complicate". By number is exact wherever the conversion kept the numbers, and git keeps the old log for the one case it didn't — [seen: the owner's r4 ruling].
- Fix only the counter — rejected because renumbered repos still resolve by number, and `decisions.md § D-002` naming an idea still misses — [seen: thing_of's fallback is `OLD_IDEAS` only].

## Decisions
- The owner, 2026-11-30, on review-change r4: "1 accept proposal; 2 accept proposal; 3 … must be D-#### (4 digits) … thats what I'm asking for; 4 The D prefix should be standard … yes remove custom and standardize it; 5 correct it; 6 dont use formerly anywhere, we shouldn't add more text anywhere that's just to make it through a conversion, simplify dont complicate. If the numbers resolve then they're fine as it is. But they should eventually update to match the new format. Until then they resolve still so it doesn't matter." B1 and S1 are taken as the investigator proposed; S2 touches only `D-1` to `D-999`; S3 assumes `D-`, and removing `decision_prefix` is its own staged spec; O1 is corrected; O2 is moot with no `Formerly:`. This replaces the first form's map written on the files.
- Interpreted: in a renumbered repo, an old id's record is the one whose file is named for the entry's title in the old log's last revision (newest first in git's history of the log and ideas file), the one with the old number first.
- The owner, 2026-11-30, on this spec's findings: "1 yes; 2 yes, product not process; 3 yes; 4 yes; 5 renumber". B1, S1 and O2 are fixed, O3 is taken as B1's proof in `old_log_view` and the pin bump, and bare old ids are rewritten in this job (moved here from Out of scope).
- Interpreted: a bare old id whose number is its record's already (an unrenumbered decision) is left as written: `norm_id` reads it as that record, and rewriting every page's ids would churn text for nothing.
- Interpreted: a bare old id has 1 to 3 digits (the log wrote `{prefix}{n:03d}`), a record's id 4, so `jig update` can tell an old id left in text from a record's.
- Found while building: the metarepo AGENTS header's M6 example was `<prefix>012`, the log's id form, which the bare-id listing names as an old id. A record's id is `D-0012` in every repo (`log_prefix`), so the header says that.
- One old id names one entry, whichever old file a pointer names: ideas moved between `decisions.md`'s `## Open` and `ideas.md` over time, under one sequence.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
