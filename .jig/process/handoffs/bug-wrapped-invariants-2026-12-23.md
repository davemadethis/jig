# Handoff: bug-wrapped-invariants

Commit: 7fd004761dac78c55e597fe638c91dd9dc86bb7c
Date: 2026-12-23
Spec: .jig/project/specs/bug-wrapped-invariants.md
Id: 01MA26XHVKJ1JN775WTEW2DART
Source: a repo on jig, 2026-12-14 (01MA26XHW35H986V4AC3JPFV8M), issue 3: "The page-contract check reads only an invariant's first line". The owner, 2026-12-14, there: "that's a problem"
Deferred: .jig/process/deferred/bug-wrapped-invariants.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
The page check and `promises.md`'s check read a list item whole: `section_items` and `promise_entries` join an item's indented continuation lines with one space (the shared `wraps` helper). A blank line, an unindented line, the next item, a nested item or a fence ends an item, and a fenced block joins nothing; in `promise_entries` a heading is matched before a continuation. A pointer or a `Held by:` that wraps is read; an item with no holder is still flagged.

## Done-when evidence
- Wrapped pointer, no finding: `bash tests/smoke.sh page_contract` printed PASS "page contract: an item is read whole: a pointer that wraps passes, a stated invariant that wraps is one finding, and a blank line, a fence or a nested item ends an item" (read through today's checks, the spec's `Interpreted:` line).
- An item with no holder, wrapped or not, still flagged: the same PASS (the stated invariant `Keys wrap over two lines.` is one finding), and "promises: … a wrapped entry held by review or by nothing is prose" (I3).
- A wrapped holder naming review still flagged: the same promises PASS, H3 "held only by prose".
- A blank line or the next item ends an item, a fence joins nothing: the page_contract PASS above (wrap.md I3 fenced, I4 after a blank, I5 nested).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` exit 0; `python3 .jig/jig.py queue -- bash tests/smoke.sh page_contract` exit 0, 28 PASS.
- promises.md entries read whole: PASS "promises: an entry is read whole: a wrapped holder naming a test the repo has holds, one naming a test it lacks is named …" (I1 no finding, I2 "names test `test_rows_gone`, which isn't in the repo", I3 prose), and PASS "promises: a nested item is its own, so an entry with no holder doesn't borrow the holder nested under it" (I4).
- Sections run: page_contract, the touched one; the complete suite is the gate's.

## Review
Round 1, review-work a19ee23f: 0 blocking; taken: 1 should-fix, 1 optional; deferred: 1
Round 2, review-change 29ae6c22: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1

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
- [x] docs/commands.md — no change because it lists commands and flags, none of which changed   (1 file)
- [x] docs/data.md — no change because it describes jig's data files, not how a list item is read   (1 file)
- [x] docs/hooks.md — no change because the hook refuses the same thing, an invariant stated on a page, now read whole   (1 file)
- [x] docs/jobs.md — no change because nothing about jobs changed   (1 file)
- [x] docs/metarepos.md — no change because it names where a family's principles live, which is unchanged   (1 file)
- [x] docs/records.md — no change because it says what an entry holds and how it is written, one entry an item; reading a wrapped one whole changes neither   (1 file)
- [x] docs/workflows.md — no change because no step or role changed   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: `wraps`, `section_items`, `promise_entries`, the spec's two readers.
- `tests/smoke.sh`: `sec_page_contract`, the new cases.
- `CHANGELOG.md`: one Fixed line, appended under Unreleased.

## Test by hand
In a repo on jig, wrap a `promises.md` entry's `Held by: test `name`` onto its next line, indented, and run `jig survey`: the entry isn't listed. Remove the holder: it is listed as held only by prose.

## Left
Nothing.
