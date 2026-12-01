# records-and-ledgers: every decision a record of its own, ledgers that hold only what's open, and a retro before each release

Source: The owner (owner), 2026-11-30, in jig's hubnode session, after reading another repo's `docs/decisions/` (one record per file: Date, Status, Context, Decision, Consequences, Replaces; a status index; never edited but the status line): "Look at how the another repo repo tracks decisions in another repo/docs/decisions. I think this is vastly superior to what jig does now." Then: "Yes to all, decisions will take another repo's shape, adding the parts it needs from jig". On the other ledgers: "workarounds can convert", "buffer can also", deferred findings "leaving them batched for retro", "Lets delete the idea files and point in git", and "everything has a permanent home that doesn't go away and only exists in a ledger while it's open." Then: "Ready for the spec".

## Intent
A repo keeps two kinds of file.
- **Records** are written once and never deleted: a decision record per decision, a handoff per job, and a retro per release. Each changes only on its status line.
- **Ledgers** hold an item only while it's open: an idea, a workaround, a buffer claim or a job's deferred findings. When the item is resolved, the file is deleted and git keeps it.

A retro before each release settles what the ledgers hold, and the changelog leaves the decision log for a file of its own.

## Done when

**Decisions: one record per file.**
- [ ] A decision is `.jig/product/decisions/NNNN-<slug>.md`, from `.jig/process/templates/decision.md`. Its fields:
  - `# NNNN. <title>`, a title that states the decision;
  - `- **Date:**` and `- **Status:**` (`in force`, or `superseded by NNNN`);
  - `- **Touches:**`, the pages and terms it binds, as the log's `Touches:` line does today;
  - `## Context`, `## Decision`, `## Consequences` (what it forbids, what it costs, what it makes easy);
  - `## Replaces` (an earlier record, an idea as `idea NN (<its last commit>)`, or `nothing`).

  It is one page at most (smoke).
- [ ] A job writes a new record as `.jig/product/decisions/?-<slug>.md`, and `jig merge` gives it the next number and rewrites every citation of it in the merge commit, as it numbers `D-?<slug>` today. A number is never reused: the next one is past the highest in the folder's git history (smoke).
- [ ] The hook refuses a commit that:
  - edits a committed record anywhere but its status line;
  - deletes a record;
  - adds a record missing a field;
  - supersedes a record that doesn't exist;
  - marks a record superseded with no later record replacing it.

  These are the log's M2 checks carried over (smoke).
- [ ] `jig merge` writes `.jig/product/decisions/README.md`: one row per record with its number, title, date and status, and "amended by NNNN" where a later record names it under Replaces without superseding it. No one edits the README by hand, and the hook refuses a commit that does (smoke).
- [ ] `jig decision <n>`, `--page` and `jig reading-list --claims` read the records as they read the log today (smoke).

**Ideas: a ledger, deleted once settled.**
- [ ] An idea is `.jig/product/ideas/NN-<slug>.md`, from `templates/idea.md`. Its fields are Date, Status (`open` or `proposed`), Touches, `## Question`, `## What leans on it` and `## How it's settled`. It is numbered at merge like a decision, with its own numbers, never reused (smoke).
- [ ] An idea leaves in one of two ways.
  - **Decided:** a commit deletes it and adds the decision record whose Replaces names it with its last commit.
  - **Dropped:** a commit deletes it, with the reason in the commit message.

  The hook refuses a deletion that does neither (smoke).

**Workarounds: a ledger, deleted with their fix.**
- [ ] A workaround is `.jig/process/workarounds/NN-<slug>.md`, from `templates/workaround.md`. Its fields are Date, Status (`in force`), Where (the file and its `WORKAROUND:` comment), `## Context`, `## Patch`, `## Consequences` (its cost and the proof it fires) and `## Alternative rejected` (tagged [seen] or [assumed]).
- [ ] The hook keeps comments and records in step, as it does today for comments and rows. A `WORKAROUND:` comment needs its record. A record is deleted in the commit that removes its comment, and only then (smoke).

