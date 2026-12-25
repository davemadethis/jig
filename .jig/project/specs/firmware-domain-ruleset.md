---
id: 01MANGK6WKKF8NQ4ZJW0PK7362
target: jig
kind: spec
change: new
destination: .jig/project/specs/firmware-domain-ruleset.md
source: the owner / 2026-12-19
---
# firmware-domain-ruleset: add opt-in `rules-firmware.md` and stdlib ELF/stack/KSF check mirroring `rules-data.md`

Source:
- The coordinator's decision panel, 2026-12-24 (a button selection, not typed words), `firmware-trigger-rule`: "Opt-in config \"firmware\": true (Recommended)".
- The owner, 2026-12-19: "What specs would you stage to the repo to improve its score (and it's quality as a tool)" — selected `firmware-domain-ruleset` from the proposed specs.
- The owner, 2026-12-25, on listed `boards` turning the rules on beside the key: "hmm, I think a repo with a board almost certainly has firmware in it, you sure we wanna narrow that?"

## Intent

Ship an opt-in embedded/firmware ruleset (`plugin/templates/jig/process/rules/rules-firmware.md`) and a lightweight stdlib ELF/budget/KSF checker script — following the opt-in domain-ruleset pattern `rules-data.md` established for PostgreSQL — so firmware repos get tiered, mechanically verified hardware and embedded-testing standards without adding noise to non-firmware repos.

## Givens

- `[seen]` `AGENTS.md` defines `jig` for *"prototyping software and firmware with AI agents"*, requires a `marketing/FEATURES.md` row per feature, and defines `check.sh` / `tests/smoke.sh` as `jig`'s quick and complete checks.
- `[seen]` `jig` already ships `plugin/skills/hardware/SKILL.md`, `boards` in `systems.json`, and `plugin/templates/jig/process/templates/hardware.md` (whose component rows track hardware verification).
- `[seen]` In `v0.21.0`, `jig` established an opt-in domain-ruleset pattern with `rules-data.md` (68 lines, 3 tiers, 5-part rule lines, installed only when `config.json` enables `"data"`) paired with a mechanical checker uncommented in `check.sh`.
- `[seen]` No `rules-firmware.md` or built-in firmware ELF/stack/KSF/bus-mock checker currently ships in `plugin/templates/jig/`.

## Decisions

