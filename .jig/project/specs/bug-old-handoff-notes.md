# A metarepo's push refuses reviewed merges from before the folders

Source: another repo hubnode session / 2026-12-04 / the owner (owner), running /jig:feedback: "the push check refuses reviewed merges because it ignores notes in the old .jig/handoffs folder" (staged as feedback-another repo-2026-12-04-old-handoff-notes-block-push.md)

After its 0.19.0 update, the metarepo's pre-push hook refused four reviewed merges as "has no review on record".

## Why
1. Q: Why are reviewed merges refused at push? A: `counts_reviewed` finds each one's review, but `changed_since` lists a file the job committed after it: its handoff note.
2. Q: Why does the note count? A: `changed_since` excuses only `.jig/process/handoffs/`, the path since 0.18. A note reviewed under 0.17 sits at `.jig/handoffs/` in history.
3. Q: Why only the new path? A: The 0.18 move doubled each git pathspec with `flat_paths`, and smoke guards git calls. A test on a file name from history isn't a git call, so nothing caught it. Root.

## Givens
- [seen] On main (823535f), `plugin/templates/jig/jig.py:3342` in `changed_since` reads `not f.startswith(f"{DIR}/process/handoffs/")`. `changed_since`, `is_deferred`, `deferred_deleted`, `counts_reviewed`, `meta_problems`, `meta_rules`, `replay_sync`, `review_log` and `handoff_notes` match 0.19.0's exactly. Only the report's line numbers have moved.
- [seen] Through 0.17, notes sat at `.jig/handoffs/`, and `.jig/process/handoffs/` from 0.18. The deferred ledger sat at `.jig/ledgers/DEFERRED.md` in 0.13–0.16, `.jig/ledgers/deferred.md` in 0.17 and `.jig/process/ledgers/deferred.md` in 0.18. Since 0.19 each job has its own `.jig/process/deferred/<job>.md`. Each release's `changed_since` excused only its own paths. The report's 0.17 name, `.jig/ledgers/DEFERRED.md`, is 0.16's.
- [seen] Every release since v0.3.0 keeps jig in `.jig/` and has metarepos, so a metarepo's history holds no older layout.
- [seen] Reproduced in throwaway metarepos built on 0.16.0, 0.17.1 and 0.18.0. J committed a note after its review. K committed a note and a deferred row after its review. Both were merged by the old jig, and `git push` passed (rc 0). L edited a decision after its review and was merged with the hooks off. After main's `jig update` (each run committed), main's pre-push refused J, K and L on 0.16 and 0.17, and K and L on 0.18.
- [seen] On main's 0.17 repro, `changed_since` gives J its note, K its note and `.jig/ledgers/deferred.md`, and L `.jig/decisions.md` and its note.
- [seen] Patched copies of main's jig.py, judged on that history. With a1 (notes at either path) K is still refused, for the ledger. a2 adds every old ledger path to `is_deferred`. a3 also makes `deferred_deleted` read those paths. With a2 or a3 the push refuses only L, on all three layouts. The report's note change alone doesn't unblock a repo whose jobs deferred findings.
- [seen] On 0.17.1, job B was reviewed and got its note, then `jig sync` merged trunk and resolved the log's append conflict itself. B merged, and the push passed. After the update, B's merge is refused for `.jig/decisions.md`, even with a3. The update leaves `append_files` as `AGENTS.md`, `CHANGELOG.md`. `changed_since` judges each replayed sync by today's `append_globs(board)`. a4 also takes the `append_files` of the trunk the sync merged and `REVIEWED_LOGS`, and the push passes (rc 0). With a hand edit amended into B's sync, a4 still refuses B.
- [seen] M5 at merge time calls the same `counts_reviewed`. N and P were old-layout branches left unmerged over the update. N (note only) has "no review on record" on main and is reviewed with a1–a3. P (note, and trunk's old deferred row deleted after the review) is reviewed under a2, though 0.17.1's M5 refused it. a3 refuses it. Before any hook runs, such a branch conflicts with the update's moves (git's directory-rename and modify/delete conflicts).
- [seen] In history, `deferred_deleted` never sees a deletion. Once trunk holds the tip, its trunk adjustment equals what it subtracts. 0.17.1's pre-push let such a merge (Mx) through, and so does main with a3. Merge-time M5 refused Mx on 0.17.1.
- [seen] Only a metarepo's pre-push judges history (`hook`: no rev is judged without `meta`). `counts_reviewed` has two callers, `meta_rules` (M5) and `meta_problems`. A pararepo's or stand-alone repo's push or release isn't refused this way, which settles the report's [assumed] line.
- [seen] `cmd_merge`, `next_step`, `chain_step` and `cmd_handoff` also call `changed_since`, all on open jobs. `jig update` refuses while a job is open or a job worktree exists: the repro hit "worktree .git/jig/worktrees/L: `git worktree remove …`". So their history is on the folders already, and the change reaches them harmlessly.
- [seen] After the update, nothing in jig.py reads `.jig/process/ledgers/deferred.md` or older ledger paths except the update's conversion. `handoff_notes` reads notes at both paths at any commit.
- [seen] The update's own commits passed `meta_problems` in every repro.
- [assumed] another repo, the other metarepo, hits this if its unreleased history holds a 0.17 merge. Not checked: other repos are read-only, and the fix covers it either way.

