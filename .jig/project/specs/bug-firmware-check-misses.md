---
id: 01MAXYS8TW5Z9CA9754CJ2EEPX
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-firmware-check-misses.md
source: the 0.24.0 retro, 2026-12-28
---

# The firmware check counts what it now misses

Source: the reviews of the 0.24.0 jobs (firmware-domain-ruleset, round 3). The owner, 2026-12-28: "settle the 0.24.0 findings as listed". The owner, 2026-12-28: "write the five retro fixes' specs now and build them after jig-modules".
Rests on: none

Build after `jig-modules`

## Intent
`elf_ksf_check.py` counts a shared global whatever its type is written as, counts no prototype as one, and finds an allocator the compiler renamed.

## Givens
Each was run at ac2d73eb, with eight such lines beside a function that passes.
- [seen] These count 0 and exit 0: `_Atomic(uint32_t) g;`, `typeof(int) g;`, `typeof(int) (*h)(void);`, `CB(int) (*h)(void);`, `uint32_t g section_ram(4);`. `uint32_t g;` and `_Atomic uint32_t g;` count, and exit 1. `shared_globals` deletes the leading call, type and all, and reads a lower-case trailing call as a prototype.
- [seen] These count as globals and exit 1: `WEAK uint32_t CRC1(uint8_t *p);`, `__weak void __init1(void);`. `MACRO_CALL` deletes the upper-case or `__` name with its parameters. The same lines named `crc1` count 0.
- [seen] With a stub `nm`, `malloc` and `pvPortMalloc` in an image with no `_sbrk` give the "may allocate without _sbrk" line; `malloc.part.0` and `pvPortMalloc.constprop.0` give nothing. `check_symbols` matches the whole symbol.
- [assumed] A real build where only the cloned symbol is left is rare.
- [seen] The rule below, tried on 53 statements, gave the right count on each, and still counted `RAM_SECTION(x) uint32_t g;`, `uint32_t g RAM_SECTION(x);` and `uint32_t g __packed_thing(4);`.

## Done when
- [ ] In `shared_globals`, `_Atomic(...)` and `typeof(...)`, with or without its underscores, stand as a type word anywhere, and so does any call that starts the statement, a `const` or `volatile` before it kept. Source: round 3, first finding. Smoke, `firmware`:
  - each spelling in the first given counts, as do `__typeof(int) g;` and `volatile CB(int) (*h)(void);`, and `_Atomic(uint32_t) a, b;` counts 2
  - with `const` in front, a variable counts 0 and a function pointer still counts 1, since the `const` is its return type's
  - `static`, `extern` or `typedef` anywhere in the statement counts 0, after a leading call too: `HANDLER(x) extern int g;`, `LOG_MODULE_REGISTER(app) typedef struct {...} foo_t;`
- [ ] A call after the name whose argument is only a number or a string is a macro, whatever its case, and the global counts (smoke, `firmware`). Source: round 3, first finding
- [ ] A name whose parentheses hold parameters (nothing, `void` or another type's name, a `*`, two words in a row) is a prototype, whatever its case, and counts 0, a parameter that is a function pointer included (smoke, `firmware`). Source: round 3, second finding
- [ ] `check_symbols` matches each symbol by its name before the first `.`, so both cloned allocators give the line their plain names give (smoke, `firmware`, with the section's `nm`). Source: round 3, third finding
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh firmware` pass, with the section's cases unchanged. Source: AGENTS.md

## Out of scope
- A C parser, or running the compiler: the check reads text so that it needs no toolchain for F9.
- Telling `T NAME(word);` as a prototype from a global with a macro when the word is no type's name: the text doesn't say. It is read as today, by the name's case, and a `jig F9` comment gets past a wrong refusal.

## Touches
- `plugin/templates/jig/process/scripts/elf_ksf_check.py`: `MACRO_CALL`, `shared_globals`, `check_symbols`
- `tests/smoke.sh`, or the tests by module: `firmware`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- Only a placeholder for the leading call (the reviewer's): rejected as not enough, because `volatile _Atomic(uint32_t) g;` and a lower-case trailing macro still count 0. This reason is [seen].
- A list of known section and qualifier macros: rejected because each vendor names its own. This reason is [assumed].

## Decisions
- Interpreted: a cloned allocator is named in the message by its plain name, which is the name a budget allows.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