- `Interpreted:` Activate `rules-firmware.md` when `config.json` sets `"firmware": true` (the opt-in key, set by the `embedded-platform` archetype's `archetype.json` and writable by hand in any repo), or, for a repo that already uses it, when `systems.json`'s `boards` key (the page-list key `jig` has today) is non-empty. The trigger is a config key or that existing key, never a layer name: `jig` core holds no layer name — keeping plain software repos completely free of firmware rules, mirroring `rules-data.md`'s opt-in activation.
- `Interpreted:` Keep `rules-firmware.md` concise (`≤120` lines, well inside `RULES_CAP = 200`) in `rules-data.md`'s 3-tier, 5-part format, covering:
  - **Compiler & FPU hygiene:** `-Wall -Wextra -Werror -Wreturn-type -Wconversion -Wdouble-promotion` on owned C/C++ sources (vendor SDKs scoped as `SYSTEM` includes); `f`-suffixed float literals on single-precision FPUs.
  - **Memory, stack & ISR safety:** Static Flash/RAM/task-stack budgets, zero post-init heap (`_sbrk` / `malloc` ban on real-time/bare-metal paths), no RTOS task stacks in external SPI/octal PSRAM, `volatile` + atomics/critical sections for shared ISR state, and zero blocking or heap allocation inside ISRs or timer callbacks.
  - **Wire/flash struct alignment & bootloader handover:** Explicit padding + `_Static_assert(sizeof(...) == N)` / `offsetof` on packed wire/flash structs; ordered interrupt-disable / `VTOR` / barrier / `MSP` handover and pre-reset panic log flush.
  - **3-tier firmware verification & no hardware bus mocking:** Never mock I²C/SPI/UART/MMIO register buses to claim a `drv_*.c` driver is unit-tested — extract pure `*_logic.c` modules for Tier 1 host tests (`-fsanitize=address,undefined`), use Tier 2 host simulators for UI/graphics, and require Tier 3 real-hardware evidence before marking board components verified on hardware.
- `Interpreted:` Ship an optional stdlib Python checker script (`plugin/templates/jig/process/scripts/elf_ksf_check.py`) with CLI `elf_ksf_check.py [--elf <path>] [--max-ksf 35] [--budget <json-or-toml>] <src_dirs...>` that firmware repos uncomment in `check.sh`: brace-accurate C function/global Koopman Spaghetti Factor (`KSF = SCC_max + 5*N_globals + floor(LOC/20) <= 35`), `nm --print-size` banned-symbol check (`_sbrk`, soft-double `__aeabi_d*`) when `--elf` is supplied, and optional Flash/RAM budget checks when `--budget` is supplied. `Interpreted:` KSF is per file, since the formula takes the worst function's complexity, and counts only the non-static globals. `Interpreted:` (review, 2026-12-25) the check never passes silently on what it didn't measure: every `#if` branch and macro is measured and the worst counts, a C file it can't follow exits 2, and what it can't judge (soft doubles off Arm, another allocator than `_sbrk`'s, headers and C++, a size with no budget, a missing input) is printed as `not checked:`. `Interpreted:` the budget file also takes `allow`, a banned symbol with its reason, since a symbol can't carry a marker comment.

## Done when

- [ ] `plugin/templates/jig/process/rules/rules-firmware.md` ships (`Interpreted:` `≤120` lines, 3-tier / 5-part format) and is installed/updated by `jig init` / `jig update` only in repos enabling firmware (`"firmware"` in `config.json` or non-empty `"boards"` in `systems.json`).
- [ ] (`Interpreted:`) `plugin/templates/jig/process/scripts/elf_ksf_check.py` ships (stdlib Python only, zero adopting-repo names) supporting `--elf`, `--max-ksf`, and `--budget` checks.
- [ ] Every rule in `rules-firmware.md` is set honestly to Tier 1/2 only where a mechanical holder exists and Tier 3 (review) otherwise.
- [ ] `marketing/FEATURES.md` has a row for `rules-firmware.md` before the code lands (`[seen]` `AGENTS.md` rule).
- [ ] Smoke tests verify opt-in installation (absent in plain software repos, present when firmware/boards configured) and passing + refused fixtures for `elf_ksf_check.py` (using a synthetic `nm` stub/fixture so no cross-compiler is required).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and touched smoke tests pass.

## Out of scope

- Vendor-specific MCU bringup recipes (ESP-IDF / Zephyr / STM32 board quirks belong in platform skills or board pages, not `rules-firmware.md`).
- Requiring a cross-compiler toolchain inside `jig`'s own smoke suite.

## Touches

- `plugin/templates/jig/process/rules/rules-firmware.md` (new)
- `plugin/templates/jig/process/scripts/elf_ksf_check.py` (new)
- `plugin/templates/jig/jig.py` (opt-in rule copy in `init` / `update`, matching `rules-data.md`; `jig survey` names a firmware repo whose `check.sh` doesn't run the check)
- `plugin/templates/jig/process/scripts/check.sh` (the check's commented step, beside the data rules')
- `plugin/skills/worker/SKILL.md`, `plugin/skills/reviewer/SKILL.md` (one line each: read `rules-firmware.md` where the repo has it)
- `plugin/skills/hardware/SKILL.md` (pointer to `rules-firmware.md`)
- `marketing/FEATURES.md`, `tests/`

## Alternatives considered

- `Interpreted:` **Fold firmware rules into `rules-code.md` and `rules-tests.md`** — rejected: adds MCU register and ISR rules to every non-firmware repo's context window, violating `jig`'s opt-in domain separation established by `rules-data.md` (`[seen]`).
- `Interpreted:` **Keep firmware standards solely inside `hardware/SKILL.md`** — rejected: `hardware/SKILL.md` governs board pages and datasheets, not C compiler/FPU/ISR/bus-mocking/ELF invariants.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
