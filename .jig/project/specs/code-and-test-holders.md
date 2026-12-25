---
id: 01MANGK87H651GYNYB14H4BNNZ
target: jig
kind: spec
change: new
destination: .jig/project/specs/code-and-test-holders.md
source: the owner / 2026-12-19
---
# code-and-test-holders: add stdlib mechanical holders promoting key `rules-code` and `rules-tests` rules from Tier 3 prose to Tier 2 checks

Source:
- The owner, 2026-12-19: "What specs would you stage to the repo to improve its score (and it's quality as a tool)" — selected `code-and-test-holders` from the proposed specs.
- The owner, 2026-12-23/24, in the Second Trim session: "Sub 1000 lines should be a target for each part".
- The owner, 2026-12-24: "keep all three as one ladder, stated once".

Build after `jig-modules`
Build after `standards-rulesets`

## Intent

Add lightweight, stdlib-only mechanical checks (after `jig-modules` and `standards-rulesets` land) that promote the highest-value code and test rules from Tier 3 review-only prose to Tier 2 automated enforcement: system/pure-core import boundaries, non-vacuous test & assertion-shrink guards, and unused-waiver detection.

## Givens

- `[seen]` `.jig/project/specs/standards-rulesets.md` ships `rules-code.md` and `rules-tests.md` with most rules at Tier 3 (review only) because `1.0.0/build` explicitly defers mechanical holders (system boundary import checks for adopting repos, broken/vacuous test checks, and unused-marker checks).
- `[seen]` `rules-data.md` establishes `jig`'s three-tier model (`Tier 1 never`, `Tier 2 must unless marked`, `Tier 3 should / prose`) and inline waiver comments (`jig <ID>: <reason>`), where `"a rule held only by prose is tier 3"`.
- `[seen]` `AGENTS.md` states `jig.py` is stdlib Python with no third-party dependencies, every feature gets a row in `marketing/FEATURES.md` before the code lands, and `check.sh` / `tests/smoke.sh` are `jig`'s quick and complete checks. `systems.json` already maps every system's `code`, `tests`, and `depends`.

## Decisions

