# Handoff: meta-para-shape

Commit: 490036e0660d8b92185fb68410822702856a9f86
Date: 2026-12-21
Spec: .jig/project/specs/meta-para-shape.md
Id: 01MA26XHVVXRJFCKPZ6P7NH5VM
Replaces: .jig/process/handoffs/meta-para-shape-2026-12-18.md
Deferred: .jig/process/deferred/meta-para-shape.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-5 at medium

## Built
The family shape. `rules-metarepo.md` (What the metarepo holds) lists the six things a metarepo holds and what it never holds. A contract with an artifact is led by the repo holding its files and tests, and the others cite it. A term lives where its code is, and the family's principles are in `.jig/product/promises.md`. `rules-pararepo.md` points to it, the stage and drafter skills send each claim to its home, and the glossary product template says where a pararepo product's terms live. In a metarepo, `jig survey` (report key `shape_breaks`, one printed block) and `jig family` (a fifth section, "One pararepo's, in the metarepo") list what breaks the shape, each with its fix, refusing nothing: `shape_breaks` and `shape_lines` in `jig.py`, after `placement_hints`, reading the family through `family_record`.

Synced with families and homes at e5e1010b. Hunks resolved by hand there:
- docs/commands.md, the `jig family` line: families' text, plus "…and what the metarepo holds that is one pararepo's (What a metarepo holds)".
- jig.py, `family_report`'s out dict: trunk's `"metarepo"` key, with this job's `"meta_loc"` kept.
- tests/smoke.sh, UNITS: trunk's line (worktrees, families, export; pairs gone), plus `meta_shape`.
Changes beyond the conflicts, in the same commit:
- `shape_breaks` reads the pararepos from `family_record` (`rec.members` when `rec.type == "mono"` and `rec.head == rec.me`; each loc by `rec.loc_of`). The spec's grep for direct family-key reads gives 10 matches, as at e61600e3.
- `cmd_survey` lists the shape when `kind_of(config_at(trunk)) == "meta"`.
- The `meta_shape` fixture runs every init with `--visibility private` and writes `members`.
- rules-metarepo.md, read against homes: the bullet for rules binding several products with no artifact points at `.jig/product/promises.md`, and the never-holds list adds "promise".
- adopt/SKILL.md asks the owner public or private, as /jig:init does, then runs `init --visibility <their answer> --no-hooks`. docs/metarepos.md's three init commands carry `--visibility public|private`.

The owner's roadmap rule, 2026-12-21 (a "Ruled:" line in the spec's Decisions, with the quote): a metarepo with one pararepo may leave the roadmap to it, and when a second joins, each pararepo keeping its own moves it in with `jig move-in`. Lines it changed:
- rules-roadmap.md § Moving in: "once per pararepo" dropped, the rule's sentences added (e5e1010b, reworded to "each pararepo keeping its own" at 490036e0).
- docs/metarepos.md, the move-in paragraph: the same sentences, and "once" dropped (490036e0).
- rules-roadmap.md's opening rule, docs/records.md:131 and docs/glossary.md's Roadmap: a pararepo with no roadmap of its own plans from its metarepo's, and a lone pararepo may keep its own (490036e0).
CHANGELOG under Unreleased.

