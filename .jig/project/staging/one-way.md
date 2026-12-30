---
id: 01MA26XHW46JN2TS5XAX85GBNW
target: jig
kind: spec
change: new
destination: .jig/project/specs/one-way.md
source: jig hubnode session / 2026-12-14 / the owner
---

# one-way: each job jig does, done one way

Build after `skills-point-only`
Build after `standards-rulesets`

Source: the owner, 2026-12-14: "Perhaps we should add a refactoring step as the final step before 1.0.0 release and use this as a prime example of how multiple systems were refactored to one better one." On where it goes: "Last step in build". Earlier, on links: "we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions".
Source: the owner, 2026-12-16, after privacy-tokens took five reviews to route every repo name through one function: "I wish we had one function that wrote repo names that was called in all those places. This would've been 100x easier." Then: "That refactor belongs in the trim spec or adjacent to it. This spec would focus on identifying the minimum set of functions necessary for jig and would rewrite them to call each other instead of repeating jobs."
Source: the owner, 2026-12-16, asked "how can we make sure jig doesn't allow us to build another piece of software like this", and kept two answers: "Keep change 2" (a repo's name is a type an f-string can't write), "Keep change 3" (each fact with a rule for how it is written has one owning system, its only writer).
Rests on: I1

## Intent
Every job jig does in more than one place is done in one: one reader and one writer of each fact, and every other place calls it. Where two copies answer differently today, there is one answer.

## Givens
Read on trunk at 222e47e0, each place opened. The jobs built before this one will move some of them, so each part searches again when it opens.
- [seen] `src/jig/` is 21,981 lines (`wc -l src/jig/*/*.py`).
- [seen] A function can only be shared from a system low enough for all its callers (`depends` in `.jig/product/systems.json`; `scripts/build_jig.py --check` refuses the rest). Each home below is allowed today.
- [seen] In 29 of the 38 rows every place gives the same answer today: when git or the file fails, when nothing is found, and for the set it reads. In the other nine the copies disagree. The table below says which answer wins.
- [assumed] Lines saved: 245 to 335 net, a little over 1%, from reading each copy, not from writing the change. The gain is fewer places to be wrong, not a much smaller jig.

### Where the copies disagree

| # | Today | After |
|---|---|---|
| 1.1 | In a hook, git points every call at the hook's own repo. `is_ancestor` undoes that for another repo's checkout; `repo_trunk`'s own copy of the test doesn't. | `is_ancestor`'s: the test runs in the repo it was asked about |
| 1.3 | `coverage_rules`, `cmd_next`, `reserved_refusals` and others read git's list of changed files unprotected. Git quotes a name with a non-ASCII letter, and a quoted name matches no glob and no file ending. | `diff_names`': the name as it is |
| 1.9 | `tracked` and `family_by_hand` read the list of tracked files the same unprotected way; ten other places protect it. | The name as it is |
| 1.16 | Git reports a folder in the disk's own spelling; `Path.resolve()` keeps the case it was given. A repo listed as `~/documents/x` compares unequal to its own checkout. | The disk decides, as in `is_checkout` |
| 2.6 | `jig gate` finds a note's fold-in only when another `## ` section follows it, so open lines in a last section pass. The hook reads to the end of the note. | The hook's: open lines there are refused |
| 4.1 | `forward` and `sender_half` write a repo outside the family by its token. `grant_start` records each name as typed, in a file it commits. | `repo_ref`'s: the token outside the family, the name inside it |
| 5.1 | Where a glossary or a guide is shaped like a page, survey asks neither for the page contract, update leaves out only the guides, and `file_findings` leaves out neither. `file_findings` also counts a contract finding for a page with no problems, so a recorded answer to one is never dropped. | Survey's: neither is asked, and a page with no problems has no finding, so `jig update` drops an approval or a deferral it no longer needs |
| 5.4 | `d23_problems` splits a migration at every `;`, inside a quoted text or a `$$` body too, and sees `--` comments only. `parse_dump` skips `$$` bodies, and splits at a `;` that ends a line inside a quoted text. | A statement ends at a `;` outside comments, quotes and bodies. A drop inside `/* */` passes, and a `jig D23` line inside a body no longer counts |
| 5.5 | Survey says the git hooks are there when `pre-commit` holds the words "jig hook"; the installer looks for jig's marker line. | The marker |

