# bug-folders-old-paths: 0.18 code reading what still holds 0.17's paths, closed as a class

Source: the hubnode, 2026-11-28, Bug workflow at jig-folders' third strike. The symptom: "three
review rounds in a row ended blocking". Round 1 (review-work at e37ce39) found 5 blocking, round 2
(review-change e37ce39..6d0f009) found 2, and round 3 (review-change 6d0f009..0990c24) found 1
blocking, 2 should-fix and 3 optional. In each round the blocking finding was "another place where
jig.py reads or writes a jig path without knowing the layout moved".

Bug-for: jig-folders

## Why
- Q: Why did three reviews in a row end blocking? A: Each one found more jig.py sites that read a jig path at a revision, in a note or in another repo as if 0.17's paths were gone.
- Q: Why did each fix leave sites behind? A: Each fix closed what was named, plus the siblings that used the same git verb. 0990c24 called the class closed: "every read … at a revision goes through show_at".
- Q: Why was the class drawn by verb? A: The spec never lists what keeps 0.17 paths after the move. So nothing could be checked against a list, and each reviewer found the next case with a new grep. Root.

The root has a second half. The spec doesn't say what a 0.18 repo does with a family repo still on
0.17. The job decided each site on its own: reads fall back, `move`/`roadmap --edit` refuse, and
`move-in` writes. Round 3's O2 is the result.

## Givens
Line numbers are at dc7db0b, in `plugin/templates/jig/jig.py`. jig.py is unchanged from 0990c24.
The merge brought in only specs and the designer skill.

What still holds 0.17 paths after a repo's move. History is never rewritten, and the family
updates one repo at a time:
- [seen] **Own history**: commits, parents and tags from before the move hold `.jig/decisions.md`,
  `.jig/specs/`, `.jig/handoffs/`, `.jig/jobs.json`, `.jig/roadmap.json`.
- [seen] **Landed notes**: the `Spec:` lines keep `.jig/specs/x.md` (`note_spec`, 12720:
  "notes are history, never rewritten").
- [seen] **Another family repo still on 0.17**: its trunk, its tags and its working tree. Rounds 1
  and 2 each found these.
- [seen] **The window between update's runs**: the checker is committed and the files aren't moved
  yet. This is round 1's B2 failure 2, and the deferred `has_log` row (`.jig/ledgers/deferred.md`, 2026-11-28).

What the job built for them. It is one helper per git verb, not one per input:
- [seen] `show_at` (661): `git show rev:path`, falling back to the old path.
- [seen] `jp` (14834): working-tree reads.
- [seen] `trunk_path` (7220) and `refuse_flat` (19595): writes into another repo.
- [seen] `flat_renames` (6310): the move commit's renames.
- [seen] `flat_of`/`note_spec`: paths written in content.
- [seen] `Specs.ls` (11421): a tree listing with its own fallback.
- [seen] There is no helper for a pathspec (`git log/ls-tree/grep/diff -- <path>`) or an existence
  test (`cat-file -t rev:path`). The sites that use those verbs are still open.

Every round's findings fit this table:
- [seen] R1 named `git show` reads of trunk, a regex for a path in a buffer row, `Spec:` in notes,
  the hooks' working-tree reads, and the staged specs' text.
- [seen] R2 named `git show` at a parent or HEAD, plus the writes into another repo.
- [seen] R3 named `git log -- LOG, IDEAS`, `cat-file`, `ls-tree`, and refuse_flat deciding by the
  working tree.

Round 3's open findings:
- [seen] B1 is round 3's own repro. In a throwaway repo, `log_rules('main', staged=True)` on a
  staged move returned "M2 … D-006 supersedes D-005, which has no entry in .jig/product/decisions.md
  or in main's history of it". `highest_id(history=True)` returned 6 when D-012 had been removed
  before the move. The sites are `in_log_history` 6999, `holds_now` 7633 and `highest_id` 17438.
  The siblings it names are `opened()` 1408 (`-- JOBS`) and the staging roadmap check 11164
  (`-- ROADMAP`).
- [seen] S1 is round 3's repro: `body_at('HEAD', '.jig/product/decisions.md')` is None on a flat HEAD,
  while `show_at` returns the text. The site is 10348.
- [seen] S2 is from round 3's reading: `meta_citations` AT mode `ls-tree pin` (10149), and
  `merged_registers` `ls-tree old/new -- LOG` (10032).
- [seen] O1: `refuse_flat` asks `old_board(loc)`, which is the working tree. `trunk_path` asks the
  trunk (7227).
