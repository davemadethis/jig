---
id: 01MA26XHVKJ1JN775WTEW2DART
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-wrapped-invariants.md
source: a repo on jig, 2026-12-14 (01MA26XHW35H986V4AC3JPFV8M), issue 3: "The page-contract check reads only an invariant's first line". The owner, 2026-12-14, there: "that's a problem"
joined-from: 01MAHHGT0A4Y9K2J4WM6H64BV1
---
# bug-wrapped-invariants: the page-contract check reads a whole list item, continuation lines included

Source: a repo on jig, 2026-12-14 (01MA26XHW35H986V4AC3JPFV8M), issue 3: "The page-contract check reads only an invariant's first line". The owner, 2026-12-14, there: "that's a problem"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-trunk-records-gated-board-wrapped-invariants.md)
Source: a repo on jig, 2026-12-21: "The page check reads only an invariant's first line" (staged as feedback-2026-12-21-invariant-reads-first-line.md)

## Why
1. Why is a correct invariant flagged "without a why or a holder"? The check tests `" — "` and `"held by"` in the item, and its "held by" is on the item's second line.
2. Why is the second line missing? `section_items` returns each item as its first line only; continuation lines are dropped.
3. Why untested? `rules-docs.md`'s example item fits one line, and the smoke cases write one-line items.

## Givens
- [seen] `plugin/templates/jig/jig.py` `section_items`: "each as its first line without the marker". Called with `["- A rule — because B;", "  held by test_x.", "- C — D; held by test_y."]` it returns `['A rule — because B;', 'C — D; held by test_y.']` (run here, on trunk's `jig.py`, which is v0.21.0's, the report's `b4b470a4e01a`).
- [seen] The page-contract loop flags any item lacking `" — "` or `"held by"`; `holder_names_review` reads "held by" to the end of the string it's given, so a holder clause that wraps is cut there too.
- [assumed] Pages in other repos wrap list items to a line width as the reporting repo's do.

## One layer up
- `section_items` has one caller (the Invariants check), so joining continuation lines changes nothing else.
- Markdown itself joins an item's indented continuation lines into the item; the check should read the item as a renderer does.

## Correction
A correction at the reader: `section_items` joins each item's indented continuation lines to it, with one space, so both checks read the whole item.

## Intent
An invariant written over several lines is read whole, so one with a why and a holder passes and one without either is still flagged.

## Done when
- [ ] A page whose Invariants item reads `- A — B;` and, indented on the next line, `held by test_x.` has no page-contract finding from `jig update` or `jig survey` (smoke).
- [ ] An item with no "held by" anywhere in it, wrapped or not, is still flagged (smoke).
- [ ] An item whose wrapped holder clause names review is still flagged by the review-holder check (smoke).
- [ ] A blank line or the next `- ` ends an item; a fenced block inside the section is not joined to it (smoke).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh page_contract` pass while building.
- [ ] An entry in `.jig/product/promises.md` is read whole, its indented continuation lines joined to its marker line (`promise_entries`), so `promise_holder` reads a "held by" that wraps (smoke, `page_contract`):
  - a wrapped invariant whose holder names a test the repo has raises no "held only by prose";
  - a wrapped invariant whose continuation line names a test the repo lacks raises "names test `…`, which isn't in the repo";
  - a wrapped invariant with no holder still raises "held only by prose".

## Out of scope
- Holders the contract accepts (a check in the check script): `reported-fixes`.

## Touches
- `plugin/templates/jig/jig.py` (`section_items`, `promise_entries`)
- `tests/smoke.sh` (`page_contract`)

## Alternatives considered
- Have the Invariants check search the section's raw text — rejected because it then can't tell which item lacks a holder — this reason is [seen].
- Ask pages to keep each invariant on one line — rejected because it works against ordinary wrapping and the rule says nothing of line length — this reason is [seen].

## Decisions
- None beyond the correction.
- Interpreted: the homes spec moved invariants to `promises.md`, so a page's Invariants section only points (`promises.md` I1), and the old " — " and "held by" page check and `holder_names_review` are gone. Done-when bullets 1 to 3 map to today's checks this way. (1) A pointer item that wraps (`- \`promises.md\` I1,`, then `I2` indented) has no page-contract finding. (2) A stated invariant, wrapped or not, is still flagged, once, as the whole item. (3) A wrapped `promises.md` entry held by review alone still raises "held only by prose". The hubnode accepted this reading, 2026-12-23.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