## The parts
Too big to review in one sitting: 38 jobs across nearly every system. Five parts, lowest layer first. Each is a job of its own, merges alone and leaves jig whole; a later part uses what an earlier one made.

"Stays" is the function kept, or made where none fits (*new*). Everything under "Now also done in" calls it. A caller keeps its own message, and its own answer to a failure where the row says so.

### Part 1: base and board (about 110 to 150 lines)

| # | The job | Stays | Now also done in |
|---|---|---|---|
| 1.1 | Is one commit an ancestor of another; a failed read counts as no | `is_ancestor`, base/git | `base`, `on_trunk` (git), `repo_trunk` (family), `cmd_reviewed` (steps), `cmd_checked` (checks; also rewrites `on_trunk`), `changed_since` (sync), `merge_done`, `delete_remote_branch` (merge), `jobs_carried` (hooks/rules) |
| 1.2 | jig's folder in the git folder, and git's own | `node_dir`, base/paths; `git_common`, base/git | `main_root`, `worktrees_dir`, `draft_path`, `checked_log`, `review_marker`, `review_log`, `cmd_reviewed`, `findings_file`, `rig_store`, `wave_workers`, `save_wave_workers`, `cmd_wave`, `privacy_state`, `privacy_permits`, `cites_path`, `rules_stash`, `cmd_update`, `worktree_refusals` (twice), `cmd_install_hooks`, `cmd_survey`, `cmd_repos` (which keeps its fallback outside any repo) |
| 1.3 | The paths a change touches; the paths in a commit. None when git fails | `diff_names`, which gains a checkout and a path filter, and *new* `tree_names(rev, folder)`, base/git; both `-z` | Changes: `cmd_next`, `draft_strays` (steps), `foldin_lines` (handoff), `open_changes`, `changed_since`, `merge_trunk` (sync), `run_derive`, `setup_and_derive`, `cmd_merge`, `check_rules`, `workaround_rules`, `log_line_rule`, `idea_drop_problems`, `heading_rules`, `board_refusals`, `number_placeholders`, `cites_rules`, `RepoLinks.last_head`, `reserved_refusals`, `coverage_rules`, `board_follows`, `cmd_release`. Trees: `handoff_notes`, `entry_paths`, `record_paths_at`, `highest_on_trunk`, `reserved_refusals`, `gone_paths`, `page_form_rules`, `board_refusals`, `decision_citers`, `foldin_lines`, `cmd_gate`, `deferred_deleted`, `frozen_reached`, `body_at`, `existed_on_trunk`. `replay_sync` reads its conflicted files from `git merge-tree`, and gets `-z` in the same commit as `cmd_merge` and `merge_trunk`: their lists are compared with each other |
| 1.4 | What a change renamed | `renames`, base/git | `item_renames` (items) and `invariants_rules` (pages/homes), the same pairs the other way round |
| 1.5 | Many files' text at a commit, in one git call | `blobs_at`, base/git | `cat_files`, whose one caller reads a missing file as empty; `head_texts_at` (one git call per file), whose one caller leaves out empty and binary files. `texts_at` stays as its trimmed form |
| 1.6 | The environment without git's hook variables | `plain_env`, base/files | `run_repo_script`, `cmd_release`, and `remote_is_public`, which takes more out of it |
| 1.7 | A file's text, or nothing where there is none | *new* `tree_text(root, path)`, base/files | `read` in `cmd_survey`, `cmd_update` and `home_findings`; the default readers of `doc_homes` and `record_folders`; inline in `cmd_survey` and update/review |
| 1.8 | The names a checkout gives itself | `own_name`, board/board; *new*, registry, beside `repo_identity`: that name and the folder's | `this_repo_names` calls `own_name`; `grant_covers`, `grant_review` and `privacy_terms` each add the folder's name by hand |
| 1.9 | The files git tracks, all or under a path | `tracked`, base/git, with `-z`, a path filter, and each file once during a conflict | `attachment_rules` (staging), `item_rules` (items), `tracked_items`, `family_by_hand` (twice; update/review), `names_in_history`, `records_staged` (decisions), `page_form_rules` (pages), `classify_rules`, `export_write` (export), `derived_files` (jobs), `Snapshot.ls` for the index and the working tree |
| 1.10 | The jobs open at a commit; the branch a job entry names | *new* `jobs_at(rev)` and `job_branch(name, entry)`, board/board. `jobs_at` raises on a list that isn't JSON, and each caller keeps what it does then: `Board.load` raises, `entry_states` and `close_merged` read none, `merge_done` (its first read) and `delete_merged_branches` find no such job | `Board.load`, `entry_states`, `merge_done` (twice), `close_merged`, `delete_merged_branches`; the branch in `Board.branch`, `merge_done`, `close_merged`, `delete_merged_branches`, `cmd_update`, `cmd_next` |
| 1.11 | The systems map's text as an object; a broken or missing one is empty | `config_of`, board/board | `coverage_rules` (twice), `trunk_endings`, `homes_rules`, `guide_paths` |
| 1.12 | Two values changed while jig runs | one setter each, beside the value: `load_genres` (systems/forms), and *new* in base/git for `AUTO_MERGE`. Each is called once, before the command starts, and nothing sets it again | `cmd_hook` sets `AUTO_MERGE` from another module; `doc_homes` loads `GENRES` a second time, after `main` has |
| 1.13 | Files with several writers: each gets one | config: *new* `write_config`, board/board. Job list: `Board.save`. Map: `save_systems`. Token key: registry/names | config in `cmd_init`, `board_follows`, `save_board`; job list and map in `cmd_init`; token key in `cmd_identity` (privacy). The roadmap's writer is 3.1's |
| 1.14 | The release tags | `release_tags`, moved to base/git | `cmd_release`, `cite_tags` (which sorts them); and the release notes' path, in `release_notes` and `export_write` |
| 1.15 | Where jig's own files are | the constants in base/paths (`CHECK`, `HANDOFFS`, `PROCESS`, `SPECS`, `STAGING`, `EXPORT`) | the path spelled out in `check_rules` (twice), `handoff_notes`, `cmd_survey`, `promises_findings`, `check_levels_review`, `template_sources`, and the tables in survey, pages/checks and board/board |
| 1.16 | Are two paths one folder; is an entry's checkout this folder | *new* `same_folder(a, b)`, base/files, which asks the disk; `is_checkout`, registry (from `bug-repos-case`), calls it | `mine` in `cmd_repos`; `my_entry`, `this_repo_names`, `addressed_here` (family/names); `loc_of`, `meta_checkout` (family); `sender_half` (staging); `cmd_inbox_check` (twice); `grant_homes`, `grant_live_here`, `grant_start`, `grant_commit_problems`, which compare sets of paths; `Family`, `ours` (roadmap/states); `leaves_own_roadmap` (roadmap/edit); `designer_sharers` and `shared` in `cmd_designer` |