- `Interpreted:` Sequence this work **after** `jig-modules` and `standards-rulesets` merge so it lands as a cohesive stdlib module rather than growing the monolithic `jig.py` (`[seen]`, 24,026 lines when read on 2026-12-24, 23,976 by the trim session's count, and shrinking). Any command this spec adds follows the file-length ladder below.
- `Interpreted:` Add one fast command (`jig lint`, wired into quick `check.sh`) covering four Tier 2 checks across Python, TypeScript/JS, and C/C++, each honoring `jig <ID>: <reason>` inline waivers:
  1. **System boundary & pure-core import guard:** Optional `"pure": true` (forbidding I/O, network, wall-clock, and vendor HAL imports) and `"forbid_imports": [...]` fields on a system in `systems.json`, plus cross-system private-helper import checks honoring `systems.json` `depends` (Python leading-`_` imports across systems; TS/JS imports targeting internal/non-barrel paths or `prv_`; C `#include` of private `.c` or `prv_` headers outside the owning system).
  2. **Helper-aware non-vacuous test & assertion-shrink guard:** In `jig lint`, reject assertion-free / log-only test functions, `#include "*.c"` in test files, and focused/skipped test markers (`.only`, `.skip`, `TEST_IGNORE`) unless waived. The vacuous-test scanner must be **helper-aware** (recognizing repo-defined assertion helpers in addition to built-in `assert`/`expect`/`TEST_ASSERT`/`EXPECT_*` calls, keeping false positives `<10%`) and verified against false-positive fixtures (string literals and helper-delegating tests). In `jig handoff`, compare assertion-call counts in modified test files against trunk and emit a reviewer fold-in checkbox whenever assertions shrank alongside production code edits (warning/fold-in item, not a hard block, so intentional spec changes proceed cleanly).
  3. **Non-vacuous check-execution proof & hand-edited module cap:** In `jig checked` / `check.sh` recording, verify that the test runner actually executed tests (`ran > 0` parsed from runner output), invalidate the check record if tracked files mutated mid-run (`run_unchanged`), and support `--proves TEST` on bugfix specs to tie red-green reproduction evidence to a named test. Also enforce the hand-edited source module refusal of the file-length ladder (below) in `jig lint`, exempting compiled single-file distribution bundles generated from modular source.
  4. **Unused-waiver check:** Flag inline `jig <ID>: <reason>` waiver markers whose guarded rule no longer triggers on that line/block, preventing stale suppressions from rotting into silent bug masks.
- `Interpreted:` Promote the corresponding rules in `rules-code.md` and `rules-tests.md` from Tier 3 to Tier 2 naming `jig lint` / `jig handoff` as their holder.
- `Interpreted:` **The file-length ladder, stated once, here.** Three tiers, and every other spec points to this one: **1,000 lines** is the target for each of `jig`'s own command modules (and the `jig.py` remainder shrinks toward it); **2,000 lines** is the advisory threshold for any repo (`jig survey` and the tune-up advisory name a hand-edited module past it); **3,000 lines** is the hard refusal `jig lint` makes of a hand-edited source module in any repo. Compiled single-file distribution bundles generated from modular source are exempt from all three.

## Done when

- [ ] (`Interpreted:`) `jig lint` runs using stdlib Python only, enforcing system `pure` / `forbid_imports` & cross-system private-helper boundaries, helper-aware non-vacuous test (`<10%` FP) / `#include "*.c"` / `.only`/`.skip`/`TEST_IGNORE` bans, the hand-edited source module refusal of the file-length ladder (exempting compiled single-file bundles), and unused `jig <ID>:` waiver detection across Python, TypeScript/JS, and C/C++.
- [ ] (`Interpreted:`) `jig checked` / `check.sh` verifies non-vacuous execution (`ran > 0` parsed from runner output, `run_unchanged` mid-run mutation invalidation, and `--proves TEST` red-green bugfix recording).
- [ ] (`Interpreted:`) `jig handoff` emits a fold-in checkbox whenever a job diff reduces assertion counts in existing test files alongside production code changes.
- [ ] Promoted rules in `plugin/templates/jig/process/rules/rules-code.md` and `rules-tests.md` are updated from Tier 3 to Tier 2 with `jig lint` / `jig handoff` as holder.
- [ ] `marketing/FEATURES.md` has a row for `jig lint` before the code lands (`[seen]` `AGENTS.md` rule).
- [ ] Smoke tests cover both passing and refused throwaway-repo cases for each check, including false-positive fixtures (string literals and custom assertion helpers), valid waiver acceptance, unused-waiver refusal, and `ran == 0` / mid-run mutation refusal.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and touched smoke tests pass.

## Out of scope

- Replacing language-native formatters/typecheckers; `jig lint` checks only structural and test-honesty invariants those tools miss.
- Firmware ELF/stack/ISR checks (staged separately in `firmware-domain-ruleset.md`) and test-flake/hermeticity checks (staged separately in `flake-and-hermetic-guard.md`, which extends `jig lint`).

## Touches

- `jig`'s lint and handoff modules (`plugin/templates/jig/jig.py` or post-`jig-modules` source modules)
- `plugin/templates/jig/process/rules/rules-code.md`, `rules-tests.md`, `rules-systems.md`
- `plugin/templates/jig/process/scripts/check.sh`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/` (smoke tests for `lint` and assertion-shrink handoff flags)

## Alternatives considered

- `Interpreted:` **Leave all code and test rules at Tier 3 review-only permanently** — rejected: prose-only rules decay across sessions, whereas mechanical Tier 2 checks catch boundary leaks, vacuous tests, and assertion-shrinking diffs deterministically before review.
- `Interpreted:` **Require external per-language linter plugins for every adopting repo** — rejected: `jig` is stdlib-only and needs uniform structural checks across Python, TypeScript, and C/C++ repos with zero extra toolchain installs.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
