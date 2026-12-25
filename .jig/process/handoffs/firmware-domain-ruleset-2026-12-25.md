# Handoff: firmware-domain-ruleset

Commit: fb6ecc05e6185cc4d0ffcab55506c018b7d99dbe
Date: 2026-12-25
Spec: .jig/project/specs/firmware-domain-ruleset.md
Id: 01MANGK6WKKF8NQ4ZJW0PK7362
Deferred: .jig/process/deferred/firmware-domain-ruleset.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
An opt-in firmware ruleset, `rules-firmware.md` (F1 to F16), and its stdlib check, `elf_ksf_check.py`. `jig init` and `jig update` write both only in a repo whose config sets `"firmware": true` or whose systems map lists `boards`, and take them out when neither holds; every other repo sees no change. The check measures each C file's KSF across every `#if` branch and macro, reads the built image's symbols for a heap and soft doubles, and holds its flash and RAM to a budget. It exits 1 on a broken rule and 2 on what it can't read, and prints `not checked:` for what it doesn't judge. `check.sh` carries its step commented, `jig survey` says when a firmware repo doesn't run it, and the hook refuses a `firmware` other than true.

## Done-when evidence
All run at fb6ecc05, in one queue run: `jig queue -- bash -c '.jig/process/scripts/check.sh; … bash tests/smoke.sh firmware survey update rules cites'`: check rc 0; smoke rc 0, 145 PASS, 0 FAIL.
- Ruleset ships, installed only in firmware repos: 56 lines; "a plain software repo gets neither the ruleset nor its check from init, and update has nothing to write", "with `firmware` true, update --apply writes both, and dropping the key removes both", "a board listed in the systems map turns both on too", "init, run from the repo's own copy, writes both back from the clone's stash" PASS.
- The check ships with `--elf`, `--max-ksf` and `--budget`: "clean sources and an image inside its budget pass, 32 and 64 bit", "a C file over the KSF limit is refused with its numbers, and passes under a higher --max-ksf or a jig F9 comment", "_sbrk and a soft-double helper in the image are refused, each by its rule", "an image one byte over its flash and RAM budgets is refused, naming both", "what it can't read never passes" PASS.
- Honest tiers: F2, F3, F4 and F9 are tier 2, held by the check; the other twelve are tier 3, the reviewer's; none is tier 1.
- `marketing/FEATURES.md`: the row "Firmware rules (spec `firmware-domain-ruleset`)" is in the trunk checkout (untracked; the hubnode wrote it).
- Smoke tests: `sec_firmware`, 21 cases plus one on `jig survey`, with a stub `nm` and synthetic images, so no cross-compiler.
- Outside the suite, at e0e4ec18 (the script is unchanged since): the check over 1,008 C files of a vendor SDK couldn't follow 9, all old-style K&R sources. `--elf` was tried here on two real images, neither Arm; no real Arm image was tried by this session.
- Test sections run: firmware, survey, update, rules, cites; at earlier commits also data, hardware, folders, worktree_setup, roadmap and agents_lines. The full suite was not run: it is the checker's.

## Review
Round 1, review-work main..802badb0: 1 blocking, taken: 4 should-fix, 4 optional; deferred: 0
Round 2, review-change 802badb0..87c63346: 0 blocking, taken: 4 should-fix, 2 optional; deferred: 0
Round 3, review-change 87c63346..610111ab (the fixes and a sync resolved by hand): 0 blocking, taken: 0 should-fix, 0 optional; deferred: 6 (3 should-fix, 3 optional)
Round 4, review-change of the sync fb6ecc05, resolved by hand: 0 blocking, 0 should-fix, 0 optional; deferred: 0
Strikes: 1 of 3 (round 1). Rounds 1 and 2 turned on one class: the check never passes silently on something it didn't measure. Round 3 found round 2's fix of attribute macros partial: a global whose type is itself a call still counts 0, and some prototypes now count as globals. Both are in the Deferred file.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: the `/jig:hardware` bullet says what turns the firmware rules on and what `/jig:update` writes   (4 files)
- [x] docs/data.md — no change because the firmware rules sit beside the data rules and change none of them   (1 file)
- [x] docs/hooks.md — updated: the config bullet names the refusal of a `firmware` other than true; the page describes `check.sh` by when it runs, not by its steps   (3 files)
- [x] docs/jobs.md — no change because no job, review or handoff behavior changed; the worker and reviewer skills only read one more ruleset   (3 files)
- [x] docs/metarepos.md — no change because a family's rulesets are kept and removed as before   (1 file)
- [x] docs/records.md — no change because its survey sentences each still hold; the new survey line is about `check.sh`, which the page doesn't list   (1 file)
- [x] docs/workflows.md — no change because no role, step or flow changed   (3 files)

## Shared files changed
- plugin/templates/jig/jig.py: the trigger, the install and removal in init and update, the hook's refusal, and survey's line.
- plugin/templates/jig/process/scripts/check.sh: the check's commented step, beside the data rules'.
- plugin/skills/hardware/SKILL.md: a first board turns the rules on. plugin/skills/worker/SKILL.md and plugin/skills/reviewer/SKILL.md: one line each, to read the ruleset where the repo has it.
- tests/smoke.sh: `sec_firmware`, and `firmware` at the end of UNITS.
- docs/commands.md and docs/hooks.md: one sentence each. CHANGELOG.md: one line under Unreleased, Added.

## Test by hand
In a firmware repo, set `"firmware": true` in `.jig/process/config.json` (or list a board), commit, and run `jig update --apply`: `rules-firmware.md` and `elf_ksf_check.py` appear. Uncomment the check's step in `.jig/process/scripts/check.sh` with your source folders, image and budget, and run it: read its F lines and its `not checked:` lines. An Arm image is the case worth trying.

## Left
Nothing on the spec. Round 3's six findings are deferred to the release's retro (Deferred file).