### Part 2: notes, jobs and commits (about 45 to 65 lines)

| # | The job | Stays | Now also done in |
|---|---|---|---|
| 2.1 | A handoff note's lines (`Commit:`, `Spec:`, `Partial:`, `Id:`), and its file name | the reader behind `Note`, roadmap/states. It gives "" for a line the note lacks, and each caller keeps its fallback | `next_step`, `chain_step`, `gate_holds`, `cmd_gate`, `review_shortfall`, `cmd_merge`, `job_specs`, `close_specs`, `items_by_hand` (update); the name's pattern in `handoff_notes`, `_notes_by_age`, `check_rules`. `waiting_specs` stays: it counts every `Spec:` line of a note, not the first |
| 2.2 | Which job a merge commit merged, from its subject | *new*, board/board, beside the subject `cmd_merge` writes | `merge_done`, `close_merged`, `delete_merged_branches`, `origins` (survey) |
| 2.3 | A job's own commits, newest first | `job_chain`, reviews/steps, given the job's branch | `chain_step`, `draft_step`, `cmd_gate`, `review_packet`; `draft_read` reads the review log by hand, which `last_review` does |
| 2.4 | In the trunk checkout, on trunk | *new*, board/board; each caller keeps its own test of what must be clean | `held_ready`, `item_split`, `roadmap_hold`, `roadmap_edit`, `seed_held`, `grant_in_trunk`, `rig_close` |
| 2.5 | A commit of named files, and why git refused it | *new*, base/git, which gives the reason; each caller keeps what it does with it | `item_split`, `finish_held`, `forward`, `cmd_mark`, `grant_commit`. `rig_close` and `ensure_roadmap` stay: the hook's words go straight to the terminal there |
| 2.6 | A note's fold-in | *new*, reviews/handoff | `cmd_gate`, `check_rules` |
| 2.7 | A reserve counter that can be used: a pattern and files | *new*, jobs/numbers | `cmd_open` and `cmd_reserve`, with one refusal. `numbers_given` always answers "none", so it and its loop in `check_rules` go |
| 2.8 | Where jig puts a scratch checkout, making one, and naming what goes with it | `scratch_path`, reviews/checkouts, and *new* beside it | `gate_scratch`, the same path for a gate; the detached checkout made in `cmd_gate` and `cmd_checkout`; the ignored files listed and named in `remove_checkout` and `clean_up_job` |

