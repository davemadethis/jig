---
id: 01MANGK7AH55BMXJH9D9976A9C
target: jig
kind: spec
change: new
destination: .jig/project/specs/frozen-systems.md
source: the owner / 2026-12-22
---
# frozen-systems: a system marked `frozen: true` cannot be changed without the owner's explicit waiver

Source:
- The owner, 2026-12-22: approved a hard refusal, not a warning, on changing a frozen system (a fabricated board revision, a released public interface) unless the owner's explicit waiver is recorded, as `Allow-Frozen: <system>` or `--allow-frozen "<owner's words>"` on `open`, and never as a flag a worker can add on its own.

## Intent

Let the map mark a system as frozen, so that a change to its code is refused at commit and at the gate unless the job carries the owner's waiver, which only the hubnode or the drafter, on the owner's words, can give. Unfreezing for good is a trunk commit that changes the map.

## Givens

- `[seen]` The systems map is the board's, edited on trunk only (R5), and the hooks run trunk's copy of `jig.py` and judge a branch against trunk's board (`rules-jobs.md`, The rules and R5). So a worker's branch cannot add a flag or a waiver the hook will honor.
- `[seen]` A system owns its `code` globs (`rules-systems.md:36`), and a job changes only its `owns`, `shares`, `common` and new files (R3, `rules-jobs.md`).
- `[seen]` Precedent for a refusal with an owner-worded exception: a refused push is "the owner's to answer", and only on the owner's word does the hubnode run the `--allow` it names, "with their words" (`rules-workflow.md:77`). Precedent for a waiver line a hook reads in a spec: `Bug-for: <job>` on a line of its own, outside fenced code (`rules-jobs.md`, Waiting specs). `jig release --force` records its override in the commit message.
- `[seen]` The board's job entry holds `spec`, `state`, `after`, `owns`, `shares` and `reserved` (`rules-jobs.md`, The board), written only by the hubnode.
- `[seen]` The systems map allows only keys jig knows (`rules-systems.md:52`).

## Decisions

- `Interpreted:` **The flag.** A system in `.jig/product/systems.json` may carry `"frozen": true`. The hook refuses any other value. A subsystem inherits its system's flag; nothing else inherits it.
- `Interpreted:` **The refusal.** The commit hook refuses a commit, in a job or on trunk, that changes any tracked file matching the `code` globs of a frozen system, naming the system and the file, unless the commit's job holds a waiver for that system. `jig gate` refuses a job whose diff against trunk touches a frozen system's code without one, so a refusal missed at commit is caught before merge. A commit that changes only the map (to freeze or unfreeze) is a trunk commit and is not judged by this rule.
- `Interpreted:` **A warning first.** `jig open` and `jig rig` name a frozen system when a spec's Touches or `owns` reach it, so the owner hears of it before work starts. `jig survey` lists frozen systems.
- `Interpreted:` **The waiver has two forms, both read from trunk, never from the job's branch.**
  1. **A line in the job's spec**, `Allow-Frozen: <system>` on a line of its own outside fenced code, valid when the spec's Decisions quote the owner's words for it. `jig` checks that the line is on trunk and names a frozen system; that the words are the owner's is the reviewer's check (Tier 3: review), and the reviewer blocks a waiver with no quote.
  2. **`jig open <job> --allow-frozen "<system>: <owner's words>"`**, run by the hubnode on the owner's reply. It records the system and the words in the job's entry on trunk, and refuses an empty or non-frozen system. A worker cannot run it: jobs are opened by the hubnode, and the entry is the board's.
- `Interpreted:` **No silent flag.** No command a subnode runs adds, widens or removes a waiver. A waiver covers the named systems for that one job and ends with it. A merged job's waiver is not read by any later job.
- `Interpreted:` **Working alone.** With no job open, a change to a frozen system is made by first changing the map on trunk, on the owner's word. There is no commit-level override.
- `Interpreted:` **Derived files.** The merge into trunk may rewrite a file `derived_files` lists inside a frozen system: it is built from other files, and those are what the freeze protects. Anywhere else, a job's own commit included, the rule holds for it.
- `Interpreted:` **Unfreezing for good** is a trunk commit that removes `frozen` from the map, on the owner's word, like any map change (R5).

## Done when

- [ ] `systems.json` accepts `frozen: true` and refuses any other value naming the key (smoke).
- [ ] A job's commit that changes a frozen system's code is refused, naming the system and file; the same commit passes with a trunk-held `Allow-Frozen:` line or a `--allow-frozen` entry for that system, and is refused for a different frozen system (smoke).
- [ ] A waiver added only on the job's branch, to its spec or to a board file, is not honored (smoke).
- [ ] `jig gate` refuses a job that touches a frozen system without a waiver and passes one with it (smoke).
- [ ] `jig open --allow-frozen` refuses an empty word list and a system that is not frozen, and records the words (smoke).
- [ ] `jig open`, `jig rig` and `jig survey` name frozen systems as above (smoke).
- [ ] A change that only freezes or unfreezes the map is not refused by this rule (smoke).
- [ ] `rules-systems.md` and `rules-jobs.md` state the flag and the rule and end no longer than they began.
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `frozen`, `systems` and `rules` smoke sections pass while building.

## Out of scope

- What a system being frozen means in a project (a fabricated revision, a public interface): the repo's own, and the archetype templates' guidance.
- Per-file freezing, or freezing by tag.
- Any override outside a job.

## Touches

- `plugin/templates/jig/jig.py` (the systems-map validator, the commit hook, `cmd_gate`, `cmd_open`, `cmd_rig`, `cmd_survey`)
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-jobs.md`
- `plugin/skills/hubnode/SKILL.md`, `drafter/SKILL.md`, `reviewer/SKILL.md` (the waiver and its quote)
- `marketing/FEATURES.md`, `docs/commands.md`, `docs/jobs.md`
- `tests/smoke.sh` (a new section, `frozen`)

## Alternatives considered

- `Interpreted:` **A warning only.** Rejected (stager's reasoning; the coordinator's 2026-12-22 brief locked a hard refusal, and no typed owner words were relayed): a frozen system must not change by accident.
- `Interpreted:` **A per-commit `--allow-frozen`.** Rejected: a worker could pass it; the waiver is the board's or a trunk spec's.
- `Interpreted:` **A frozen flag in `config.json`.** Rejected: which systems are frozen is product truth, in the map.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