- [seen] O2: `cmd_move_in` writes into a 0.17 metarepo through `trunk_path`. Every other cross-repo
  writer refuses.
- [seen] O3: the history check at 6437-6439 exempts every `.jig/` path but LOG, while M4 (6390)
  also holds IDEAS. The "Keep in step" comment there says they should match.

Sites outside round 3's list, from a pass over every `git(` call that names a jig path constant:
- [seen] **`waiting_specs` (1612–1627) skips both fallbacks.** It reads notes' `Spec:` through
  `spec_key`, not `note_spec`, and asks `cat-file -t {tag}:{new path}`.
  - I reproduced it in a throwaway repo, with `JIG_CONFIG`/`XDG_CONFIG_HOME` set and the job's
    jig.py from `jig init`. Spec `a` has a landed note `Spec: .jig/specs/a.md`. Spec `b` is held
    only by tag v0.1.0 at `.jig/specs/b.md`. Both were git-mv'd to `.jig/project/specs/`.
  - `waiting_specs` returned both. With the note rewritten to the new path, it returned only `b`.
  - So after an update, `jig rig` lists every spec that already landed as a ready spec, and
    `jig open` and `consolidate` treat it as waiting. This is round 1's B3, at a reader B3's fix
    didn't reach.
- [seen] **The move commit ends a part of the work.** `job_chain` (2732) and `this_part` (2762) look
  for "a commit adding a note" with `--diff-filter=A -- .jig/process/handoffs/`. The pathspec leaves
  out the old path, so git shows the move's renames as adds.
  - Same throwaway repo: c1 adds `.jig/handoffs/main-….md`, c2 git-mvs it into `process/handoffs/`,
    c3 is work. `job_chain('HEAD')` and `this_part` both returned only `[c3]`.
  - The comment at 2730 says "a note renamed, ended no task". This one does. Working alone across
    an update, the strikes reset and a full review is asked again. That errs strict, but it is
    wrong.
- [assumed] These are found by reading only, not reproduced:
  - `converted_versions` 8119 (`log --diff-filter=A -- LOG`).
  - `existed_on_trunk` 728 and `has_log` 694, both `ls-tree trunk -- path`.
  - P2's buffer diff 9314 (`diff base(trunk) -- BUFFER`): over the move commit, it shows the buffer
    as wholly added.
  - The pararepo's `specs_then` 9248.
  - `stage_pin_bumps`' `git grep` in a pararepo (9938): its `:!{HANDOFFS}` and its `startswith`
    filter use the new paths only, so a 0.17 pararepo's citations in its log, specs, ledgers and
    process are dropped.
  - All of these share the same shape. Whether each one fires depends on the history it meets.

Sites checked and found safe:
- [seen] Reads of a job branch against trunk (2796, 2801, 3795, 9296, 9302, 9631) and index reads
  (`:path`): `jig update` refuses open jobs, so every job branch and index is post-move.
- [assumed] The earlier layout moves in `LAYOUT` (claude-lane, `.aidev/`, `jig/`) came before the
  log, the notes' history readers and the family. That is why none of them met this class.

## One layer up
- **Sibling paths.** Two earlier transitions had the same shape: `roadmap.md` to `roadmap.json`
  (`ROADMAP_EITHER`), and `CHANGELOG.md` to the log (`has_log`, `holds_old_log`). Each was solved
  reader by reader, which held because each had only a few readers. [seen]
  - This move changes the meaning of 19 path constants read by hundreds of call sites. Solving it
    reader by reader is what produced three rounds.
- **What's structurally different.** A constant now means "the path in the layout now", but every
  input above holds "the path in the layout then". Every git verb has to be told both paths.
  `show_at` tells only `git show`.
- **Existing patterns that already solve it.** `show_at`, `Specs.ls`'s fallback and `flat_renames`
  each cover one verb correctly. Missing are a pathspec helper, an existence helper, and something
  that stops a new raw call. The two places nothing reaches yet, the pathspec and existence verbs,
  are exactly where round 3 and this inventory found the open sites.
- **The family half.** jig already has a path for a family repo it can't use: "Where the other repo
  can't be reached the line passes with a warning" (7238, `unreachable_line` 3053). A repo on an
  older layout could take that path instead of being read with fallbacks. That choice is the
  owner's (Questions).

## Correction
This changes what produces the sites, not each symptom.

1. **The inputs are named.** This spec's Done when is the list of what holds 0.17 paths, with one
   observable each. The work checks against the list, not against the last review.
