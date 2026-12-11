# item-ids-batch-fix: the 20 smoke cases the 0.21.0 batch check failed

Source: the checker, 2026-12-11: the batch check on 347f0af failed, 2924 PASS and 20 FAIL, in update, sync, pointers, withdraw, answered, buffer cites, removals, slash and family D. It traced them to the item-ids merge (2f61a9e): "`.jig/project/specs/s.md` is an item with no id: on main every item is numbered". The full output is in `.git/jig/gate-check-347f0af.out`.

Kept separate from cards-every-turn: it fixes a failed release check now; the other is held for the owner's rulings.
Kept separate from hubnode-guardrails: it fixes a failed release check now; the other is held for the owner's rulings.
Kept separate from one-search: it fixes a failed release check now; one-search waits for its scope and sweep.

## Intent
The full smoke passes on trunk again, so 0.21.0 can be released.

## Done when
- [ ] Each of the 20 failing cases passes. For each one, the fix says which it was:
  - a fixture that commits an item the old way: number it as a repo on 0.21.0 would, with `jig item id` or a numbered header, and keep what the case tests;
  - a real fault in item-ids' code: fixed in `jig.py`, with the case kept as its test.
- [ ] No case is deleted or weakened to pass. A case whose point is gone under items says why, in the note.
- [ ] Evidence: `check.sh` and each section named above pass: `init`, `sync`, `pointers`, `withdraw`, `answered`, `buffer`, `removals`, `slash`, `family`, plus `items` and `family_items`.

## Out of scope
- pairs, data-standard and one-search.

## Touches
- `tests/smoke.sh`
- `plugin/templates/jig/jig.py`, only where a case shows a real fault
- `CHANGELOG.md`, only for a code fix

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
