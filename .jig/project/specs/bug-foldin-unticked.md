---
id: 01MA26XHVJJ89S1QNNW02TRGCR
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-foldin-unticked.md
source: a repo on jig, 2026-12-14, issue 3: "The gate calls an answered fold-in line \"unanswered\" when only its box is unticked"
---
# bug-foldin-unticked: the gate names a fold-in line that is answered but not ticked as unticked, not "unanswered"

Source: a repo on jig, 2026-12-14, issue 3: "The gate calls an answered fold-in line \"unanswered\" when only its box is unticked"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-share-effort-foldin.md)

## Why
1. Why "unanswered"? `cmd_gate` counts every fold-in line starting `- [ ]` as open and prints them all under "the fold-in in <note> is unanswered".
2. Why is an answered line open? The tick is required on every line; `pair_problem` and `item_answer` accept the answer itself, so only the box stops it.
3. Why did it cost a hunt? Lines open for a bad answer print with `<- why`; an unticked line prints with no reason, so the worker and hubnode look for a missing answer.

## Givens
- [seen] `plugin/templates/jig/jig.py` `cmd_gate`: `open_lines` takes every `- [ ]` line and every line holding `___`, then appends item and pair lines with a reason; all print under one heading, the unticked ones with no reason.
- [seen] The fold-in has plain lines (a page "still true?") whose tick is their only answer, so the tick can't be dropped for those.
- [assumed] The reporting repo ran an older `jig.py` (`16ba75730c06`); trunk's gate has the same code.

## One layer up
- Sibling: an item or pair line with a bad answer already says why (`<- blank: keep one of …`). The unticked case is the one line kind with no reason.
- Keeping the tick required for every line keeps one rule; the fix is the message.

## Correction
A correction in the message: each unticked line prints with `<- not ticked: answered lines read "- [x]"`, and the heading says "has open lines", not "is unanswered". Lines with no answer keep their own reason.

## Intent
A fold-in line refused only for its box says so, so the fix is the tick, found on the first read.

## Done when
- [ ] A note whose fold-in line reads `- [ ] D-?x vs … § D-0001 (docs/a.md): agrees` is refused by `jig gate`, naming that line with "not ticked", and the word "unanswered" appears nowhere in the output (smoke).
- [ ] A ticked line with a blank answer is still refused with its answer's reason (smoke).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke section pass while building.

## Out of scope
- Accepting an answered line unticked: rejected below.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_gate`, the fold-in check)
- `tests/smoke.sh` (the gate's fold-in cases)
- `plugin/templates/jig/process/rules/rules-handoff.md` (Fold-in: every answered line is ticked)

## Alternatives considered
- Treat a pair or item line with a valid answer as answered, ticked or not — rejected because plain lines have no answer but the tick, and two rules for one checklist invite the next miss — this reason is [seen].

## Decisions
- Interpreted: One layer up's one rule is stated in `rules-handoff.md` Fold-in, so a "no change because" line isn't read as needing no tick (the hubnode accepted it at review-work).
- Interpreted: the gate's board-page refusal of "no page needed" joins the per-line reasons, before "not ticked", and a line open for its answer with an empty box adds "and tick the box", so every open line takes one read.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
