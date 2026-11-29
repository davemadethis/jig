# Handoff: jig-folders

Commit: 01251c5b997f088a1d2f4c8129b3e1413cc9bf76
Date: 2026-11-28
Spec: .jig/specs/jig-folders.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- `.jig/` sorted into `product/` (decisions.md, ideas.md), `project/` (roadmap.json, jobs.json,
  specs/, staging/, inbox/, redocument.md) and `process/` (config.json, docmap.json, rules/,
  templates/, scripts/, handoffs/, ledgers/, process.md, meta.json, para.json, meta-cache/), with
  `jig.py` at its root. `jig init` writes it; the plugin's template folder mirrors it.
- `jig update --apply` moves a 0.17 or 0.16 repo there with `git mv` in two runs when trunk's
  checker is older (STAMP 15: the first run writes `.jig/jig.py` alone, the next moves), one run
  when trunk has none. It rewrites jig's own lines naming old paths: AGENTS.md, the staging and
  inbox `.gitignore`s, the log's header, `derive.sh`'s comment, the scripts' `cd` to the root, the
  check workflow's copy, meta.json's entry_files and a pararepo's header.
- The bug spec `bug-folders-old-paths.md` (Bug-for jig-folders): every read of this repo's own
  history, tags, notes and the window between update's runs keeps 0.17's paths through `show_at`,
  `exists_at`, `body_at` and `flat_paths`. A family repo whose trunk keeps 0.17's layout is
  unreachable, named with `/jig:update` there, and every write into it refuses, until its update
  lands on its trunk (owner, 1(b)). An ast guard in the `folders` smoke section fails on any git
  read of a jig path outside those readers unless the call carries its reason.
- Also, found by the smoke: `jig update --merge-log` creates `.jig/product/` before writing the
  log, for a repo from before the log (round 4's O4).

## Done-when evidence
- Fresh `jig init` lists `jig.py process product project`: folders "a fresh init" case, PASS.
- 0.17.1 repo moved in two runs, every file `git mv`'d, jig's lines rewritten, the repo's own
  stale script listed: folders cases (two runs, jig lines, board globs, stale script, workflow
  copy, header regeneration), PASS. No checker on trunk: one run, PASS.
- From 0.16.0: folders "a 0.16.0 repo reaches the layout through the same two runs", PASS.
- Hooks, gate, merge, release and sync on the new paths, the move's commit passing a 0.17.1
  trunk's hook: folders, update, merge_log, release and the 30 touched sections; folders 43/43 at
  3b117a4's code and again within the round-5 run (folders, report_fixes, staging: 195 PASS, 1
  FAIL, the forward order fixed after); report_fixes 57/57 and staging 98/98 on 7b7b093.
- No old `.jig/` path in `plugin/`, `docs/`, `README.md` outside the move table and its tests:
  grep, at e37ce39 (round 1's "checked and fine") and unchanged in kind since.
- Homes in `rules-docs.md` and `docs/records.md` give the product/project/process test.
- The staged `jig-0.17.0-upgrade` specs: the owner ruled (2026-11-28, a4397c6) "re-stage them with
  0.18's paths once jig-folders merges"; the hubnode does that after the merge, nothing built here.
- `.jig/decisions.md` Unreleased has the Changed line and the Breaking line.
- `python3 .jig/jig.py queue -- .jig/scripts/check.sh; echo "check exit $?"` on 7b7b093: `check exit 0`.
- Interpreted: the files the owner didn't name go by the same test (process.md, meta.json,
  para.json, meta-cache/ to `process/`; redocument.md to `project/`), as the spec's Decisions say.
- Interpreted: "gated as 0.17.1's title step is" reads as the STAMP gate: an older checker on
  trunk gets the checker alone first, the move on the next run.

