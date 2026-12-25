# Deferred: firmware-domain-ruleset

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | should-fix | A global whose type is itself a call counts 0, silently: `_Atomic(uint32_t) g;`, `typeof(int) g;`, a function pointer behind a call, a lowercase trailing macro. Eight `_Atomic(uint32_t)` globals exit 0 with no F9 line; written `_Atomic uint32_t`, they exit 1. A placeholder type word for a leading call would fix it | plugin/templates/jig/process/scripts/elf_ksf_check.py:39, 54, 67-69 | It was the last should-fix round; the reviewer reproduced it, and it counted 0 before that round too [seen] |
| 3 | should-fix | A prototype with an upper-case or `__` name plus a qualifier counts as a shared global: eight `WEAK uint32_t CRCn(uint8_t *p);` give KSF 40 and exit 1. New in the second round's fix | plugin/templates/jig/process/scripts/elf_ksf_check.py:39, 68 | It was the last should-fix round; it refuses too much, never too little, and `--max-ksf` or a `jig F9` comment gets past it [seen] |
| 3 | should-fix | An allocator the compiler cloned is missed, silently: `pvPortMalloc.constprop.0`, `malloc.part.0`. Matching the name before its first `.` would fix it | plugin/templates/jig/process/scripts/elf_ksf_check.py:25, 286 | It was the last should-fix round; reproduced with a stub `nm` only, and a build where the plain symbol is gone too is expected to be rare [assumed] |
| 3 | optional | An unrecognised body whose only branches are `&&`, `\|\|` or `?` passes with no F9 line | plugin/templates/jig/process/scripts/elf_ksf_check.py:131, 156 | It needs an unrecognised head and no statement keyword in the body, and file-scope initialisers use the same operators, so a fix risks false stops [seen] |
| 3 | optional | A refusal can name the function `MACRO` where a macro head is followed by an `#if` before its brace | plugin/templates/jig/process/scripts/elf_ksf_check.py:166 | Only the name is wrong; the count is right [seen] |
| 3 | optional | The comment "Braces two #if pairs open and close together" sits above the wrong fixture | tests/smoke.sh, `sec_firmware` | A misplaced comment; no test reads differently [seen] |