**Buffer: a pararepo's ledger, deleted once the metarepo takes it.**
- [ ] A buffer claim is `.jig/project/buffer/B-NN-<slug>.md`, from `templates/buffer.md`. Its fields are Date, Status (`open`, or `proposed in <branch>`), `## Metarepo claim` (file § section, at the pin), `## This repo now` (source, commit) and `## Decided` (who, date).
- [ ] A change of mind deletes the claim and writes a new one whose `## Replaces` names it; no claim is edited but its status line.
- [ ] P2 counts open claims as it counts Open rows today. `jig release` proposes every open one. `jig sync` deletes each claim the metarepo's release took, in the pin bump's commit, where today it marks the row Closed (smoke).

**Deferred findings: one file per job, settled by the retro.**
- [ ] `jig handoff` writes `.jig/process/deferred/<job>.md`, listing every finding the job's review rounds didn't take: its round, rank, finding, where, and reason (tagged [seen] or [assumed]). The handoff note's new `Deferred:` line links to it, or says `none`. The note is never edited again (smoke).
- [ ] jig's existing `.jig/process/ledgers/deferred.md` moves whole to `.jig/process/deferred/before-records.md`, and so does every repo's at update. The first retro settles it like any job's file.

**Retros: one record per release.**
- [ ] `/jig:retro`'s release step writes `.jig/process/retros/vX.Y.Z.md` from `templates/retro.md`. It lists each deferred file it read, and each finding's outcome, on the owner's word:
  - let go, with the owner's reason;
  - or staged as `<file>`.

  In the same commit it deletes the deferred files it settled. The retro asks the owner in batches, and before 1.0.0 it may group optionals by job.
- [ ] `jig release` refuses while `.jig/process/deferred/` holds a file that this version's retro doesn't name, or no retro exists for this version. The refusal names `/jig:retro` (smoke).
- [ ] A milestone release (`--milestone`, or `--version X.0.0`) also needs the retro's `## Workarounds` section, with a line for every workaround record and the owner's word on each: keep, with why, or stage a fix. Nothing has to be resolved. Otherwise the release refuses (smoke).

**The changelog: a file of its own.**
- [ ] The release notes live in `CHANGELOG.md` at the repo root, in Keep a Changelog's shape. A job's `Added`/`Changed`/`Fixed`/`Removed`/`**Breaking:**` lines go under `## Unreleased` there, and `jig release` turns that heading into `## vX.Y.Z - YYYY-MM-DD`, as it does in the log today. A moved-from line and M3's change lines move there with it. M3 refuses as it does today, with only the file's name changed (smoke).

