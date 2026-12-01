# fix-trunk-smoke: the six smoke cases trunk fails after records-and-ledgers

Source: the systems-map worker, 2026-12-01, comparing its sync with a detached checkout of main at 1631a68: "Six smoke failures are inherited from main; they fail identically there … init's \"c['version'] == 16\" (STAMP is 17 on main), touches fold-in/gate ×3, and release ×2 … release passes when run alone on either side and fails only in the big parallel set."
Source: the owner's standing rule until the next release (2026-12-01): jobs merge on their touched sections, and the complete check runs on trunk before the release. These failures surfaced under that rule; this job clears them before that check.
Kept separate from .jig/specs/windows-native.md: windows-native is building on the owner's PC as its own job (owner, 2026-12-01: "It's already started windows-native"); this is a small fix to trunk that must land before the pre-release complete check.

## Intent
Trunk's smoke suite passes again: each of the six failing cases is traced to the merge that broke it and fixed at its cause.

## Done when
- [ ] Each failing case is named in the handoff note with its cause and the merge that introduced it (records-and-ledgers, queue-machine-wide, or the two together).
- [ ] `init`'s version-stamp case agrees with `STAMP` as jig.py sets it, and the stamp is right for the layout records-and-ledgers writes.
- [ ] The three `touches` fold-in/gate cases pass, fixed in the code if the code is wrong, in the test if the test still expects the old log.
- [ ] The two `release` cases pass when run in a large parallel set, not only alone. If they share state with another section, that state is made per-section.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh init touches release` pass, and so does a large parallel set that includes release (the systems-map worker's set of 38 sections).

## Out of scope
- Anything else the complete check finds: that runs on trunk before the release.

## Touches
- `plugin/templates/jig/jig.py`
- `tests/smoke.sh`, `tests/**`

## Decisions
- The owner's guidance, 2026-12-01: corner cases that almost never happen rank optional at most; fix what breaks normal use.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
