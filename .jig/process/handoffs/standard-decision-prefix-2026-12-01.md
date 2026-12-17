# Handoff: standard-decision-prefix

Commit: bf38efd4d169594538842e86438896e3ff5781b2
Date: 2026-12-01
Spec: .jig/specs/standard-decision-prefix.md
Id: 01MA26XHZ714C9ZGVXD9R9E2WF
Scope: 1.0.0/release-0-19
Source: jig hubnode session / 2026-11-30 / the owner (owner) (staged as standard-decision-prefix.md)
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
Every repo's decision ids are `D-####`. `decision_prefix` is gone from `meta.json`'s defaults, `jig init --meta` (no `--prefix`) and every reader: `log_prefix`, `log_prefix_of`, `decision_prefix_at`, `decision_ids` and `decision_rows` removed, and the record readers lose their `prefix` parameter. A citation's decision id is `DECISION_IDS = D-\d+`. The pin bump's branch for a pararepo with another prefix is gone. M6's message reads `D-0022: …`. `jig update` drops `decision_prefix` from `meta.json` and lists it under Removed. Where the old single log numbered with another prefix, the conversion rewrites each id (`E-001 → D-0001`) in the repo's own `.jig/` text, lists each under Removed, and names the metarepo pages outside `.jig/` that take the rewrite in a job (M4). Old registers are read with any uppercase prefix; the single log's prefix comes from its own headings.

## Done-when evidence
- decision_prefix gone from meta.json, init --meta --prefix and every reader: smoke `meta: init --meta writes no decision_prefix, and takes no --prefix: every repo's ids are D-####` PASS; `grep -n decision_prefix plugin/templates/jig/jig.py` shows only update's removal (`prefix_removed`, and the --apply drop).
- update --apply drops decision_prefix, rewrites E- ids, lists them under Removed, pages outside .jig/ a job's (M4): smoke `prefix: update lists decision_prefix and each E- id it rewrites under Removed, the page outside .jig/ a job's` and `prefix: --apply drops the field and writes D-#### in the spec and the record; the page waits for its job` PASS.
- M6 reads D-#### everywhere: rules-metarepo.md M6 row reads `D-0022: …` (unchanged); jig.py's M6 message now `{REC}0022: …`; the AGENTS template's metarepo block is checked by smoke `meta block: it states M1, M4, M6 with a record's D-0012…` PASS.
- Smoke's E- prefix cases removed or turned into the conversion case: `grep -n "E-[0-9]\|prefix E-\|decision_prefix" tests/smoke.sh` finds only the new `prefix:` case.
- marketing/FEATURES.md: no row offered a custom prefix (`grep -i prefix marketing/FEATURES.md` finds only the docs-shape row's `docs/` prefix), so no row needs to say it's retired. An optional line for the `init --meta` / `release` row's last column, for the hubnode to apply: " A decision-id prefix of the metarepo's own: retired (owner, 2026-11-30, spec `standard-decision-prefix`). Every repo's ids are `D-####`, so a pin bump, a citation and a peer read one form; a custom prefix made every id reader guess which one."
- check and touched sections, through jig queue: `.jig/scripts/check.sh` rc=0 at bf38efd. `bash tests/smoke.sh metarepo log_cites ideas_labels update_roles pin_bump movein holds supersede touches claims move decisions ideas_meta family merge_log` 610 PASS, 2 FAIL (tests calling log_entries with the dropped prefix), fixed; `merge_log folders` 108 PASS 0 FAIL; at bf38efd `metarepo pararepo pin_bump pararepo_commands family pointers merge_log` 374 PASS 0 FAIL.

## Review
review-work at 261c9a4: 0 blocking, 2 should-fix, 1 optional, all taken. (1) DECISION_IDS matched UART-1, GPIO-12 as decision rows: now `D-\d+` only, the wide match for old releases dropped. (2) FEATURES done-when: the evidence line above says no row offered the prefix. (3) Comments at decision_citers, meta_citations and rows_in now say what holds now. review-change at bf38efd: 0 findings. Before review, by the owner's ruling (no remnants of old versions in docs), docs/records.md lost its update-conversion paragraph and says only that a record's id is `D-0012` in every repo.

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
- [x] docs/commands.md — no change because it names no decision prefix or `init --meta` option   (1 file)
- [x] docs/hooks.md — no change because commit-msg still checks a metarepo's subjects; the page names no id form   (1 file)
- [x] docs/jobs.md — no change because it names no decision prefix   (1 file)
- [x] docs/metarepos.md — no change because its setup and rules name no prefix; `init --meta` still makes a metarepo   (2 files)
- [x] docs/records.md — updated: Decisions says a record's id is `D-0012` in every repo; the update-conversion paragraph is removed   (1 file)
- [x] docs/workflows.md — no change because it names no decision prefix   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: the prefix's readers, init --meta, M6, update.
- plugin/templates/jig/process/rules/rules-metarepo.md: the pin bump's bare-id sentence.
- tests/smoke.sh: E- cases to D-, the new prefix and init cases, calls without the prefix.
- docs/records.md: the id sentence; the conversion paragraph removed (owner's ruling).

## Test by hand
In a copy of a metarepo whose meta.json says `"decision_prefix": "E-"` and whose single log holds `### E-001 …`: `python3 <plugin>/jig.py update` lists both lines under Removed; `--apply` leaves meta.json without the key and the specs citing D-0001.

## Left
Nothing.
