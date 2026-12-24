# Handoff: rewrite-steps

Commit: 3d5ed7bdc0152d100412dbf518ddd18717d4c1b5
Date: 2026-12-23
Spec: .jig/project/specs/rewrite-steps.md
Id: 01MAHJAEWT6ACCYQWPF2HB4VP6
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
After a history rewrite, the rule its push refusal leads to names the one trunk commit that keeps jig's reads alive. `rules-workflow.md`, After a history rewrite, says:
- a rewrite runs with no job open;
- right after it, one trunk commit rewrites each handoff note's `Commit:` to its new hash, from `git filter-repo`'s commit map;
- a record's `idea NN (<commit>)` and a documents-map entry's `commit` stay, since jig reads each only when it is added;
- a complete check is recorded before the next release.

`jig privacy history --replacements` ends by naming that paragraph. docs/hooks.md and docs/commands.md say the same. M2 needed no change: it already judges an idea commit only for a record that is added (the owner's (c)).

## Done-when evidence
- Rule paragraph (no job open, commit-map rewrite full or short, complete check before release): rules-workflow.md, After a history rewrite. It was read in review-work, review-change, and the waiver check.
- Printed line: `jig queue -- bash tests/smoke.sh holds privacy ideas` → rc=0, 140 PASS, 0 FAIL. That includes "PASS privacy history --replacements: its last line names the rule for the commit after the rewrite".
- Smoke case, same run:
  - "PASS rewrite: a held item ended by a note: its spec closes and the commit passes"
  - "PASS rewrite: once every commit is rewritten, the next commit is refused, naming the held item"
  - "PASS rewrite: one commit rewriting the note's Commit: to its new hash passes the hook, no --no-verify"
  - and the record cases: "PASS rewrite: a record still naming its idea at the dead hash takes a Status change, no --no-verify", "PASS rewrite: a new record naming an idea at a commit that doesn't hold it is still refused"
- Mutation run, with `if p in old: continue` removed (then restored): `smoke.sh holds` → rc=1, and only "FAIL rewrite: a record still naming its idea at the dead hash takes a Status change".
- docs/hooks.md and docs/commands.md: each says what the printed line says, and nothing more.
- `jig queue -- .jig/process/scripts/check.sh` → rc=0 at 3d5ed7bd.
- Test sections run: holds, privacy, ideas.

## Review
Round 1, review-work e111e74d: 1 blocking (the rule had the one commit rewrite records' idea hashes, which M2 refuses as an edit). The owner ruled "use (c)": the rule covers notes only. Also 1 optional, taken (hooks.md: "Its `--replacements` ends by…"). Taken: 0 should-fix, 1 optional; deferred: 0.
Round 2, review-change 119397b9: 0 blocking. 1 should-fix, taken (the spec's Given and Intent brought up to (c)). 1 optional, taken (a documents-map entry's commit named beside the record). Taken: 1 should-fix, 1 optional; deferred: 0.
Round 3, 3d5ed7bd: no review, docs-only change, waived by the owner. Its four sentences, each with the code it states:
1. Spec Given: "A record's `idea NN (<commit>)`: M2 judges it only when the record is added (`jig.py`, `record_rules`, `if p in old: continue`), so a rewrite leaves it harmless. A documents-map entry's `commit` is the same (`documents_rules` checks only entries new to trunk's map). [seen, reproduced]"
   - jig.py:8804 `if p in old: continue` comes before replaces_ideas at :8827.
   - jig.py:5062-5064 `had = {…at_rev(trunk, DOCUMENTS_MAP)…}`, then `for e in (… if e["slug"] not in had)`.
2. Spec Intent: "…the one commit that keeps jig's handoff notes naming live commits…". This states the rule as (c) narrowed it.
3. rules-workflow.md, After a history rewrite: "A record's `idea NN (<commit>)` and a documents-map entry's `commit` stay as they are: jig reads each only when it is added." Code: jig.py:8804 and :5064, as in 1.
4. CHANGELOG, Unreleased › Added: "A record's `idea NN (<commit>)` and a documents-map entry's `commit` stay: jig checks each only when it is added." Code: the same.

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
- [x] docs/commands.md — updated   (1 file)
- [x] docs/data.md — no change because the jig.py change is privacy_history's last printed line and the smoke change is sec_holds' rewrite case, neither of which this page describes   (1 file)
- [x] docs/hooks.md — updated   (1 file)
- [x] docs/jobs.md — no change because the jig.py change is privacy_history's last printed line and the smoke change is sec_holds' rewrite case, neither of which this page describes   (1 file)
- [x] docs/metarepos.md — no change because the jig.py change is privacy_history's last printed line and the smoke change is sec_holds' rewrite case, neither of which this page describes   (1 file)
- [x] docs/records.md — no change because the jig.py change is privacy_history's last printed line and the smoke change is sec_holds' rewrite case, neither of which this page describes   (1 file)
- [x] docs/workflows.md — no change because it doesn't describe What a push may hold or a history rewrite; the rule is stated once, in rules-workflow.md   (2 files)

## Shared files changed
- plugin/templates/jig/jig.py: privacy_history's last printed line only.
- tests/smoke.sh: the end of sec_holds (the rewrite case) and one assertion in sec_privacy.
- CHANGELOG.md: one line appended under Unreleased › Added.
- docs/commands.md, docs/hooks.md: the privacy history sentences.
- plugin/templates/jig/process/rules/rules-workflow.md: the new paragraph, After a history rewrite.

## Test by hand
In a throwaway repo: run `jig privacy history --replacements` and see the last line name rules-workflow.md, After a history rewrite.

## Left
Nothing.