### Part 3: the roadmap and items (about 40 to 55 lines)

| # | The job | Stays | Now also done in |
|---|---|---|---|
| 3.1 | Changing entries and waits in the roadmap, and writing it | *new* rewriter, roadmap/plan, over every phase and every scope: a phase has its own `after` and `needed_by`, which `records_in` doesn't give. And one writer | `drop_entry`, which is `follow_ends` with nothing in the entry's place; `roadmap_hold` (three times), which keeps its narrower match, the holder's own ref; `follow_ends`. Written in `item_split`, `finish_held`, `roadmap_hold`, `roadmap_edit`, `write_seed` |
| 3.2 | The items a trunk has, and those it knows of | `own_items`, without forwarded items, and `known_items`, with them; moved to roadmap/states | `own_items`: `family_states`, `documents_rules`. `known_items`: `wait_problems` |
| 3.3 | Does a text carry an item, on a line that says so | *new*, roadmap/states, beside `carried_lines`. Each caller keeps the specs or notes it looks through | `carrier_of`, `carrier_at`, `note_carrying`, `built_by`, `rig_items`. `names_it` in `cmd_staging` takes the id anywhere in the spec, so it calls `names_item` in place of its own pattern |
| 3.4 | An untracked folder's `.gitignore` | *new*, base/files | `ensure_inbox`, `ensure_staging` |

### Part 4: repo names and privacy finds (about even: `RepoName` adds what the rest saves)

| # | The job | Stays | Now also done in |
|---|---|---|---|
| 4.1 | Writing another repo's name | *new* type `RepoName`, registry/names; its exits are `repo_ref(name, where)`, family/names, and `.plain("<reason>")` | through `repo_ref` already: `forward`, `sender_half`. By hand: the labels `peer_logs` gives a note's pair lines, the names `grant_start` records in the grant |
| 4.2 | Do two names mean one repo | `name_in`, registry/names, which already answers the same both ways round | the second half of the test in `spec_for`, `classify_rules` and `export_setup` (export) goes |
| 4.3 | A line's privacy finds, and whether one has no token | *new*, privacy/search | `privacy_scan`, `commit_finds`, `release_finds`; the "its token" test in `no_key_hint` and `privacy_history`. `commit_finds` keeps its own git call, which stops when git fails: a failed search must not read as clean |
| 4.4 | A commit's files with mode and blob | *new*, base/git, which stops when git fails | `export_tree`, `tree_at` |

### Part 5: pages, decisions, data (about 50 to 65 lines)

| # | The job | Stays | Now also done in |
|---|---|---|---|
| 5.1 | The findings about a repo's pages | `file_findings`, pages/findings, giving its steps' results too | `cmd_survey` and `home_findings` (update) each run the same steps again. `form_entries` stays: the hook reads only the pages a commit touches |
| 5.2 | A finding's id | `finding_id`, moved to systems | `move_entries`, `remap_contradictions`, `unanswered_ending`, `cmd_update` |
| 5.3 | What a decision supersedes, and what superseded it | `superseded_ids`, moved to decisions/records; `hold_chain` | `replaced`, which stays as its filter for accepted entries; by hand in `cmd_decision` and `changed_decisions`. `cmd_decision` also walks the later records by hand |
| 5.4 | SQL split into statements | *new*, data: knows comments, quotes and `$$` bodies | `d23_problems`, `parse_dump` |
| 5.5 | Is a git hook jig's | *new*, hooks/install, by `HOOK_MARKERS` | `foreign_hooks`, `unused_hooks`, `cmd_install_hooks`, `cmd_survey` |
| 5.6 | Code with no effect | goes | the old-name loop in `role_overrides`; loops over one-item lists in `own_name` and `board_follows`; the second lookup in `start_entry` and `decision_id`, its only use: both ids are already in one form |