**Handoff template.**
- [ ] The note gains:
  - a `Replaces: <earlier note>` line, filled when a job hands off again (a sync, a partial);
  - the per-round line's shape in `## Review`'s comment: `Round N, <review> <range>: B blocking … taken: N should-fix, M optional; deferred: K`;
  - a line in `## Done-when evidence` naming the smoke sections run, or saying the change's touched set can't be named (a move or rename across the tree);
  - the `Deferred:` line above (smoke: the note's headings).

**The update, and families.**
- [ ] `jig update --apply`, as a new step after the folders (STAMP 17), in the two-run model:
  - converts each log entry to a decision record, numbered as its `D-NNN`, with `Context`/`Decision`/`Consequences` drawn from its prose. A part it can't place stays whole under `## Decision`, and the update names it for the owner.
  - converts each idea to an idea record;
  - converts each workaround row and buffer row to a record;
  - moves deferred.md to `deferred/before-records.md`;
  - writes `CHANGELOG.md` from the log's `## Unreleased` and release sections;
  - rewrites every citation `§ D-NNN` and `.jig/product/decisions.md` to its record's path.

  A repo that also has a folder of decision records (ADRs, as another repo) keeps the folder's numbers. Its log entries take the next numbers, and every citation of either is rewritten (smoke, with a fixture holding both).
- [ ] A metarepo's pararepos cite its records by path, `<meta>/.jig/product/decisions/NNNN-<slug>.md`. A pin bump rewrites a pararepo's `§ D-NNN` citations of a converted metarepo (smoke).
- [ ] `--merge-log`'s ADR-folder merge and its register merge write records, not log entries.

**Every part.**
- [ ] `marketing/FEATURES.md` has a row for records and ledgers, and one for the retro gate, before the code (AGENTS.md: Code).
- [ ] The rules (`rules-decisions.md` becomes the records' rules; `rules-release.md`, `rules-handoff.md`, `rules-workflow.md`, `rules-pararepo.md`, `rules-metarepo.md`), the skills (`retro`, `release`, `worker`, `reviewer`, `hubnode`, `update`, `drafter`, `investigator`), `docs/records.md`, `docs/commands.md`, `docs/metarepos.md` and the README describe records and ledgers. Nothing describes `decisions.md`, `ideas.md` or a ledger row, except update's conversion.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs at this job's own gate, before its merge, since this change moves records every section reads (the day's feedback 2).

## Out of scope
- The other repos' upgrades. The owner holds them: "They wont move because I wont ask them to." Each repo runs `/jig:update` when the owner says.
- Settling jig's own 358-row deferred backlog: the owner runs a retro before this release, or the first gated release does it.
- Converting another repo's `docs/decisions/` and log: its own update does that, under the done-when for repos with both.

## Touches
- `plugin/templates/jig/jig.py`: the log, ideas, ledger and buffer readers and writers; M2, M3, M4 and P2; `jig merge`'s numbering, citations and index; `jig release`'s retro gate and changelog; `jig handoff`'s deferred file; `jig sync`'s buffer; `jig update`'s step; `--merge-log`; `jig decision`, `reading-list` and `ideas`.

  Every command that reads or writes these records is listed with a done-when line in the job's first commit (the drafter's rule from roles-help-holds).
- `plugin/templates/jig/process/templates/`: `decision.md`, `idea.md`, `workaround.md`, `buffer.md`, `deferred.md` and `retro.md`, new or replaced.
- `plugin/templates/jig/process/rules/*.md`
- `plugin/templates/jig/product/`, `process/` and `project/` (the init seeds), `plugin/templates/AGENTS.md`
- `plugin/skills/*/SKILL.md`: retro, release, worker, reviewer, hubnode, update, drafter and investigator; and, for "nothing describes `decisions.md`, `ideas.md` or a ledger row", adopt, decision-cards, designer, feedback, init, redocument, rig, stage and survey
- `tests/smoke.sh`, and its helpers `tests/records.py` (ulog's writer), `tests/claims.py` (a buffer claim) and `tests/jrel.sh` (a release with its retro)
- `docs/records.md`, `docs/commands.md`, `docs/metarepos.md`, `docs/glossary.md`, `docs/hooks.md`, `docs/jobs.md`, `README.md`
- `marketing/FEATURES.md`
- `CHANGELOG.md` (new)

## Alternatives considered
- Keep the single log and give each entry another repo's headings. Rejected: the owner's reasons are the file per decision, the status board and never editing a record, which one file can't give. [seen: the owner's words above]
- Top-level `records/` and `ledgers/` folders. Rejected by the owner for placing each in product, project or process: "maybe records and ledgers folders go away and their contents resolve into product or process or project then?" [seen]
- Stage a deferred should-fix by default. Rejected by the owner: "I'd rather keep jobs moving and have fewer decisions at that time, leaving them batched for retro." [seen]
- Deferred findings only in the handoff note. Rejected by the owner: handoffs "stay a log", never updated or deleted, while a deferred file can be. [seen]
- Ideas listed at the top of the decisions index. Rejected by the owner: "that just creates a second entry that could fall out of sync." [seen]
- Convert the 358 deferred rows to files. Rejected by the owner: "turning one file into 380 isn't a win". The file moves whole and the retro settles it. [seen]