2. **One reader per verb, used everywhere.** These sit beside `show_at`, by the same rule:
   - `flat_paths(*paths)`: each jig path and its `flat_of` twin, for every pathspec. These are
     `git log/ls-tree/grep/diff -- …`, and `:!` exclusions, which take both too.
   - `exists_at(rev, path, cwd)`: `cat-file -t`/`ls-tree`, falling back to the old path.
     `body_at`, `has_log`, `existed_on_trunk`, `waiting_specs`' tag test, `meta_citations`'
     listing and `merged_registers` all read through it.
   - The `-M --diff-filter=A` note searches (`job_chain`, `this_part`, `converted_versions`) also
     drop the commits `flat_renames` names, so the move is no add.
   - `waiting_specs` reads notes through `note_spec`, as `completing_notes` does.
   - O3's history check exempts what M4 exempts, both read from one tuple.
   - The layout test becomes one function: does this repo's trunk keep `OLD_CONFIG` and not
     `CONFIG`. `trunk_path` and `refuse_flat` both use it, so O1 falls out.
3. **A guard, so a fourth round can't happen by omission.** A smoke case parses jig.py (`ast`) and
   fails on any `git(...)` call that names a jig path constant (or a `{DIR}/product|project|process`
   literal), at a revision or in a pathspec, without going through these helpers.
   - The verbs: show, log, ls-tree, cat-file, grep, diff, rev-parse, blame, rev-list, diff-tree,
     whatchanged, shortlog, archive and merge-tree.
   - The calls: `git`, `git_raw`, `subprocess.run`/`check_output`/`Popen` with a literal list
     starting `"git"`, a function nested in another whose body runs git (called by its bare name
     there), and the wrappers that pass paths on as they are: `grep_hits`, `blob`, and
     `head_texts`/`head_texts_at` (their path list; `head_texts_at` with the index, `":"`, is fine).
   - The arguments it reads: literals, f-strings, `+` concatenations, a conditional's two arms, a
     literal list unpacked (`*[…]`), and a local name: a list name is read back to every list
     assignment, `+=`, `.append` and `.extend` in the same function; a bare name to every string,
     f-string or concatenation assigned to it there.
   - It fires on a `rev:path` of those forms (a `:` followed by a value, or a literal `rev:.jig/…`),
     on a jig name anywhere in a read call's arguments, `--` or not, on any non-literal argument
     after `--`, and on a call whose verb it can't find among those arguments (a verb passed in).
   - What it can't see: a path that comes from a listing and is filtered (round 5's O1), and an
     argument built by a call it doesn't follow (a function returning a ref). Those are judged by
     the inventory below, not by the guard.
   - Exemptions are per call: a `# jig-path: <reason>` comment on the call's own lines (round 4's
     S1). A function named like a reader gets nothing from its name.
   - It lives in `tests/smoke.sh`, which the job shares. `.jig/scripts/check.sh` is jig's
     installed copy and changes only by `/jig:update` (AGENTS.md).
4. **One fixture runs every input.** The `folders` section gains a 0.17 history moved by `jig
   update`, and each Done-when observable is a case on it.

This is a correction, not a workaround. No `WORKAROUND:` comment and no ledger row.

