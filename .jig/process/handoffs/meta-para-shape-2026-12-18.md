# Handoff: meta-para-shape

Commit: 4c8a22cee3349ac7e02938a4924ce9f129f77971
Date: 2026-12-18
Spec: .jig/project/specs/meta-para-shape.md
Id: 01MA26XHVVXRJFCKPZ6P7NH5VM
Deferred: .jig/process/deferred/meta-para-shape.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
The family shape. `rules-metarepo.md` (What the metarepo holds) lists the six things a metarepo holds and what it never holds; a contract with an artifact is led by the repo holding its files and tests, and the others cite it; a term lives where its code is. `rules-pararepo.md` points to it, the stage and drafter skills send each claim to its home, and the glossary product template says where a pararepo product's terms live. In a metarepo, `jig survey` (report key `shape_breaks`, one printed block) and `jig family` (a fifth section, "One pararepo's, in the metarepo") list what breaks the shape, each with its fix, refusing nothing: `shape_breaks` and `shape_lines` in `jig.py`, after `placement_hints`. Docs: `docs/metarepos.md` § What a metarepo holds, its lead, its family report; `docs/glossary.md` Metarepo; `docs/commands.md`. CHANGELOG under Unreleased.

FEATURES row (the hubnode has it in the trunk checkout's marketing/FEATURES.md): `| The family shape (spec \`meta-para-shape\`) | …` as sent to the hubnode on 2026-12-18.

## Done-when evidence
- rules-metarepo.md (What the metarepo holds) states the six things, what it never holds, and that a contract with an artifact is led by its repo and cited: `git show HEAD:plugin/templates/jig/process/rules/rules-metarepo.md | sed -n 15,40p`.
- Stage skill sends a contract with an artifact to the repo holding it: `plugin/skills/stage/SKILL.md` § Target, kind, status.
- Glossary template has `Repo:` and `Kind:` and says a pararepo product's terms live in that pararepo; smoke `meta_shape`: "PASS  meta shape: the glossary check takes a product's Repo: and Kind: lines, and a term carrying Binds:".
- survey and family list each of the four, a clean one lists nothing: smoke `meta_shape`: "PASS  meta shape: a metarepo holding only its products lists nothing in jig survey or jig family, both exiting 0", "PASS  meta shape: jig family lists pb's term, the idea about it, the file staged for pa and the scope holding only pa's spec, each with its fix", "PASS  meta shape: a term carrying Binds:, an idea touching it, the product headings and a scope holding nothing aren't listed", "PASS  meta shape: jig survey lists the same four, and refuses nothing", "PASS  meta shape: jig family in pb prints the same lines".
- Each listing names its fix and refuses nothing: the same cases (each line ends in its `jig move`, `jig staging resolve` or home; both commands exit 0).
- FEATURES row before the code: written first, now in the trunk checkout's marketing/FEATURES.md (gitignored; the hubnode holds it).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → `check rc=0` at e4a4be5e; 4c8a22ce changed docs only.
- Sections run: `python3 .jig/jig.py queue -- bash tests/smoke.sh family family_report meta_shape` → 71 PASS, 0 FAIL at e4a4be5e. The spec named `survey`; no section has that name, so survey's cases are in the new `meta_shape`.

## Review
Round 1, review-work 74a748ae: 1 blocking (B1, every copy of "the metarepo holds contracts"), taken: 1 should-fix (S2, a Binds: term read as the metarepo's in a record's Touches), 1 optional (O3, history wording cut); deferred: 0.
Round 2, review-change 74a748ae..e4a4be5e: 0 blocking; B1, S2, O3 confirmed fixed; deferred: 2 optional (O1, O2).
Round 3, review-change e4a4be5e..4c8a22ce: waived, docs only (the owner's standing ruling). The three changed lines, each with the code it states:
- docs/commands.md, `jig family` line: "… and what the metarepo holds that is one pararepo's" — `cmd_family` prints `One pararepo's, in the metarepo:` from `shape_lines(shape_breaks(rep["meta_loc"], rep["meta"]))`.
- docs/commands.md, `jig survey` line: "in a metarepo, it also lists what it holds that is one pararepo's" — `cmd_survey` sets `report["shape_breaks"]` only when `load_meta(trunk)` is set, and prints the "What the metarepo holds that is one pararepo's" block when it is non-empty.
- docs/metarepos.md § The family report: "and what the metarepo holds that is one pararepo's" — the same `cmd_family` section, printed in the metarepo or any pararepo (read through `rep["meta_loc"]`).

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
- [x] docs/commands.md — updated: the `jig family` and `jig survey` lines name the new listing   (3 files)
- [x] docs/data.md — no change because it describes the schema check and survey's data-step listing, which this job didn't touch   (1 file)
- [x] docs/hooks.md — no change because no hook changed: the listing refuses nothing   (1 file)
- [x] docs/jobs.md — no change because the board, R-rules and handoff flow are unchanged   (1 file)
- [x] docs/metarepos.md — updated: its lead, § The family report, and a new § What a metarepo holds   (3 files)
- [x] docs/records.md — no change because its glossary text ("A term belongs to the repo its product's `Repo:` names") already agrees with "a term lives where its code is"   (3 files)
- [x] docs/workflows.md — no change because rig's Family line and the workflows are unchanged: the shape listing is in `jig family` and `jig survey` only   (2 files)

## Shared files changed
- plugin/templates/jig/jig.py: `shape_breaks`/`shape_lines` (new, after `placement_hints`), one key and one block in `cmd_survey`, one section in `cmd_family`, `meta_loc` in `family_report`'s dict, the buffer-proposal spec's sentence about contracts.
- tests/smoke.sh: a new section `sec_meta_shape` before roadmap edit, and `meta_shape` added to UNITS after family_report.
- rules-metarepo.md (What the metarepo holds, the intro line, the family report's section count), rules-pararepo.md (one paragraph after rule 1), glossary-product.md (its comment), stage/SKILL.md and drafter/SKILL.md (where a claim's home is).
- docs/metarepos.md (lead, family report, a new last section), docs/glossary.md (Metarepo), docs/commands.md (two lines).
- For the families sync: `shape_breaks` reads the pararepo list through `paras_at(meta_loc)`, and `cmd_family` reads `rep["meta_loc"]`; each needs one line once families' reader lands.

## Test by hand
In a metarepo whose glossary has a `###` term under a product with `Repo:` naming a pararepo: `python3 .jig/jig.py family` ends with "One pararepo's, in the metarepo:" listing it with its `jig move`; `python3 .jig/jig.py survey` prints the same under "What the metarepo holds that is one pararepo's". In an orthorepo, survey prints no such block.

## Left
Nothing on the spec. The gate waits until families merges (R8); then `jig sync`, adapting the two reads named above to families' reader.