## Decisions
- The owner, 2026-11-30, on the shape: "decisions will take another repo's shape, adding the parts it needs from jig". jig's parts are Touches, numbering at merge, the index jig writes, and the hook's checks.
- The owner, on what lasts: "everything has a permanent home that doesn't go away and only exists in a ledger while it's open." So ideas, workarounds, buffer claims and deferred files are deleted once resolved, and git keeps them.
- The owner, on retros: "a major release (#.0.0) requires a retro that includes workarounds. They dont have to be resolved, but we should make an effort periodically." The owner also chose a retro before each release, settling the deferred files, with one record per release beside the handoffs.
- The owner, on ideas: "Lets delete the idea files and point in git."
- The owner, 2026-11-30, on jig's backlog: the existing deferred.md moves whole into `deferred/`, and "I'll run it before or it'll get done at the following release. Same for other repos that get update."
- Interpreted: the changelog is a root `CHANGELOG.md`. It's the file Keep a Changelog names, and today's update merges a root `CHANGELOG.md` into the log, so this reverses that. The owner hasn't named its home.
- Interpreted: buffer claims live in `project/buffer/`, since a claim is a pararepo's pending proposal to its metarepo, which is cross-communication like staging and the inbox (the owner's rule from the 0.18 folders). `product/buffer/` would also fit.
- Interpreted: a converted entry keeps its number (D-142 becomes 0142), so every existing citation maps one to one.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4

## Record readers
Every command and function in `plugin/templates/jig/jig.py` that reads or writes the decision log, ideas, deferred findings, workarounds or the buffer, as of the job's base (69061c9), each with what is done when it reads the records and ledgers instead. Functions are grouped under the command or hook that calls them. A reader of update's conversion keeps reading the old files, and only there.

**Paths and layout.**
- [ ] `LOG`, `IDEAS`, `WORKAROUNDS`, `DEFERRED`, `BUFFER`, `CHANGELOG`, `TEMPLATE_FILES`, `DEFAULTS["append_files"]`, `LEDGER`/`OLD_FLAT` tables, `PROJECT_FOLDERS` notes (the `ledgers/` row): replaced by `DECISIONS_DIR` (`.jig/product/decisions/`), `IDEAS_DIR` (`.jig/product/ideas/`), `WORKAROUNDS_DIR` (`.jig/process/workarounds/`), `DEFERRED_DIR` (`.jig/process/deferred/`), `RETROS_DIR` (`.jig/process/retros/`), `BUFFER_DIR` (`.jig/project/buffer/`) and a root `CHANGELOG.md`; the old names stay only as update's sources. `append_files` defaults to `CHANGELOG.md` and `AGENTS.md`: a record is a file of its own, so two jobs never meet in one.
- [ ] `append_globs`: the changelog is always an append file; the records folders need none.
- [ ] `claim_texts`, `used_in`, `uncovered_paths`, `keep` tuples in `stage_pin_bumps`, `meta_citations`, `cmd_survey`'s skip list (`f"{DIR}/process/ledgers/", LOG, IDEAS`): read the record and ledger folders where they read the log, ideas and `ledgers/`.
- [ ] `product_file`, `product_pages`, `is_entry`, `META_DEFAULTS["entry_files"]`: a decision record and an idea are product files and a metarepo's entry files; `decisions.md` and `ideas.md` aren't.
- [ ] `cmd_init`, `write_templates`, `template_sources`: init seeds the empty folders' templates (`decision.md`, `idea.md`, `workaround.md`, `buffer.md` in a pararepo, `deferred.md`, `retro.md`) and `CHANGELOG.md` with `## Unreleased`; no log or ideas seed.