## Done when
Every part:
- [ ] Each row of the part's table holds: the function under "Stays" does the job, each place named calls it, and a new search finds no other copy. The handoff note has a line per row with the search and its output, taking in places added since 222e47e0. Source: the owner, "one function ... called in all those places"
- [ ] The handoff gives `wc -l src/jig/*/*.py` before and after, and the part ends no longer than it began, except part 4. Source: the staged Intent
- [ ] Nothing jig prints, writes or refuses changes, except as "Where the copies disagree" says. The touched systems' tests pass with no test's expected text changed for any other reason. Source: Interpreted, below
- [ ] Each fact that part gives one writer has a row in `FACTS`, its system's page names the writer, and that page's Invariants points to I1. A call to it from another file makes `scripts/build_jig.py --check` fail (`modules`). Source: "Keep change 3"
- [ ] Each row whose copies share a command or a pattern has an entry in the list of what one file may hold, and `scripts/build_jig.py --check` fails on a second copy, naming its file and the function to call (`modules`). Source: the owner, "Take all your picks"
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, and so do the sections below. Source: AGENTS.md
- [ ] `marketing/FEATURES.md` has the row before the code, and `CHANGELOG.md` names each changed answer. Source: AGENTS.md

Part 1 (`utf8`, `git_env`, `python`, `board_split`, `repos`, `stored_paths`, `family`, `metarepo`, `pararepo`, `systems`, `inbox`, `staging`, `grant`, `designer`, `update`, `survey`, `export`, `merge_after_sync`):
- [ ] The check refuses a second `--is-ancestor` in a module not on its entry, and names `is_ancestor`. Source: the owner, "Take all your picks"
- [ ] With a repo listed in another case than the disk's, on a disk that ignores case: `jig repos` marks it `← here`, its alias names it, `jig inbox` reads a message addressed to that alias and doesn't set it aside, a grant on it covers it, and a member finds its metarepo. Where the test's disk tells case apart, the test says so and skips. Source: 1.16
- [ ] A new code file with a non-ASCII name that no system claims is refused, as an ASCII one is. Source: 1.3
- [ ] `jig survey` lists a tracked page with a non-ASCII name under its own name. Source: 1.9
- [ ] With `GIT_DIR` set to one repo, as in a hook, `repo_trunk` on another repo's checkout gives what it gives with `GIT_DIR` unset. Source: 1.1
- [ ] `grep -rnE 'global (AUTO_MERGE|GENRES)' src/jig` finds one line for each, in `base/git.py` and `systems/forms.py`, and a search for each setter's calls finds one. Source: the staged file, "stop being changed while jig runs"

Part 2 (`next`, `cheaper_rounds`, `worktrees`, `merge_after_sync`, `reserve_order`, `rig`, `close`, `items`, `rules`, `workflow`, `grant`):
- [ ] The check refuses a second `^Spec:` pattern, and names the reader behind `Note`. Source: the owner, "Take all your picks"
- [ ] `grep -rnE '\^(Commit|Spec|Partial|Id):' src/jig` finds only `roadmap/states.py`. Source: 2.1
- [ ] `jig gate` refuses a note whose fold-in is its last section and has an open line. Source: 2.6
- [ ] Each command in 2.5, its commit refused by a hook, says and leaves what it does today. Source: 2.5

Part 3 (`roadmap`, `roadmap_edit`, `entries`, `waiting`, `family_items`, `staging`, `staging_batches`, `items`, `rig`, `tests/roadmap.py`):
- [ ] The check refuses a second place that writes an untracked folder's `.gitignore`, and names the function 3.4 made. Source: the owner, "Take all your picks"
- [ ] Taking an item off the roadmap, moving it and splitting it leave the same file as before, byte for byte, on the tests' roadmaps, one of which has a phase that waits on the item itself. Source: 3.1