## Questions for the owner
1. **A family repo still on 0.17's layout.** What does a 0.18 repo do with it?
   - (a) Read it with fallbacks, as now. Finish the reads (`stage_pin_bumps`' grep), and keep every
     write refused but move-in's (question 2).
   - (b) Treat it as unreachable. The family rules that read it pass with the existing "can't be
     reached" warning, naming `/jig:update` there. Every write refuses, and the fallbacks for
     another repo (`load_meta`/`load_para` of a peer, `trunk_show`, `released_tags`, `yanked_pin`,
     `trunk_path` and the 9938 grep) come out.
   - Either way the repo's own history keeps its fallbacks, since history never changes.
   - (b) is smaller and reuses a path jig has. It also means a family's rules go quiet, with a
     warning, until every repo in it has updated.
2. **Round 3's O2: move-in into a 0.17 metarepo.** Answered by 1(b) (Decisions). This is asked only if question 1 is (a). Keep
   writing at that repo's layout through `trunk_path`, or refuse the way `move` and `roadmap --edit`
   do? The owner's note, as round 3 quotes it, is "only refuses writes into a 0.17 family repo and
   adds no layout-aware roadmap writes". Move-in is one such write.

## Round 3's open findings, and what happens to each
| Finding | What happens |
|---|---|
| B1 `in_log_history`, `holds_now`, `highest_id(history=True)`, plus `opened()` and the staging roadmap check | Fixed by `flat_paths` (Correction 2). Done-when items 1–4 |
| S1 `body_at` on a flat HEAD | Fixed by `exists_at`. Done-when 5 |
| S2 `meta_citations` AT mode, `merged_registers` | Fixed by `exists_at`. These read the repo's own and its metarepo's tags, which is history, so the fix holds whatever question 1 says. Done-when 6 |
| O1 `refuse_flat` decides by the working tree | Fixed: the one layout test decides by trunk, as `trunk_path` does. Done-when 7 |
| O2 move-in's asymmetry | Owner's question 2. Under question 1 (b) it refuses with the rest |
| O3 history check vs M4 on IDEAS | Fixed: one tuple both read. The line is one this job's delta edits, and its comment asks the two to match. Done-when 8 |

The deferred `has_log` row (2026-11-28) is fixed too, through `exists_at`. This job marks the row
fixed in `.jig/ledgers/deferred.md`, which is an append file.

## Intent
Every place a 0.18 jig meets a 0.17 path reads it where it is: in history, tags, notes, the window
between update's runs, and (as the owner rules) a family repo not yet updated. A smoke guard
refuses any new raw read, so the class stays closed.

## The ways a jig path reaches git, as the guard checks them
Round 4 asked for this list first, and the fix is checked against it. The guard (Correction 3)
checks the shapes it names there, so a new call of those shapes either reads through a two-layout
reader or carries its reason; what it can't see is said there too.

The shapes, and the calls of each:
- **Readers that know both layouts.** `show_at` (`rev:path`, then 0.17's), `exists_at`
  (`cat-file -t`, the same), `body_at` (through `exists_at`), `Snapshot.ls` and `Snapshot.show`,
  `Board.load` (trunk's board at either layout), `flat_layout` (asks trunk for each board), and
  `trunk_show`: this repo's own trunk through `show_at` (round 4's S2), another family repo's plainly,
  since `family_loc` lets only a repo on the folders be read. 69 functions read through these.
- **Pathspecs, with `--`.** Through `flat_paths`, which adds each jig path's 0.17 twin, `:!`
  exclusions too: `has_log`, `existed_on_trunk`, `opened`, `job_chain`, `this_part`,
  `bug_specs_at`, `cmd_survey`, `in_log_history`, `removed_entry`, `converted_versions`,
  `para_problems`, `para_rules` (twice), `sync_meta`, `merged_registers` (twice), `body_at`,
  `removal` (round 4's B1), `contract_removals`, `cmd_staging` (twice), `highest_id`.
- **Pathspecs without `--`.** None. The guard flags a jig name anywhere in a read call's arguments.
- **`rev:path` f-strings, concatenations and literals.** Every one left is in a reader above, or is
  marked with its reason (below). No concatenation and no literal `rev:.jig/…` is left.
- **Wrappers that pass paths on as they are.** `git`, `git_raw`, `grep_hits` (`git grep`), `blob`
  (`git show` as bytes), `head_texts` (`cat-file --batch`, `rev:path` on stdin) and `head_texts_at`
  (`git show` per path; called only with the index), the local `run()` helpers that write a
  proposal's commit (in a worktree) and a branch's tree (by plumbing), and
  `subprocess.run(["git", …])` elsewhere (`replay_sync`, `is_ancestor` and the remote test: no
  paths). `changed_paths` takes no path; its `*args` are read back by the guard.
- **A verb passed in.** `trunk_answers`' `specs_of(*rng)`: its callers pass `show` and `diff`, and its
  pathspec is `spec_dirs`, both layouts' spec folders. Marked with that reason.
- **Unpacked arguments.** `changed_paths` and `Snapshot.ls` (`*args`), `changed_rows`,
  `terms_changed` and `entries_moved` (`*paths`), `meta_rules` (`*md`), `contract_removals`
  (`*flat_paths(...)`).
- **The index (`:path`).** `in_index`, `roadmap_raw`, `number_placeholders`, `Snapshot.show`: an
  update stages the folders, so the index is on them.

The marked calls, by their reason:
- A job's branch or its merge (update refuses open jobs, so a job's history is on the folders):
  `handoff_notes`, `gate_holds`, `cmd_merge`, `job_specs`, `sync_resolutions`, `changed_since`,
  `deferred_deleted`'s rows, `bug_spec_for`, `next_step`, `chain_step`, `cmd_gate`, `para_rules`'
  job diffs, `unreleased_proposals`' job diff.
- Trunk, read only while a job is open (`jig open` dies on a 0.17 board, so no job exists while
  trunk is still on 0.17's layout): `review_shortfall`, `unreleased_proposals` (twice).
- The staged change against trunk (the move's own commit is judged at the new paths):
  `check_rules`, `meta_rules`, `added_lines`.
- Files the folders don't move: CHANGELOG.md (`changelog_only_grows`, `made_by_release`), pages and
  registers (`changed_rows`, `decision_citers`, `terms_changed`' register, `accepted_before`), the
  glossary (`glossary_at`), decision records (`record_plan`, `stale_board_names`), and `.jig/jig.py`
  (`trunk_stamp`).
- Entry files as `entry_paths` names them now (`terms_changed`, `entries_moved`): of jig's files
  only the log and ideas file are entries, and `entries_at` reads those.
- A path the same revision's own listing gave (`highest_on_trunk`, `bug_specs_at`'s show).
- Another family repo, read only once its trunk is on the folders (`stage_pin_bumps`' grep,
  `cmd_move_in`'s branch, `trunk_show`'s plain read).
- 0.16's roadmap path itself (`meta_problems`), and a pattern, not a path, after `--` (`used_in`).
- Paths from the same revision's own listing, read at that revision (`meta_citations`' `head_texts`).
- The readers' and wrappers' own raw calls, `run()` helpers included.

## Done when
- [ ] Fixture: a 0.17 repo whose log has `D-006 … Supersedes D-005`, with D-005's block removed,
  and D-012 written then removed. `jig update` moves it in two runs. The move's commit passes
  the hook. After it, a commit that edits the log passes M2. `jig merge --number` hands out 13,
  not 6 or 12.
- [ ] Same fixture: `holds_now` finds D-005's successor. The job open across the move gets its real
  open date from `opened()`, not the move's.
- [ ] Same fixture: a staged roadmap change applied before the move resolves after it.
- [ ] Same fixture: `waiting_specs` is empty for a spec whose landed note says `Spec:
  .jig/specs/a.md`, and for one held only by a pre-move tag. `jig rig` lists neither as ready.
- [ ] `body_at('HEAD', LOG)` on a flat HEAD returns the log's text. `jig update`'s dry runs before
  the move list no live metarepo pointer as dangling.
- [ ] A metarepo's first release after its move reads its pararepos' citations at the previous
  0.17 tag. A citation that was already dangling is not reported as broken by this release.
  `merged_registers` sees the 0.17 tag's log.
- [ ] O1: with the checker committed and `update --apply` run but the move uncommitted, a family
  repo's write into it refuses.
- [ ] O3: a direct trunk commit to the ideas file that M4 refuses also fails the history check.
- [ ] Working alone across the move, `job_chain` and `this_part` don't cut at the move commit. The
  fixture shows the chain running back to the last real note.
- [ ] The guard fires. Run against 0990c24's jig.py, the new smoke case fails and names at least
  `in_log_history`, `holds_now`, `highest_id`, `body_at` and `waiting_specs`. At the fix it passes,
  and every exemption has its reason.
- [ ] The symptom is gone: the review-change of this correction ends with no blocking finding of a
  jig path read at the wrong layout.
- [ ] The owner's answers to questions 1 and 2 are built as given, with one case each in `folders`.
- [ ] Once a family repo on 0.17's layout is updated (`jig update --apply`, committed on its trunk),
  the same commands read it with no warning and write into it with no refusal; decided by that
  repo's trunk, as the layout test is (a case in `folders`).
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and `… smoke.sh folders` pass. The full
  suite runs at the gate.

## Out of scope
- Rewriting history, tags or landed notes to the new paths. History is the record, and `note_spec`'s
  rule stands.
- The staged `jig-0.17.0-upgrade` specs. The owner ruled on 2026-11-28 to re-stage them after this
  job merges (jig-folders.md, Decisions).

## Touches
- `plugin/templates/jig/jig.py` (`flat_paths`, `exists_at`, the layout test, and every site in Givens)
- `tests/smoke.sh` (`folders`: the fixture, its cases and the guard)
- `.jig/ledgers/deferred.md` (the `has_log` row marked fixed)

## Alternatives considered
- Fix round 3's sites one by one, as rounds 1 and 2 did — rejected because that is what left
  `waiting_specs` and the part cut open after three rounds — this reason is [seen].
- Make `git()` itself rewrite every jig path in its arguments — rejected because some calls mean
  the new path only (`git add`, `trunk_path`'s probe, the move's own staging), and a wrapper that
  guesses is a hidden rule nobody can read at the call — this reason is [seen] (7227, 15506).
- Put the guard in `.jig/scripts/check.sh` — rejected because that file is jig's installed copy and
  changes only by `/jig:update` (AGENTS.md); smoke is the job's to change — this reason is [seen].
- Refuse to run 0.18 at all over a repo with pre-move history — rejected because every adopting
  repo has that history, so 0.18 could never run — this reason is [seen].

## Round 4's findings, and what happens to each
| Finding | What happens |
|---|---|
| B1 `removal()` reads a pointer's history at the new path | `*flat_paths(path)`; the function exemption is gone. Two `folders` cases: update's dry runs, before and after the move, name the commit that took D-005 and offer its buffer row |
| B2 Done-when 5 and 6 had no real case | `folders` cases on a 0.17.1 family: no live pointer (D-004) listed as dangling in the dry runs, the release after M's move asks R about D-002 and not the citation already dangling, and R's sync reads M's register as a register |
| S1 the guard covers only its own shapes | Rewritten as Correction 3 says; it fails on each of the reviewer's six probes (a `folders` case) |
| S2 `trunk_show` lost this repo's fallback | `show_at` when the checkout is this repo: the smaller of the two |
| S3 unreachable sites don't name `/jig:update` | `unreached()` on each name, and `reach_fix()` in place of "`jig repos add meta`" for a repo already listed |
| O1 staging's forward decides by the working tree | It refuses through `refuse_flat`, by trunk; the docstring says so |
| O2 three cases retyped the expression | They run `jig staging resolve`, `converted_versions` and `jig merge` (D-013) |
| O3 exemptions with no site | Gone with S1's per-call marks |
| O4 the merge-log mkdir | Named in the handoff note |

Also found while fixing: own-history reads at `highest_on_trunk` (trunk's listing matched where it
is now), `bug_specs_at` (`flat_paths`) and `cmd_survey` (`flat_paths`).

## Round 5's findings, and what happens to each
| Finding | What happens |
|---|---|
| S1 staging's forward runs the layout test before it knows the checkout is there | The `.jig/` check comes first, as at every other `refuse_flat` caller; a `report_fixes` case: a listed repo whose checkout is gone gets the clean refusal, no traceback |
| S2 the guard misses shapes Correction 3 claims | The middle option: `head_texts`/`head_texts_at` and nested git helpers are followed, an unresolved verb fails unless marked (`specs_of` marked and listed), names are read back to string assignments and `.append`/`.extend`; the five new probes fail it (a `folders` case); Correction 3 and the inventory name exactly those shapes |
| O1 `meta_citations` skips this repo's own 0.17 files between update's runs | A deferred.md row at the handoff, with its reason |
| O2 the id-only pointer | A deferred.md row (older than this job) |
| O3 three marks named a job's branch for a trunk read | Reworded to say trunk |
| O4 `removal()`'s rename for a whole-file pointer from before the move | A deferred.md row at the handoff, with its reason |

## Decisions
- The inputs that hold 0.17 paths are named once, in Done when, and the guard is the proof that no
  new read skips them. A review-change checks against the list, not against the last review.
- Question 1: (b). The owner, 2026-11-28: "I think (b) as long as the unreachable status goes away
  when the family repo is updated". A family repo whose trunk keeps 0.17's layout is unreachable:
  the family rules that read it pass with the "can't be reached" warning, naming `/jig:update`
  there, and every write into it refuses, move-in included. Reads of another repo's old paths come
  out; this repo's own history keeps its fallbacks. Once that repo's update is committed on its
  trunk, the same commands read it with no warning and no refusal.
- Question 2: answered by 1(b): move-in into a 0.17 metarepo refuses, as `move` and `roadmap --edit` do.
- Round 4 (review-change of 691bdfc, 2 blocking): the owner saw every finding and said "Yes, send
  both": B1, B2, S1–S3, and O1, O2 and O4 are taken, O3 with S1. S2 takes `show_at` for this repo's
  own trunk, the smaller choice.
- Round 5 (review-change of 3b117a4, 0 blocking): the owner saw its findings and said "Yes, both"
  to the hubnode's picks: S1, S2 by its middle option (follow the wrappers and builds, fail an
  unresolved verb, and say exactly what the guard checks), O2 and O3 now, O1 and O4 as deferred.md
  rows at the handoff.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