**Reading decisions (one record per file).**
- [ ] `log_entries`, `idea_entries`, `read_entries_text`, `entries_at`, `with_ideas`, `IDEAS_JOIN`, `log_prefix`, `log_prefix_of`, `log_id_re`, `placeholder_re`, `status_parts`, `live_entries`: one reader, `records_at(rev)` / `records_in(root)`, giving each record's number (or `?-<slug>`), title, date, status, Touches, Replaces, path and text; an idea record alike from its folder. Live means status `in force`.
- [ ] `cmd_decision`, `hold_chain`, `holds_now`, `removed_entry`, `in_log_history`, `history_re`: `jig decision <n>` prints the record and walks `superseded by` forward from the folder alone, since no record is deleted; a converted repo's `D-NNN` reads as its number (smoke).
- [ ] `decisions_on_page` (`jig decision --page`): each in-force record whose Touches names the page or a term on it (smoke).
- [ ] `claims_of_id`, `claims_of_term`, `cmd_reading_list --claims`: a claim cites a record by its path; the record's own Touches is read from its file (smoke).
- [ ] `cmd_peers`, `start_entry`, `peer_logs`, `touching_entries`, `touching`, `placement_hints`: peers are read from each repo's records folder (a metarepo's at the pin, a pararepo's on its trunk), named by path.
- [ ] `pair_lines`, `gate_pairs`, `changed_decisions`, `edited_decisions`, `decision_citers`, `proposed_added`: what a branch changed is the records it added or whose status it changed; a page cites a record by its path, so fold-in asks each page naming that path (smoke).
- [ ] `untouched_entries`, `touches_problems`, `decisions_touches`: Touches is the record's `- **Touches:**` field, checked as the log's line is today.
- [ ] `boundary_rules`, `stale_pointer_touches`, `history_lines`, `heading_rules`, `inbound`, `doc_homes`, `contract_holders`, `ROOT_DOCS`, `ROOT_DOC_NAMES`: records are pages for these, and `CHANGELOG.md` is history, as a released section of the log is today.
- [ ] `family_report`: pending decisions are `Proposed` ideas, read from each member's ideas folder.

**Writing decisions (hook, merge).**
- [ ] `check_rules`'s log branch, `log_rules`, `log_problems`, `open_problems`, `frozen_problems`, `removed_entries`, `superseded_kept`, `HEADING_STATUS`, `LOG_STATUSES`, `DECISION_STATUSES`: one `record_rules` refuses an edit outside the status line, a delete, a missing field, a dangling or self `superseded by`/Replaces, and a superseded status with no later record replacing it; on trunk a `?-<slug>` file is refused (smoke).
- [ ] `cmd_merge`, `number_placeholders`, `numbers_given`, `highest_id`: `jig merge` renames each `?-<slug>.md` to the next number past the highest the folder's history ever held, rewrites every citation of its old path and its `Replaces`/status references in the merge commit, and writes the README index; ideas alike with their own counter (smoke).
- [ ] the README index: written by `jig merge` (and `jig update`), refused by the hook when hand-edited (smoke).

**Ideas.**
- [ ] `ideas_problems`, `ideas_rules`, `open_label_problems`, `idea_label_check`, `cmd_ideas`, `project_sections`, `cmd_open`'s idea check, `cmd_staging`'s idea landing: ideas are `NN-<slug>.md` records; the hook refuses an idea deleted without a decision record naming it in Replaces or a reason in the commit message; `jig ideas` lists the folder (smoke).
- [ ] `fold_open`, `has_open`, `fold_ideas`, `cmd_fold_ideas`: gone; update's conversion takes their place.

