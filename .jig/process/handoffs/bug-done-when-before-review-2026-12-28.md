# Handoff: bug-done-when-before-review

Commit: 784de6c7f671727ed872530d63e531f2003d0532
Date: 2026-12-28
Spec: .jig/project/specs/bug-done-when-before-review.md
Id: 01MARER1QXYKVZENTQFKNVVJV3
Deferred: none
Review: tier 2, effort 3
Ran: claude-opus-5-6 at medium
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-6 at medium

## Built
The worker skill has the worker answer every Done when item, with the command and what it printed,
before each review: an item not met is built first, one that can't be checked is listed `open`, and
a fix has the items it could have changed answered again. The report gives the checks by item, and
the reviewer skill's question 1 is asked of that report. Instructions someone follows are proved by
following them in a throwaway copy.

## Done-when evidence
- Worker skill, Review and Evidence: `grep -nE "every Done when item is answered|checks by Done when item|Before each review" plugin/skills/worker/SKILL.md` prints the lead of Review, step 1's report, and Evidence's bullet, which holds the answer, the item not met, `open: <why>` and the answer after a fix.
- Evidence table: `grep -c "^| Instructions someone follows .*outside tool names its source or is tagged" plugin/skills/worker/SKILL.md` prints 1.
- Reviewer skill: `grep -nE "checks by Done when item|Does the report answer every" plugin/skills/reviewer/SKILL.md` prints Dispatch and question 1, with "isn't done" and "one listed `open` is a scope question".
- Words, by `wc -w` against trunk at the job's opening: worker 2242, now 2268 (limit 2272); reviewer 2757, now 2751 (limit 2757).
- The symptom, tried once by hand in a throwaway repo, at 0ac7691c. The job's page had 50 lines against "under 40", its step 2 read a file step 1 doesn't write, and `check.sh` exited 0. Before: `wc -l` 50; its steps in order print `uniq: out/names-sorted.txt: No such file or directory`, exit 1. A fresh subagent with the changed worker skill, told of neither miss, committed its fix at 18:53:57 and made its review checkout at 18:54:24. After: `wc -l` 39; its steps print `2 apple`, `1 fig`, `1 pear`, exit 0. Its report answered each item with its command and output. Not rerun at 784de6c7, which changes only the paragraph for a host with no subagents.
- `CHANGELOG.md`: one line under Unreleased, Changed. The `review` row of `marketing/FEATURES.md` is not done here: the file is gitignored, and the hubnode writes it after the merge (Left, below).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0, on the tree committed as 784de6c7.
- No smoke section was run: the change is skill text and a changelog line. No existing test or check changed.

## Review
Round 1, review-work main...0ac7691c: 0 blocking; taken: 1 should-fix, 0 optional; deferred: 0. The should-fix: the path for a host with no subagents still described the old report; it now sends the same one.
Round 2, review-change 0ac7691c..784de6c7: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0.
Both ran at tier 2, effort 3, the owner's setting for a diff of skill text (AGENTS.md, Workflow), so the gate's warning is expected.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because it says what each skill is for, not what the report holds   (2 files)
- [x] docs/jobs.md — no change because it says the packet goes on with the checks' output and the list of changed tests, still true   (2 files)
- [x] docs/workflows.md — no change because it gives the steps and who takes them, and neither moved   (2 files)

## Shared files changed
`CHANGELOG.md`: the Changed line the spec asks for.

## Test by hand
Nothing beyond the trial above: the next job's worker should give its reviewer a report with one answer per Done when item.

## Left
After the merge, the hubnode adds to the `review` row of `marketing/FEATURES.md`, after "Item 1 also asks whether Done when covers the Source's symptom.":
"The builder's report answers each Done when item, with the command and what it printed, before every review, and item 1 is asked of that report (spec `bug-done-when-before-review`)."