Part 4 (`families`, `privacy`, `export`, `touches`, `grant`):
- [ ] The check refuses a second test for `"its token"`, and names the function 4.3 made. Source: the owner, "Take all your picks"
- [ ] `f"{name}"` and `"" + name` on a `RepoName` raise, and the error names both exits. Source: "Keep change 2"
- [ ] A grant naming a repo outside the family records its token, and still covers it. Source: 4.1

Part 5 (`findings`, `page_contract`, `homes`, `survey`, `update`, `decisions`, `supersede`, `touches`, `data`):
- [ ] The check refuses a second read of `HOOK_MARKERS`, and names the function 5.5 made. Source: the owner, "Take all your picks"
- [ ] In a repo whose glossary and guide are shaped like pages, `jig survey` and `jig update` list the same page findings, and neither asks those two for the page contract. Source: 5.1
- [ ] `jig update` drops a deferral of a page's contract finding once the page meets the contract. Source: 5.1
- [ ] A migration that creates a function whose `$$` body holds a `;` and then a `DELETE FROM` is refused once, by the line the function starts on. With the `jig D23` line before the function it passes; with that line only inside the body it doesn't. A drop inside `/* */` passes. Source: 5.4
- [ ] With a `pre-commit` of the repo's own that mentions "jig hook", `jig survey` says jig's hooks aren't there. Source: 5.5