**The changelog.**
- [ ] `cmd_release`, `RELEASE_HEADING`, `release_sections`, `released_lines`, `log_head`, `swap_log_head`, `LOG_HEAD`/`LOG_SEED`/`OLD_LOG_*`: `jig release` turns `CHANGELOG.md`'s `## Unreleased` into `## vX.Y.Z - date`; the retro gate and the milestone's workarounds gate refuse first (smoke).
- [ ] `meta_rules` (M3), `meta_problems`, `made_by_release`, `yanked_pin`, `breaking_lines`, `terms_changed`, `meta_header`: change lines are read from `CHANGELOG.md`; M3 names it (smoke).
- [ ] `moved_to`, `move_rules`, `moved_from_rules`, `entry_keys`, `thing_of`, `thing_key`, `move_state`, `move_wait`, `cmd_move`, `move_step1`, `move_step2`, `pointers_moved`, `move_pointers`, `touches_follow_moves`, `entries_moved`: move lines live in `CHANGELOG.md`; a moved decision is a record path (smoke: moves, move).
- [ ] `has_log`, `holds_old_log`, `migrated_here`, `changelog_only_grows`, `migrating_log`, `merged_files_at`, `converted_versions`, `records_converted`, `merged_registers`, `changed_rows`, `resolve_register`: the pre-log rules are gone; a root `CHANGELOG.md` is now the changelog itself.

**Metarepo and pararepo.**
- [ ] `meta_citations`, `pointers`, `dangling`, `fill_cache`, `changes_report`, `para_problems`, `para_rules` (P1–P3), `stage_pin_bumps`: a pararepo cites `<meta>/.jig/product/decisions/NNNN-<slug>.md`; a pin bump rewrites its `§ D-NNN` citations of a converted metarepo (smoke: pin_bump).
- [ ] `pointer_gap` and its readers (`dangling`, `removal`, P2, `meta_citations`, `move_rules`): a metarepo pointer to a pararepo's decision record or idea by path resolves while the file is there, and an old `<repo>/.jig/product/decisions.md § D-NNN` pointer resolves by its record's number; a pointer to a record or idea that's gone is reported, and P2 refuses the change that removes it. This answers the closed spec `bug-id-pointers` (smoke: pointers).
- [ ] `BUFFER`, `buffer_offer`, `row_offer`, `closed_row`, `buffer_copy`, `unproposed`, `cmd_propose`, `withdraw_proposal`, `trunk_answers`, `contract_removals`, `sync_meta`, `sync_answered`, `record_roadmap_row`, `roadmap_edit`, `moving_in`, `roadmap_rules`, `project_review`, `cmd_sweep`, `move_in_left`, `move_in_records`, `cmd_move_in`, `move_in_propose`, `move_lines`: a claim is a `B-NN-<slug>.md` file; P2 counts open claims; propose lists them; sync deletes a taken claim in the pin bump's commit (smoke: sync_buffer, buffer_answered, movein).

**Ledgers: workarounds, deferred, retros.**
- [ ] `check_rules`' R7: a `WORKAROUND:` comment needs a workaround record staged; a record is deleted only in the commit removing its comment (smoke).
- [ ] `changed_since`, `deferred_deleted`, `counts_reviewed`: a job's `deferred/<job>.md` written after the review counts as bookkeeping, as deferred.md rows do today.
- [ ] `cmd_handoff`: writes `deferred/<job>.md` and the note's `Deferred:` and `Replaces:` lines (smoke).
- [ ] `ledger_step`, `fold_ledger`, `ledger_header_stale`, `rename_ledger_cites`, `OLD_LEDGER_NAMES`: update moves the deferred ledger to `deferred/before-records.md`.

**Update.**
- [ ] `cmd_update` (a new STAMP step), `checker_first`, `files_to_review`, `cmd_glossary_job`, `glossary_plan`, `cmd_glossary`, `undefined_sweep`, `board_rewrite`, `stale_board_names`, `names_of`: convert log entries, ideas, workaround rows, buffer rows, the deferred ledger and the changelog sections, and rewrite citations, in the two-run model (smoke: a fixture holding both a log and an ADR folder).
- [ ] `cmd_merge_log`, `log_sources`, `log_is_seed`, `old_log_files`, `old_registers`, `record_plan`, `merged_log`, `grouped`: `--merge-log` writes records, not log entries.
