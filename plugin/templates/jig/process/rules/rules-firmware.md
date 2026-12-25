# Firmware rules

## Firmware

How a repo's firmware is compiled, kept inside its memory, and proven. C and C++ on any microcontroller; one vendor's steps belong to that platform's skill, one board's facts to its page (`/jig:hardware`). A repo follows this file when its config sets `"firmware": true` or its systems map lists `boards`.

## How a rule is held

A rule is one line with five parts: its ID, its tier, the rule with its reason, what holds it, and when that runs.

- **Tier 1, never.** No exception, and nothing can silence it. No firmware rule is tier 1: nothing jig ships can hold one without exception.
- **Tier 2, must unless marked.** It blocks, unless a marker gives a reason: for a source file, a comment in it reading `jig F<n>: <reason>`; for a symbol in the image, an entry under `allow` in the budget file.
- **Tier 3, should.** Nothing blocks; the reviewer may raise it. A rule held only by prose is tier 3.

"The firmware check" is `.jig/process/scripts/elf_ksf_check.py`. It refuses what breaks a rule, stops on what it can't read, and prints `not checked:` for each rule or file it was given and couldn't judge, which is then the reviewer's. It holds nothing until its step in `.jig/process/scripts/check.sh` is there and uncommented, which `jig survey` reports:

```bash
NM=arm-none-eabi-nm python3 .jig/process/scripts/elf_ksf_check.py --elf build/app.elf --budget budget.json main || fail "the firmware breaks its rules"
```

`NM` names the toolchain's `nm` (default `nm`); the folders are the repo's own C, never a vendor's. The budget file is JSON, or TOML on Python 3.11 or later, every key optional:

```json
{"flash": 524288, "ram": 131072, "allow": {"_sbrk": "the display library allocates once, at boot"}}
```

## Compiler and floating point

- **F1** [3] Owned sources build with `-Wall -Wextra -Werror -Wreturn-type -Wconversion -Wdouble-promotion`; a vendor SDK's headers are `SYSTEM` includes and its sources keep its own flags. Why: these warnings are bugs on a small target, and one vendor warning makes a team turn them all off. Held by the reviewer, who reads the build files; the compiler holds each warning once its flag is on; at review.
- **F2** [2] On a single-precision FPU no arithmetic is `double`: a literal carries `f` (`0.1f`), a math call is the `f` one (`sinf`). Why: one bare `0.1` turns a hardware instruction into a software call many times slower. Held by the firmware check, which fails on Arm's soft-double helpers (`__aeabi_d*`) in an Arm image; on another architecture it prints that F2 wasn't checked, since a ROM's symbol table can list the helpers unused, and only F1's `-Wdouble-promotion` sees a `double`; at stop.

## Memory, stacks and interrupts

- **F3** [2] The image has a flash and a RAM budget in bytes, and fits both. Why: an image that grows unwatched fails at the update that no longer fits. Held by the firmware check, which adds up the image's loaded sections (flash: every one with contents; RAM: every writable one). Where code is copied to RAM, a section only reserves addresses, or read-only data sits in a section marked writable (an ESP32's `.flash.rodata`), that sum is wrong: use the vendor's size tool; at stop.
- **F4** [2] Nothing allocates from the heap after startup on a bare-metal or real-time path. Why: a fragmented heap fails after days, where no test looks. Held by the firmware check, which fails on `_sbrk`, the call newlib's `malloc` grows by; an image that allocates only at startup allows it with that reason, and any other symbol named as an allocator (`...alloc`, `...allocate`: an RTOS's own heap) is printed as not checked, left to the reviewer unless `allow` lists it; at stop.
- **F5** [3] Each task's stack size is written beside the high-water mark measured on the board, with its margin. Why: a guessed stack overflows into its neighbour. Held by the reviewer; at review.
- **F6** [3] No task's stack sits in external RAM (SPI or octal PSRAM). Why: that RAM is unreachable while the flash cache is off, and slow the rest of the time. Held by the reviewer; at review.
- **F7** [3] State an interrupt shares with other code is `volatile`, and every access wider or longer than one atomic load or store is an atomic operation or in a critical section. Why: `volatile` alone keeps the read, not the pair of reads. Held by the reviewer; at review.
- **F8** [3] An interrupt handler or timer callback never blocks, allocates, or logs through a driver: it records and signals a task. Why: it stalls everything below it, or deadlocks on a lock its own victim holds. Held by the reviewer; at review.

## Structure

- **F9** [2] A C file's Koopman Spaghetti Factor is 35 or less: its worst function's or macro's strict cyclomatic complexity (1, plus each `if`, `for`, `while`, `case`, `?`, `&&` and `||`), plus 5 for each non-constant global other files can reach, plus its lines of code divided by 20. Every branch of an `#if` is measured, and the worst counts. Why: branches, shared state and length each hide bugs, and together they make a file nobody can test. Held by the firmware check (`--max-ksf` sets another limit), which reads `.c` files and stops on one it can't follow (old-style parameters, a macro for a brace); headers, include files and C++ are left to the reviewer; at stop.

## Layouts and handover

- **F10** [3] A struct that goes on a wire or into flash has its padding written out, and a `_Static_assert` on its `sizeof` and on the `offsetof` of each field another program reads. Why: another compiler or one new field moves the bytes silently. Held by the reviewer, who looks for the assert; the compiler holds it once written; at review.
- **F11** [3] A bootloader checks the image, then hands over in this order: disable interrupts, stop the system timer and the peripherals it started, clear pending interrupts, set the vector table (`VTOR`), barriers (`DSB`, `ISB`), set the stack pointer (`MSP`), jump. `VTOR`, `MSP`, `DSB` and `ISB` are Cortex-M's; another core does the same steps by its own names. Why: an interrupt between two of these runs one image's handler on the other's memory. Held by the reviewer; at review.
- **F12** [3] A panic's log is flushed, or kept in memory a reset doesn't clear, before the reset. Why: the reset erases the only account of the crash. Held by the reviewer; at review.

## Verification

- **F13** [3] No I²C, SPI, UART or register mock is evidence that a driver works. Why: the mock repeats what its author believed about the part, which is what was wrong. Held by the reviewer; at review.
- **F14** [3] What a driver decides (parsing, scaling, state) is pure code in its own file (`*_logic.c`), with host tests built with `-fsanitize=address,undefined`. Why: it is most of the bugs, and it needs no board. Held by the reviewer; at review.
- **F15** [3] Screens and graphics are checked in a host simulator first, then on the panel. Why: a simulator shows layout in seconds, and nothing of timing or color. Held by the reviewer; at review.
- **F16** [3] A component is marked verified on its board's page only with evidence from the real board: the command and the log, capture or photo. Why: compiled is not verified. Held by the reviewer; at review.
