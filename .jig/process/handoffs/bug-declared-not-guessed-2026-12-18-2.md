# Handoff: bug-declared-not-guessed

Commit: d3e95be555aceaa4e9c1da9d4c6166b58ef1a1a9
Date: 2026-12-18
Spec: .jig/project/specs/bug-declared-not-guessed.md
Id: 01MA2XATFEZBNK7H3GEY5MTSMH
Replaces: .jig/process/handoffs/bug-declared-not-guessed-2026-12-18.md
Deferred: .jig/process/deferred/bug-declared-not-guessed.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
What a thing is now comes from a declaration jig keeps, or the owner's recorded answer, never from its shape.
- Three guesses only propose, as findings with ids answered once by an exception (`GUESS_KINDS`): `process:<page>:<path>` (a page line naming a `.jig/` path), `old-id:<file>:<id>` (a bare single-log id) and `ending:<ext>` (an ending of unclaimed product files). Survey and update both list them, with their outcomes, and count an answered one as answered.
- The conversion rewrites bare old ids only in the records and ideas it writes from the log; every other file keeps them as written.
- `code_endings` in `systems.json` declares code beyond what a system's `code` claims (absent: the default twelve), read through one `code_endings()`. Survey, update and fold-in's new `ENDING` line ask about an unanswered ending, each printing the full list to write where the map has none.
- `coverage_rules` treats a system as on trunk when trunk's map held its name, page or any of its code globs.
- Rig's release label is gone: items, `--json`, waves, the rig skill, rules-workflow.