## Review
- Round 1, review-work at e37ce39: blocking 5 (B1–B4 fixed; B5 the owner's ruling, above).
  taken: 2 should-fix, 1 optional; deferred: 0. S1 (the guards) fixed; S2 (a FEATURES row) is in
  the gitignored `marketing/FEATURES.md` (row "`.jig/` in three folders"), not on this branch;
  O1 (meta.json's entry_files rewritten) taken.
- Round 2, review-change e37ce39..6d0f009: blocking 2, fixed (reads through `show_at`, writes into
  a 0.17 family repo refuse). taken: 1 should-fix, 1 optional; deferred: 1. `has_log` deferred,
  then fixed by the bug spec (its row marked fixed).
- Round 3, review-change 6d0f009..0990c24: blocking 1, the job's third blocking review: the bug
  spec. taken: 2 should-fix, 3 optional; deferred: 0.
- Round 4, review-change dc7db0b..691bdfc: blocking 2 (B1 `removal()`, B2 real cases for
  done-when 5 and 6), fixed. taken: 3 should-fix, 4 optional; deferred: 0. O4: the merge-log
  mkdir, named under Built.
- Round 5, review-change 691bdfc..3b117a4: blocking 0. taken: 2 should-fix, 2 optional; deferred:
  2 (O1 `meta_citations` and this repo's own files between update's runs; O4 `removal()`'s
  whole-file rename from before the move), rows in deferred.md.
- Round 6, review-change 3b117a4..7b7b093: blocking 0; the owner: "defer, hand off". taken: 0
  should-fix, 0 optional; deferred: 5 (S1, S2, O1, O2, O3), rows in deferred.md.
- Round 7, the sync with roles-help-holds (22c959c, review-change of the sync) and its S2 round
  (01251c5): blocking 0 and 0. The owner: "I'd accept the risk of s1 … Might as well roll [S2] in
  and then gate". taken: 1 should-fix (S2: the folders holds case groups its staged-file test and
  names the move, shown failing on a mutant that leaves the roadmap at .jig/roadmap.json), 0
  optional; deferred: 2 (S1 `holds_plan`'s names against untracked staged docs, O1 the sections
  the batch's full suite covers), rows in deferred.md. The review of 01251c5: its two optionals,
  the S1 row's wording, not taken (the hubnode's call).

## Fold-in
- [x] docs/commands.md — updated: its path names the new layout; the update and init lines still describe what the commands do   (26 files)
- [x] docs/hooks.md — updated: its paths name the new layout; the hooks still run trunk's `.jig/jig.py`, which stays at the root   (11 files)
- [x] docs/jobs.md — updated: its paths name the new layout; jobs, worktrees and notes work as before   (4 files)
- [x] docs/metarepos.md — updated: its paths name the new layout; it describes pins, the cache and proposals, not reachability, so the 1(b) rule adds no sentence there (see Left)   (8 files)
- [x] docs/records.md — updated: it says what each folder is for, with the product/project/process test, and its paths name the new layout   (20 files)
- [x] docs/workflows.md — updated: `roles` in `.jig/process/config.json`; the workflows, roles and steps are the same   (6 files)
- [x] UNOWNED tests/roadmap.py — no page needed because the repository's own tooling, its build, CI, release and dev scripts, needs none
- Rulings folded in: the owner's two bug-spec rulings, under `bug-folders-old-paths.md` Decisions:
  question 1 (b), "I think (b) as long as the unreachable status goes away when the family repo is
  updated", and question 2 answered by it (move-in refuses into a 0.17 metarepo).

## Shared files changed
- `plugin/templates/jig/process/**` and `plugin/templates/jig/project/**`: the template folder mirrors the layout (git mv of rules/, scripts/, templates/, staging/).
- `tests/smoke.sh`: the `folders` section with the guard, and every section's paths regrouped.
- `.jig/ledgers/deferred.md`: rows for the findings not taken (append).
- `.jig/decisions.md`: the Unreleased Changed and Breaking lines (append).
- README.md and `docs/` (commands, glossary, hooks, jobs, metarepos, records, workflows): the paths they name.

## Test by hand
- In a throwaway 0.17.1 repo, run `/jig:update` twice: the first commit is the checker alone, the
  second the move; `ls .jig` then shows `jig.py process product project`.
- In a family where the metarepo is still on 0.17.1, run `jig roadmap` in a pararepo: the warning
  names "(on an older jig layout: run /jig:update there)"; after the metarepo's update is
  committed, it is gone.

## Left
- After the merge, the hubnode re-stages the `jig-0.17.0-upgrade` specs with 0.18's paths (owner).
- The 1(b) rule (a family repo whose trunk keeps 0.17's layout is unreachable until its update
  lands) is in the bug spec's Decisions and in the code, not yet a sentence in `rules-metarepo.md`
  or a line under the log's Unreleased: the hubnode's call whether it ships in this release.
- The deferred rows from rounds 5, 6 and 7.
- This note replaces jig-folders-2026-11-28.md, which named 7b7b093, before the sync: the gate
  merges this commit, 01251c5, which holds roles-help-holds (sync 22c959c).