## Done-when evidence
- rules-metarepo.md (What the metarepo holds) states the six things, what it never holds, and that a contract with an artifact is led by its repo and cited: `git show 490036e0:plugin/templates/jig/process/rules/rules-metarepo.md`, § What the metarepo holds.
- Stage skill sends a contract with an artifact to the repo holding it: `plugin/skills/stage/SKILL.md` § Target, kind, status.
- Glossary template has `Repo:` and `Kind:` and says a pararepo product's terms live in that pararepo; smoke `meta_shape` at e5e1010b: "PASS  meta shape: the glossary check takes a product's Repo: and Kind: lines, and a term carrying Binds:".
- survey and family list each of the four, a clean one lists nothing; smoke `meta_shape` at e5e1010b: "a metarepo holding only its products lists nothing in jig survey or jig family, both exiting 0", "jig family lists pb's term, the idea about it, the file staged for pa and the scope holding only pa's spec, each with its fix", "a term carrying Binds:, an idea touching it, the product headings and a scope holding nothing aren't listed", "jig survey lists the same four, and refuses nothing", "jig family in pb prints the same lines".
- Each listing names its fix and refuses nothing: the same cases (each line ends in its `jig move`, `jig staging resolve` or home; both commands exit 0).
- FEATURES row before the code: written first, in the trunk checkout's marketing/FEATURES.md (gitignored; the hubnode holds it).
- check: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → `check rc=0` at e5e1010b and again at 490036e0.
- Sections run: at e5e1010b, `bash tests/smoke.sh family family_report meta_shape metarepo pararepo families export homes roadmap movein` → 664 PASS, 0 FAIL, rc=0. At 490036e0, `bash tests/smoke.sh roadmap movein glossary` → 245 PASS, 0 FAIL, rc=0. Not rerun at 490036e0: family, family_report, meta_shape, metarepo, pararepo, families, export, homes; 490036e0 changed docs and rules text only. The spec named `survey`; no section has that name, so survey's cases are in `meta_shape`. No older-shape test broke, so none was deleted.

## Review
Round 1, review-work 74a748ae: 1 blocking (B1, every copy of "the metarepo holds contracts"), taken: 1 should-fix (S2), 1 optional (O3); deferred: 0.
Round 2, review-change 74a748ae..e4a4be5e: 0 blocking, taken: 0 should-fix, 0 optional; deferred: 2 (O1, O2).
Round 3, review-change e4a4be5e..4c8a22ce: waived, docs only (the owner's standing ruling); deferred: 0.
Round 4, review-change 4c8a22ce..e5e1010b (the hand-resolved sync): 0 blocking, taken: 1 should-fix (three lines telling every pararepo it keeps no roadmap), 2 optional ("once" in docs/metarepos.md; "the first" reworded to "each pararepo keeping its own"); deferred: 0.
Round 5, light review-change e5e1010b..490036e0 (tier 2, effort 3): 0 blocking, taken: 0 should-fix, 0 optional; deferred: 1 (two wordings for one idea).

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
- [x] docs/commands.md — updated: the `jig family` and `jig survey` lines name the new listing   (4 files)
- [x] docs/data.md — no change because it describes the schema check and survey's data-step listing, which this job didn't touch   (1 file)
- [x] docs/hooks.md — no change because no hook changed: the listing refuses nothing   (1 file)
- [x] docs/jobs.md — no change because the board, R-rules and handoff flow are unchanged; R5's roadmap line names no pararepo roadmap   (1 file)
- [x] docs/metarepos.md — updated: its lead, § The family report, a new § What a metarepo holds, `--visibility` on its init commands, and the moving-in rule   (3 files)
- [x] docs/records.md — updated: line 131, a lone pararepo may keep its own roadmap   (4 files)
- [x] docs/workflows.md — no change because rig's Family line and the workflows are unchanged: the shape listing is in `jig family` and `jig survey` only   (2 files)

## Shared files changed
- plugin/templates/jig/jig.py: `shape_breaks`/`shape_lines` (new, after `placement_hints`, reading through `family_record`), one key and one block in `cmd_survey`, one section in `cmd_family`, `meta_loc` in `family_report`'s dict, the buffer-proposal spec's sentence about contracts.
- tests/smoke.sh: a new section `sec_meta_shape` before roadmap edit, and `meta_shape` added to UNITS.
- rules-metarepo.md, rules-pararepo.md, rules-roadmap.md (Moving in and its opening rule), glossary-product.md, stage/SKILL.md, drafter/SKILL.md, adopt/SKILL.md (init's `--visibility`).
- docs/metarepos.md, docs/glossary.md (Metarepo, Roadmap), docs/commands.md (two lines), docs/records.md (one line), CHANGELOG.md.

## Test by hand
In a metarepo whose glossary has a `###` term under a product with `Repo:` naming a pararepo: `python3 .jig/jig.py family` ends with "One pararepo's, in the metarepo:" listing it with its `jig move`; `python3 .jig/jig.py survey` prints the same under "What the metarepo holds that is one pararepo's". In an orthorepo, survey prints no such block.

## Left
Nothing on the spec.