## Out of scope
Looked at, and left alone:
- **Already done**: who may push a `jig/messages/` branch (that branch is gone); what may land on a docs-only repo's trunk (`needs_merge` alone judges it); what a push is judged on (`meta_problems` and `privacy_finds`, for the hook, the release and `jig privacy`); a spec's state from its notes (`full_notes` and `newest_notes`); the "Keep in step" comment (gone); reading a staged decisions file (`staged_records`); hashing a cited text (`cite_read`).
- **Already one owner**: an item's id is written by `new_item_id` alone (items). How the repos list stores a path is on `FACTS`. The rest of "a path's layout" is 1.2, 1.15 and 2.8.
- **Other specs'**: which checks are owed and the check log (`check-records`); what changed since a review (`handoff-review-flow`); whether a repo has a database (`bug-docs-only-and-designer-folder`); whether a wait has ended (`bug-waits-end-early`).
- **Different answers on purpose**:
  - The file names a commit adds (`commit_finds`): it must stop when git fails, where `diff_names` gives none.
  - A repo's own name in `repo_identity`, `meta_names` and `board_follows`, which must not fall back to the folder's name; and in `cmd_send`, `cmd_roadmap`, `cmd_release` and `RepoLinks`, which read trunk's config, not the working tree's.
  - `cwd_env`, which leaves the hook's own repo its variables.
  - A checkout's trunk in `grant_trunk` and `cmd_update`: one treats an empty setting differently, the other reads the config it is updating.
  - A Markdown section: `md_section` ends at any `# ` line, and `spec_section` doesn't, since a comment in a code block would cut a spec short. `fill_roles` needs positions.
  - The roles a spec sets: `spec_settings` fills in defaults, and `review_shortfall` warns only on what the spec itself writes.
  - A spec in flight: `rig_items` names an open job's reopened spec as both spec and job, and `in_flight_specs` leaves it out.
  - An item's file by its id: `item_split` and `sender_half` read the working tree, `item_index` a commit.
  - Is a file binary: `export_tree` looks at the first 8,000 bytes, `claim_texts` at the whole file, and `blob_text` knows UTF-16.
  - The name searches as one: a repo's or person's name in any spelling, an item's id, a file's path and a record's number each match by their own rule. Only repeats within a kind join (3.3, 4.2, 4.3).
  - D19's two searches: one looks for the development mark in a migration, the other for a password in a URL.
  - `stray_worktree`'s ancestor test, where a failed read must not count as "no".
  - "Which repo is this" (`my_entry`, which counts a second clone) and "is this the listed checkout" (`addressed_here`, which doesn't).
  - Is a path inside a folder (`cmd_designer`, `escapes`), is a file in the staging folder (`held_in_roadmap`), and jig's own scratch checkouts, whose paths both come from git.
- **The decision code** (`src/jig/decisions/`, 1,986 lines), whose near-copies `review-to-cut` leaves to this spec. Every reader already goes through one text, the log (`records_log`). What repeats is in 1.3, 1.9, 2.7, 5.3 and 5.6. Left alone: `norm_id`, `move_key` and `ref_id`, which read a person's typing, a changelog line and a record's own reference; and `claims_of_id` and `claims_of_term`, which mark a line home, pointer or copy by different rules.
- **Lists in place of code**: no row. Where jig matches variants of a name, the list is already the owner's (`aliases` in the repos list, the names and emails of `jig privacy identity`).
- **Not a repeated job**: update's lists of old forms. Each asks about one old shape, and goes when no repo holds it. `at_rev` is a second name for `show_at`: dropping it rewrites about 30 calls to save two lines.

## Touches
- `src/jig/`: the files the tables name, and `plugin/templates/jig/jig.py`, built from them
- `scripts/build_jig.py` (`FACTS`, and the list of what one file may hold)
- The pages of systems that gain a writer: `docs/board.md`, `registry.md`, `family.md`, `roadmaps.md`, `pages.md`, `base.md`
- `tests/`: the sections above
- `marketing/FEATURES.md`, `CHANGELOG.md`

Found with `grep -rnE` over `src/jig` for each command, key and pattern in the tables (such as `--is-ancestor`, `--name-only`, `"ls-files"`, `git-common-dir|git_common`, `\.resolve\(\)`, `JOBS\) or`, `"commit", "-q"`), then by opening each hit.

## Alternatives considered
- One job for all of it: rejected because a reviewer can't hold 38 changes across every system in one sitting; reason is [assumed]
- Only the copies that disagree today (1.1, 1.3, 1.9, 1.16, 2.6, 4.1, 5.1, 5.4, 5.5): rejected because the owner asked for every repeated job, and the next wrong answer starts as a copy that still agrees; reason is [seen]
- Highest layer first: rejected because each part would then be rewritten when the function under it moves; reason is [assumed]
- One search function for every kind of name: rejected because the kinds match by different rules, and one function would be those rules behind a switch; reason is [seen]
- `AUTO_MERGE` and `GENRES` passed as arguments: rejected because `base` and `merging_commits` are called from about 15 places, and `GENRES` is read in six files, each of which would pass on a value it doesn't use. One setter, called once at the start, meets the ask; reason is [seen]

## Decisions
- The owner, 2026-12-29, on four questions put with a recommendation each: "Take all your picks". What was picked:
  - All 38 rows are built.
  - They are built as five jobs, one after another, in the order of the parts.
  - `RepoName` covers the text jig writes into a repo: files, commit messages and text a session pastes into them. What jig prints keeps plain names. This narrows "Keep change 2", which gave a name two exits wherever it goes; the privacy search still checks every commit for these names.
  - jig's own check refuses a second copy of a read, not only of a write: a short list in `scripts/build_jig.py` of commands and patterns, each with the one file that may hold it and the function to call instead.
- Interpreted: that list is read by `--check`, as `FACTS` is, and is for this repo only: nothing in `plugin/` knows it. An entry may name a further file only where Out of scope keeps a different answer there, as `stray_worktree`'s ancestor test. A row whose job has no command or pattern a search can find gets no entry, and the handoff says which.
- Interpreted: a row joins only places that give the same answer today, or says which answer wins. For a folder, the disk decides, as `bug-repos-case` does. For the page contract, survey's answer: its report is the one the owner answers from.
- Interpreted: `is_checkout` stays, as the question about an entry in the repos list. Its test moves down to `same_folder`, since half the places hold two paths and no entry.
- Interpreted: adding rows to `FACTS` needs no new word. I1 asks for one only when a fact leaves the list. I1 is also the Invariant the staged file asks a page to state: the page points to it, as `docs/pages.md` has pages do.
- Interpreted: built after `standards-rulesets`, as the roadmap's build order has it: `RepoName` follows a rule that spec writes. That also puts it after `check-records` and `handoff-review-flow`, which rewrite code part 2 joins.
- Interpreted: functions that two later jobs may rewrite (`cmd_designer` in `equal-designers`, the export's in `unified-exports`) are joined as they stand when the part opens.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
