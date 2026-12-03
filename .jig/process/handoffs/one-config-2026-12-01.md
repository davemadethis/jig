# Handoff: one-config

Commit: 924e854b4e595c6295876d45d29ed925b90c9c1e
Date: 2026-12-01
Spec: .jig/specs/one-config.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at xhigh (the standby investigator, briefed as a reviewer)
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- `config.json` says what a repo is: `kind` (`ortho`, `meta` or `para`), with every family key (`name`, `paras`, `meta`, `pin`, `contract_paths`) in every kind, `null` where the kind takes none. The hook refuses a config with no kind, an unknown kind, or a family key set in a kind that takes it null (`kind_problems`).
- Every reader of `meta.json` and `para.json` reads the config (`meta_of`, `para_of`, `load_meta`, `load_para`, `is_meta`, `is_para`): KIND_RULES, the M and P gates, sync, the pin bump, release's pararepo report, move-in, the designer, forward, `jig repos`. `OLD_META`/`OLD_PARA` remain only for update's conversion and for reading commits from before it.
- `genres` lives in `systems.json`; the hook refuses it outside a metarepo. `entry_files` is gone: entry files are the records, the ideas and every page under `docs/` (`is_entry`); README.md never. `TAG_PATTERN` is a constant. `defer_until` is gone with its reports. Layout `STAMP` 18.
- The registry stores no kind: `jig repos` reads each repo's from its config, and `repos add` takes none.
- `jig update --apply` folds both files into the config (`fold_family`), genres into systems.json, lists each dropped key with its value under Removed, warns on a set `defer_until`, removes both files, and names a pararepo's header as a step after the commit (trunk's older P1 judges the conversion commit).
- R5's one exception, the owner's ruling "Branch may change pin" (in the spec's Decisions): a pararepo's branch may change `pin` and no other config key (`pin_only`), judged against the commit's own base. The pin-bump job moves the pin again.
- Rules (metarepo, pararepo, jobs, staging, decisions, docs, release, systems, inbox), skills (init, repos, release, update, redocument, hubnode, stage, drafter) and docs (metarepos, glossary's new Orthorepo, commands, jobs' R5 line) describe the config and name neither old file.
- Smoke: a new `kinds` section; every fixture writing meta.json or para.json writes the config (`cfgset`); metarepo fixtures keep their pages under `docs/`.

## Done-when evidence
- Kind and family keys in every config, hook refusals: `PASS  kinds: init writes kind ortho and every family key null`; `PASS  kinds: the hook refuses a config with no kind` / `… a kind jig doesn't know` / `… a family key set in a kind that takes it null`.
- Readers moved, no META/PARA file named: `PASS  kinds: jig.py names no meta.json or para.json but the two files update converts`; the sections reading them pass (pararepo, pin_bump, repos, family, folders, merge_log in the run below).
- genres in systems.json: `PASS  kinds: the hook refuses genres in an orthorepo's systems.json`; `PASS  kinds update: a metarepo's name and pararepos move into config.json, its genres into systems.json, meta.json goes, and the commit passes`.
- entry_files gone, fixed set: `PASS  entry globs: a change to docs/products/a.md releases the next minor`, `PASS  entry globs: M3 refuses a change to docs/products/a.md with no log line`, `PASS  entry globs: M3 takes a change to notes.md, outside docs/, with no line`, `PASS  entry globs: a pararepo's cache holds no README.md, root page or .jig/ file but the decision records and ideas`.
- tag_pattern a constant: `TAG_PATTERN = r"^v\d+\.\d+(\.\d+)?$"` in jig.py; release and pin_bump sections pass.
- defer_until gone: no reader left in sync, the pin bump or release (`grep -n defer_until plugin/templates/jig/jig.py` → only update's conversion and its warning).
- init writes kind and keys, header from config: `PASS  kinds: init writes kind ortho …`; `PASS  kinds update: then init --para writes the header from config.json, and that commit passes P1`.
- update converts: `PASS  kinds update: an orthorepo's config gains kind ortho and every family key null, and the commit passes`; `… a metarepo's dry run lists under Removed each dropped key with its value, and meta.json`; `… and says the AGENTS.md block is a job's (M4)`; `… a pararepo's dry run lists defer_until with its date under Removed, warns to stage it, and names the header's wait`; `… a pararepo's metarepo, pin and contract paths move into config.json, para.json goes, and the commit passes`.
- Registry keeps no kind: `PASS  repos add: this folder, under its own name and path, and no kind stored`; `PASS  repos add: a kind given is refused, naming the config that says it`; `PASS  repos: the list reads each repo's kind from its config`.
- Rules, skills, docs: `grep -rn -i 'meta\.json\|para\.json\|entry_files\|tag_pattern\|defer_until' docs plugin/skills plugin/templates/jig/process/rules` → nothing.
- FEATURES.md: the rows are in the shared notes file `one-config-features.md` (marketing/ is gitignored); the hubnode applies them on trunk.
- R5 pin exception: `PASS  kinds R5: a pararepo's branch changing pin, with the header it generates, is accepted`; `… changing another config key is refused, naming the pin as the one it may change`; `… after trunk changes another config key, a branch forked before it still moves its pin`; `… and the branch's merge of that trunk, its pin kept, passes`.
- Checks at 924e854: `python3 .jig/jig.py queue -- .jig/scripts/check.sh` → rc=0; `python3 .jig/jig.py queue -- bash tests/smoke.sh entry_globs kinds pin_bump pararepo repos folders family merge_log update rig_batch` → rc=0, PASS 501, FAIL 0.

## Review
- review-work of daf6e7a (tier 2, effort 2): 3 blocking, 1 should-fix, 2 optional.
  - B1: FEATURES.md has no kinds row and the retired/changed rows aren't written. marketing/ is gitignored, so the rows went to the shared notes file `one-config-features.md`; the hubnode applies them on trunk at merge.
  - B2: `pin_only` compared with trunk's tip, so a pin-only commit was refused once trunk changed another config key. Fixed in 924e854: it compares with `base(trunk)` (HEAD, or MERGE_HEAD mid-merge), keeping the check that trunk's kind is para; two smoke cases added.
  - B3: entry_globs' own fixtures: `docs/products` was never created for EG, and the cache expectation lacked `docs/` and the glossary. Fixed in 924e854.
  - S1: the `init --para` help, the propose refusal and five comments named para.json, meta.json or `pararepos` as current. Fixed in 924e854.
  - O1 (an unconverted repo read from a converted one) and O2 (`jig repos add meta` meant as a folder name): skipped on the hubnode's word; a deferred row each in `.jig/ledgers/deferred.md`.
- Sync 7210b34 (main 0e2977f: windows-native, fix-stale-smoke), hand-resolved, before the fixes.
- review-change of 924e854 (tier 2, effort 2): 0 findings; the merge checked line by line.
- After it, one docs sentence: `docs/jobs.md` R5 now names the pin exception (the fold-in found it stale). It states `pin_only` at jig.py's R5 check.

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
- [x] docs/commands.md — updated: `jig repos add` takes no kind, `init --para` alone regenerates the header from the config   (9 files)
- [x] docs/hooks.md — no change because it names the hooks and when they run, not the gates' keys; the kind check and R5's pin exception are rules, stated in jobs.md and the rulesets   (1 file)
- [x] docs/jobs.md — updated: R5's line names a pararepo's `pin` as the one key a branch may move   (2 files)
- [x] docs/metarepos.md — updated: the kinds and their keys in config.json, genres in systems.json, entry files as the fixed set, the pin moved by a job   (5 files)
- [x] docs/records.md — no change because records, ideas and the changelog are as it says; this changed only which files a metarepo counts as entry files, which metarepos.md states   (9 files)
- [x] docs/workflows.md — no change because no workflow's steps changed: the pin bump is still a job that rewrites citations and moves the pin   (3 files)
- [x] UNOWNED tests/roadmap.py — no page needed because it is the repository's own test tooling (the repository's own tooling, its build, CI, release and dev scripts, needs none)

## Shared files changed
- `plugin/templates/jig/jig.py`: every reader of the family files, the hook's kind and R5 checks, update's conversion, the registry.
- `plugin/templates/jig/process/rules/*.md`: the rules that named the files or the dropped keys.
- `plugin/skills/**`: init, repos, release, update, redocument, hubnode, stage, drafter.
- `docs/**`: metarepos.md, glossary.md (Orthorepo), commands.md, jobs.md.
- `tests/smoke.sh`: fixtures moved to the config; the `kinds` section; the sync's entry_globs and UNITS.
- `tests/redocument-fixture.sh`: reads `kind` from the config.
- `tests/roadmap.py`: `owners()` asks `jig.is_meta` (added to shares at e476a03).

## Test by hand
- In a repo on an older layout with `.jig/process/para.json`, run `python3 .jig/jig.py update`: Removed lists each dropped key with its value. `--apply`, commit, then `python3 .jig/jig.py init --para`: the header names config.json and the commit passes.
- On a pararepo job's branch, set `pin` in `.jig/process/config.json` and commit: it passes. Change `contract_paths` and commit: R5 refuses, naming the pin as the one key a branch may change.
- `python3 .jig/jig.py repos`: each repo's kind shows from its config.

## Left
- Nothing on this job's spec. The FEATURES rows are the hubnode's to apply on trunk; each repo converts by running `jig update` after the release.
