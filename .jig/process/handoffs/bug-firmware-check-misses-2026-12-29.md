# Handoff: bug-firmware-check-misses

Commit: 58e869f10410b5a004a700c278b7b093bdc4319e
Date: 2026-12-29
Spec: .jig/project/specs/bug-firmware-check-misses.md
Id: 01MAXYS8TW5Z9CA9754CJ2EEPX
Deferred: .jig/process/deferred/bug-firmware-check-misses.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
F9 counts a shared global whose type is written as a call (`_Atomic(...)`, `typeof(...)`, any call that starts
the statement) and one with a macro after its name, and counts no prototype, each whatever its case. F4 matches
a symbol by its name before the first `.`, so an allocator the compiler renamed is named as the plain one.

## Done-when evidence
- Call-typed globals, and `const`, `static`, `extern` and `typedef`: smoke `firmware`, PASS "a global counts whatever call its type is written as, and none that is const, static, extern or a typedef".
- A number or a string in a call after the name: smoke `firmware`, PASS "a macro call after a global's name leaves it counted, and a prototype isn't one, each whatever its case".
- Prototypes, one with a function pointer parameter included: the same case, its `params0` folder.
- Cloned allocators: smoke `firmware`, PASS "an allocator the compiler renamed is named as the plain one".
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh firmware`: exit 0, 26 PASS and 0 FAIL (`grep -c '^PASS'` on its output).
- Test sections run: `firmware` and `hardware` (exit 0, 40 PASS and 0 FAIL, the same count command). No other section was run.
- Existing tests or checks changed: none. The `firmware` section gained three cases and their fixtures.

## Review
- Round 1, review-work main...f3773efe: 1 blocking, taken: a pointer global whose type is a leading call counted 0. Taken: 1 should-fix (an alignof in a trailing macro read as a parameter), 0 optional; deferred: 1
- Round 2, review-change f3773efe..58e869f1: 0 blocking. Taken: 0 should-fix, 0 optional; deferred: 2

## Fold-in

- [x] docs/firmware.md — no change because the page says the check fails on a C file too tangled to test and prints what it can't judge, and names neither how a global is counted nor how a symbol is matched   (1 file)

## Shared files changed
- `plugin/templates/jig/process/scripts/elf_ksf_check.py`: the fix.
- `tests/smoke.sh`: the `firmware` section's new cases.
- `CHANGELOG.md`: one line under Unreleased, Fixed.

## Test by hand
Nothing to watch: put `_Atomic(uint32_t) g;` in a C file and run the check with `--max-ksf 4` to see it counted.

## Left
Nothing.