## One layer up
- Four siblings in `changed_since` share the gap, and each one blocks a push:
  - the note excuse (the report).
  - `is_deferred`, which knows only the 0.19 folder. 0.16's, 0.17's and 0.18's ledgers count as changes. Seen blocking K.
  - `deferred_deleted`'s `rows`, which read only the 0.19 folder. It must read what `is_deferred` excuses, or a deleted old row passes M5. Seen with P under a2.
  - the sync replay's `append_globs(board)`, which takes today's board. Seen blocking B.
- These already read both layouts: `handoff_notes` (`flat_paths(HANDOFFS)`), and `meta_problems`' check of commits made on trunk (`reviewed_log`, `flat_renames`, `show_at`). So do `config_at` and `made_by_release`.
- What differs: the folders move guarded git calls (smoke `folders`: each one naming a jig path goes through `show_at`, `exists_at` or `flat_paths`). It didn't guard tests on the names those calls return.
- Patterns to copy: `flat_paths(HANDOFFS)` for notes, and `config_at(<rev>)` for what was append-only at that revision.

## Correction
A correction, in `changed_since` and its two helpers: excuse a note and a deferred row at any path jig kept them, and judge a replayed sync by the append files of its own time. Every review in that history was real and the history can't be rewritten. Recording reviews again or pushing with `--no-verify` would bypass the gate.

## Intent
A metarepo updated from 0.16, 0.17 or 0.18 can push and release history whose merges were reviewed. A merge carrying work after its review is still refused.

## Done when
- [ ] (fix fires, the symptom gone) Smoke, in `folders`: a metarepo built on 0.17.1 (`flat`, `jig init --meta`). Job J commits its note at `.jig/handoffs/` after `jig reviewed`. Job K commits a note and a row in `.jig/ledgers/deferred.md` after it. 0.17.1's jig merges both. After `jig update`, with each run committed, `git push` to a bare remote passes and prints no "has no review on record". It fails with jig.py from 823535f.
- [ ] (sync) Same repo: job B is reviewed and gets its note. `jig sync` then merges trunk over a conflict in `.jig/decisions.md` that it resolves itself, and 0.17.1 merges B. After the update, the push passes. It fails at 823535f.
- [ ] (gate still works) Same repo, the push is refused, naming each merge, for: a job that edited `.jig/decisions.md` after its review, merged with the hooks off; and a B-like sync amended with a hand edit.
- [ ] (deletion still counts) An old-layout job's note commit deletes a row of `.jig/ledgers/deferred.md`, and trunk doesn't hold its tip. `changed_since` from its reviewed commit is non-empty, so M5 at merge time refuses it, as 0.17.1's did.
- [ ] (each old ledger) `is_deferred` is true for `.jig/ledgers/DEFERRED.md`, `.jig/ledgers/deferred.md`, `.jig/process/ledgers/deferred.md` and `.jig/process/deferred/<job>.md`. It is false for another ledger, such as `.jig/process/ledgers/workarounds.md`.
- [ ] `CHANGELOG.md` has a Fixed line under Unreleased: a metarepo updated from 0.18 or earlier pushes and releases its reviewed merges again.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass (`folders`, and each section holding an M5, deferred or sync case: `metarepo`, `release`, `merge_after_sync`, `report_fixes`, `ledger_rows`).

## Out of scope
- another repo's push. It takes the fix by its own `jig update` and pushes from its own session. Other repos are read-only here.
- `deferred_deleted` judging history, where trunk already holds the tip, never sees a deleted row. That holds at every layout since 0.13 and isn't this report's symptom. M5 at merge time and `jig merge` catch it. Reported to the hubnode.
- Notes and ledgers from layouts before `.jig/` (`jig/`, `.aidev/`, claude-lane): no release with metarepos used them [seen].
- The rules text. rules-metarepo's M5 and rules-handoff describe the current layout and stay true, and docs name no old paths.

## Touches
- `plugin/templates/jig/jig.py`: `changed_since`, `is_deferred`, `deferred_deleted`, and one constant naming the old ledger paths
- `tests/smoke.sh`: the `folders` section
- `CHANGELOG.md`

## Alternatives considered
- The report's change: notes at either path, and one old ledger in `is_deferred` — rejected as incomplete. It names one old ledger (0.16's name), leaves `deferred_deleted` alone (P passes M5 under a2), and leaves synced jobs refused (B under a3) — reason is [seen]
- Excuse old paths only where the reviewed commit is on the old layout — rejected because after the update nothing reads the old ledgers, and `handoff_notes` reads notes at both paths at any commit, so a layout test would guard nothing — reason is [seen]
- For replayed syncs, add only `REVIEWED_LOGS` to today's append globs — rejected because 0.17's `append_files` also held `.jig/ledgers/**`, which the update drops. The config at the trunk the sync merged covers every layout — reason is [seen]
- In `meta_problems`, skip merges older than the update — rejected because an unreviewed merge from before it (L) would pass — reason is [seen]
- Record the reviews again, or push with `--no-verify` — rejected because a second record claims a review that didn't happen, and `--no-verify` skips the gate — reason is [seen]
- Rewrite the old notes' paths in history — rejected because that history is pushed and shared — reason is [seen]
- Extend the smoke's jig-path guard to tests on file names — rejected for a patch, because jig 1.0.0 drops pre-1.0 layouts and the conversion code that reads them — reason is [assumed]

## Decisions
- The fix doesn't detect a layout. It widens what counts as bookkeeping to every path jig ever kept it at under `.jig/`, and reads each sync's append files where the sync took them from.
- `deferred_deleted` reads exactly the files `is_deferred` excuses. Excusing a file whose deleted lines nobody reads would drop 0.17's own rule.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
