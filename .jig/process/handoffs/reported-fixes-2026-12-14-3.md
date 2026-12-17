# Handoff: reported-fixes

Commit: 76a566d28deb48fb2798fd85c8b949f0a3873fb3
Date: 2026-12-14
Spec: .jig/project/specs/reported-fixes.md
Id: 01MA26XHYQGVP42P1R1XW156SB
Replaces: .jig/process/handoffs/reported-fixes-2026-12-14-2.md
Deferred: .jig/process/deferred/reported-fixes.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
- `jig check` reads the decisions README alike staged or not: M2 compares it stripped on every side.
- An invariant may be held by a check in the repo's check script, named by its step (rules-docs Invariants, page.md, redocument); the review-holder finding names all four holders.
- A leftover not is named in rules-docs, pointed to from rules-decisions, asked by the reviewer (question 10), and the drafter and worker delete what the owner removes.
- `## Replaces` accepts `idea ?-<slug>` for an idea the same job opened and decided; `jig merge` numbers it past the ideas' highest, rewrites it to `idea NN (<its last commit>)` and `idea-?<slug>` to `idea-NN` in every file it brings in, and later ideas never take NN. decision.md and idea.md show the form.

## Done-when evidence
- The index: `smoke.sh decisions`: "PASS decisions: a new record and the README jig merge would write, uncommitted, give jig check no M2 line for the README" and "PASS decisions: the same README edited by hand gets it, unstaged and staged". With the old line restored, the first FAILs printing "M2 .jig/product/decisions/README.md is written by `jig merge`".
- The holder, rules-docs and the finding: `smoke.sh page_contract`: "PASS page contract: the review-holder finding names all four holders: a test, a check script's step, the screen, a board".
- The holder, update and the hook: "PASS page contract: an invariant held by a check script's step, named by the step, gets no contract or process line, and its commit passes the hook".
- Leftover not: rules-docs.md (Documentation, **A leftover not**), rules-decisions.md one pointer (Decision records); reviewer question 10; one line each in drafter (Spec, step 3) and worker (Work). Text, read in the diff.
- Replaces a job-new idea: "PASS decisions: a record whose Replaces names idea ?-wire, the job's own idea, deleted in its commit, passes", "PASS decisions: idea ?-ghost, which no commit of the job held, is refused, naming it", "PASS decisions: jig merge numbers it past the ideas' highest, and the record reads idea 02 (<its last commit>)", "PASS decisions: and rewrites a mention of idea-?wire in another file the merge brings in to idea-02", "PASS decisions: a later job's idea takes 03, never the 02 the record holds"; rules-decisions.md Ideas lists the form.
- Every part: `jig queue -- .jig/process/scripts/check.sh` rc 0 at 8d69c54; `jig queue -- bash tests/smoke.sh decisions ideas supersede page_contract update`: 230 PASS, 0 FAIL. The spec's `docs` section doesn't exist; page_contract stands in.

## Review
- Round 1, review-work main...a3e5a23: 0 blocking; taken: 2 should-fix (decision.md, idea.md name `idea ?-<slug>`), 1 optional (merge rewrites `idea-?<slug>` in every file); deferred: 1 (the bound on `idea N`, in the Deferred file).
- Round 2, review-change a3e5a23..8d69c54: 0 blocking, nothing new.
- Round 3, 8d69c54..5777db6: no review, docs-only, waived by the owner. The one sentence, in docs/records.md (the page contract, item 4): "An optional Invariants section: only the facts that must hold, each saying why and what holds it: a test, a step of the check script, or what is seen on screen or on a board." The code it states: `plugin/templates/jig/jig.py` page-contract check (the `" — "` and `"held by"` test at line 4993, and the review-holder finding at 4995-5000 naming the four holders), as `rules-docs.md` (Documentation, item 4) defines them.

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
- [x] docs/commands.md — no change because it names `jig merge` and `jig check` without the index's comparison, the Replaces forms or the holders   (5 files)
- [x] docs/data.md — no change because it covers the data rules, none of which this touched   (1 file)
- [x] docs/hooks.md — no change because it describes when the hooks run, not M2's index comparison   (1 file)
- [x] docs/jobs.md — no change because "It also numbers any new decisions" still holds; a decided job-new idea is numbered within that   (3 files)
- [x] docs/metarepos.md — no change because its idea and Replaces lines say an idea is replaced by a record, still true   (1 file)
- [x] docs/records.md — updated: the page contract's Invariants line names what holds an entry (a test, a check script's step, the screen or a board); the idea line "decided, in the commit adding the record that replaces it" still holds   (5 files)
- [x] docs/workflows.md — no change because it names roles and steps, not the reviewer's questions one by one   (4 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: M2's index line, the finding's text, REPLACES_*, number_placeholders, highest_in_history.
- `rules-docs.md`, `rules-decisions.md`: the holder, the leftover not, the Replaces form.
- `plugin/skills/reviewer`, `drafter`, `worker`: the leftover-not lines; `redocument`: the holders.
- `templates/page.md`, `decision.md`, `idea.md`: the holders and the Replaces form. superseded-records also edits decision.md (its line 24): expect a conflict there if it merges first.
- `tests/smoke.sh`: cases appended to `sec_decisions` and `sec_page_contract`.
- `docs/records.md`: the fold-in line above.

## Test by hand
Nothing to click: every part is covered by a smoke case.

## Left
Nothing: the spec is built whole.