## Done-when evidence
- process finding listed by update and survey, then answered by an exception; another path keeps its own id: smoke boundary, "process: each path a page names is a finding…" and "process: the owner's exception answers that path's finding…": PASS.
- Listing text names what the product does with the folder (update and survey): the same smoke cases grep "reads, writes, refuses, or produces files for it": PASS.
- `## D-1`-style labels listed as one old-id finding per file and id, answered by an exception, listed again once it is removed: smoke log_cites, "a template's own section labels, D-2…", "with the owner's exception recorded…", "removing the entry lists it again": PASS.
- The conversion leaves a bare id in a page and still rewrites `decisions.md § D-n`: smoke log_cites, "a page's bare ids stay as written" and "the conversion rewrites a § D-001 citation as its record": PASS.
- entry_problem accepts process:/old-id:/ending: (exception only), and rules-docs lists the three kinds: smoke systems, "the owner's exception answers it; an approval doesn't count": PASS; rules-docs.md § The findings record.
- Symptom in the reporting repos: not run here, because those repos are read-only to this session; the hubnode or the owner checks it after merge.
- After a release, two waiting specs in one scope form one wave, with no label and no `released` key: smoke rig, "rig wave: after a release, the specs it holds stay in their scope's wave…", and waiting, "rig: after a release, … no label and no released key": PASS.
- The rig skill no longer names the label: `grep -n "released" plugin/skills/rig/SKILL.md` finds nothing about it.
- Rig's waves in the jig repo after a release: not run here (needs a release on trunk); the wave smoke above covers the rule.
- code_endings listing `.css` refuses a new `.css` in no system, as `.ts`: smoke systems, "listing .css in code_endings removes the finding, and the hook then refuses…": PASS.
- With no code_endings the hook refuses what it did: smoke systems, the existing cases ("the hook refuses a commit adding a code file in no system", tools/scripts/ci, renames): PASS, and "with no code_endings, a stylesheet in no system commits": PASS.
- Survey lists ending:.css until it is answered or listed: smoke systems, "survey proposes ending:.css…", "the owner's exception answers it", "listing .css … removes the finding": PASS.
- A scripts/ file a system's code claims is that system's code: survey counts files `system_code()` claims; fold-in asks the claiming system's page through doc_owners, whatever the path.
- `grep -n SRC_EXT plugin/templates/jig/jig.py`: 4904 (the definition) and 4913 (inside code_endings) only.
- rules-systems.md, What the map leaves out, defines a code file by the map.
- Symptom (a repo shaped like the reporter's): smoke systems covers the shape: look.css in no system is listed until answered, and refused once listed.
- A moved system with `tests: []` commits; a new one is still refused: smoke systems, "a system moved under another…" and "a system with a new name, a new page and new code globs is still new": PASS.
- After the sync merge 886a45b0, through `jig queue`: check.sh rc 0; smoke rig, waiting, folders: 108 PASS, 0 FAIL.
- Sections run, all through `jig queue`: check.sh (rc 0); smoke boundary, rig, waiting, folders, log_cites, systems, findings, update, update_per_file, homes, structure, page_contract, sweep, removals, decisions: no FAIL on the final runs (fix 1: 361 PASS; fix 2: systems 60 PASS).

## Review
- Round 1, review-work at a2425e83: 2 blocking (B1 update never proposed ending findings; B2 a leftover denial of the removed label in rules-workflow) fixed; taken: 3 should-fix (S1 the full code_endings list where the map has none, S2 the update skill's answers for guesses, S3 the ENDING line explained and answered by the hubnode), 1 optional (O3 rules-docs wording); deferred: 2 (O1, O2).
- Round 2, review-change cbdf6830: 1 blocking (N1 a second SRC_EXT reader) fixed; taken: 1 optional (N2 rules-systems sentence order); deferred: 0.
- Round 3, review-change 3f275d16: 0 findings.
- Round 4, review-change 886a45b0 (`git show --remerge-diff 886a45b0`, the hand-resolved sync of main's item names into rig_text without the removed label, and docs/records.md's Docs move with code paragraph): 0 blocking; taken: 1 optional (the paragraph's second line reads "any other product file", since is_product_file keeps unclaimed tests, vendored, built, tooling and hidden files out whatever their ending); deferred: 0.
- Waived, docs-only review-change d3e95be5: docs/records.md line 57, "any other product file is code when its ending is in the map's `code_endings`", stating is_product_file (which files are product files) and code_endings (the map's list, or SRC_EXT where it has none).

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
- [x] docs/commands.md — no change because its survey, update and rig lines name the commands, not the findings kinds, the release label or what counts as code   (4 files)
- [x] docs/data.md — no change because it describes check levels and survey's listing of a repo's checks, which this leaves alone   (1 file)
- [x] docs/hooks.md — no change because it names the hooks and what runs them, not which files count as code   (1 file)
- [x] docs/jobs.md — no change because the board, the rules R1–R8 and the review flow are unchanged   (2 files)
- [x] docs/metarepos.md — no change because the metarepo rules (M1 included) still read as written: M1 now reads code endings from the map, a detail the page doesn't state   (1 file)
- [x] docs/records.md — updated: Docs move with code says what a code file is (claimed by a system, or a product file ending in code_endings), that survey and update propose other endings, and that a moved system isn't new   (4 files)
- [x] docs/workflows.md — no change because The rig never described the release label, and waves read the same   (3 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: the five parts (findings kinds and ids, process and old-id findings, the bare rewrite narrowed, code_endings and ending findings, coverage_rules, the release label removed).
- `tests/smoke.sh`: new cases in boundary, log_cites and systems; release-label cases in rig, waiting and folders rewritten; structure's holders check scoped past the endings block.
- `plugin/templates/jig/process/rules/rules-docs.md`, `rules-systems.md`, `rules-handoff.md`, `rules-workflow.md`: the rules these state.
- `plugin/skills/rig/SKILL.md`, `plugin/skills/survey/SKILL.md`, `plugin/skills/update/SKILL.md`: the label gone, the guess kinds and their answers.
- `docs/records.md` (common): the fold-in above.
- The sync with main (886a45b0) was resolved by hand in `plugin/templates/jig/jig.py` rig_text: main's `i.get('name') or i['id']` and `ref_label(...)` kept, without this job's removed `+ label(i)`.
- `marketing/FEATURES.md`: a new row and a change to the rig row, sent to the hubnode, who added them in the trunk checkout (the file is gitignored).

## Test by hand
In a repo on jig with systems: add an unclaimed `src/x.css` and run `jig survey`: an `ending:.css` line with the full `code_endings` list to write. Name a `.jig/project/staging/` path in a docs page: `jig update` lists `process:<page>:.jig/project/staging/`, not answered, until an exception is recorded on trunk. After a `jig release`, `jig rig` shows the waiting specs with no "if it was built" label.

## Left
Nothing on this job. Checking the symptom in the reporting repos (one exception each) is the owner's or the hubnode's step, since those repos are read-only here.
