---
id: 01MAXYS8TW5Z9CA9754CJ2EEPX
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-firmware-check-misses.md
source: the 0.24.0 retro, 2026-12-28
---

# The firmware check counts what it now misses

Source: the reviews of the 0.24.0 jobs. The owner, 2026-12-28: "settle the 0.24.0 findings as listed".

## Intent

`elf_ksf_check.py` counts a shared global whatever its type is written as, counts no prototype as one, and finds an allocator the compiler renamed.

## The findings

In the reviewers' words. Reproduce each on trunk before fixing it.

- **firmware-domain-ruleset**, round 3, should-fix: A global whose type is itself a call counts 0, silently: `_Atomic(uint32_t) g;`, `typeof(int) g;`, a function pointer behind a call, a lowercase trailing macro. Eight `_Atomic(uint32_t)` globals exit 0 with no F9 line; written `_Atomic uint32_t`, they exit 1. A placeholder type word for a leading call would fix it. Where: plugin/templates/jig/process/scripts/elf_ksf_check.py:39, 54, 67-69. Then: It was the last should-fix round; the reviewer reproduced it, and it counted 0 before that round too [seen]
- **firmware-domain-ruleset**, round 3, should-fix: A prototype with an upper-case or `__` name plus a qualifier counts as a shared global: eight `WEAK uint32_t CRCn(uint8_t *p);` give KSF 40 and exit 1. New in the second round's fix. Where: plugin/templates/jig/process/scripts/elf_ksf_check.py:39, 68. Then: It was the last should-fix round; it refuses too much, never too little, and `--max-ksf` or a `jig F9` comment gets past it [seen]
- **firmware-domain-ruleset**, round 3, should-fix: An allocator the compiler cloned is missed, silently: `pvPortMalloc.constprop.0`, `malloc.part.0`. Matching the name before its first `.` would fix it. Where: plugin/templates/jig/process/scripts/elf_ksf_check.py:25, 286. Then: It was the last should-fix round; reproduced with a stub `nm` only, and a build where the plain symbol is gone too is expected to be rare [assumed]
