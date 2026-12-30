---
id: 01MA26XHVYV1RQYRP1QE4VVTJ8
kind: spec
target: this
change: new
destination: .jig/project/specs/skills-point-only.md
source: the owner, jig hubnode session, 2026-11-30 (staged as skills-point-only.md)
---
# skills-point-only: every rule stated once, and skills only point

Source: the owner, jig hubnode session, 2026-11-30 (staged as skills-point-only.md)

Source: the owner, 2026-11-30, in jig's hubnode session: "I can't think of a reason anything needs to be stated twice unless the second statement is documentation. jig.py, skills, and rules should be architected such that they do not overlap, they call to each other when needed." And: "skills dont need to restate anything in my opinion, they should just point with the minimum amount of context needed for each pointer (if any is needed at all)". Split from the staged `systems-and-modules` spec: job 5 of 5.
Source: the owner, 2026-11-11, in a repo on jig, from the waiting specs `gate-word` and `rename-job-sync`: "sync has two totally different jobs under one name, keep sync meta/para related and rename the other and audit other commands/names that have more than one job." Name picked Nov 11: `jig catch-up`.
Source: the waiting spec `refine-rules` (the owner, 2026-11-25): tighten the rulesets still over 200 lines, changing no rule.
All three folded in here on the owner's word, 2026-11-30 ("agreed on both, a new spec and a fold in"; "Batch 2: agreed on all, settled"), since they rewrite the same rule and skill sentences, and removed from trunk.

Build after `tests-by-module`

## Intent
Each rule is stated once, in its ruleset. `jig.py` enforces, docs describe, and skills point with only the context a pointer needs. Each ruleset is 200 lines or under, "gate" means only `jig gate`, a job takes in trunk with `jig catch-up`, and nothing in jig is called sync.

## Done when
- [ ] Every skill in `plugin/skills/` is rewritten. It names the commands to run and points to the rulesets, never restating a rule. Its text shrinks, and the before and after line counts are in the handoff note.
- [ ] A check in `check.sh` flags a skill sentence that repeats a ruleset's sentence, or a ruleset's sentence that repeats another's, naming both. Every skill and ruleset passes it.
- [ ] Each ruleset states only its own rules. A rule two rulesets both state lives in one of them, and the other points. What a rule's tiers mean is stated once, in a ruleset every repo has; `rules-data.md` and `rules-firmware.md` point to it.
- [ ] `docs/` is the one place a rule is described a second time, for a person.
- [ ] **Shorter rulesets** (from `refine-rules`): each ruleset is 200 lines or under, or carries a one-line reason for staying over (`wc -l`). No rule is added, dropped or changed in meaning: the handoff note lists, per file, each rule sentence before and after. Every citation of a moved section still resolves. `jig survey` reports no ruleset over 200 lines without its reason. `rules-docs.md` (552 lines) is split into smaller rulesets, whole sections moved out, so a session loads only the part it needs.
- [ ] **"Gate" means `jig gate`** (from `gate-word`): the "hazard gates" a release checks become "hazard checks", and the last of the M1 to P4 checks (M1 and M4) are called rules, as R1 to R8 are, in the rulesets, the skills, `docs/data.md` and jig's printed messages. `grep -rniE 'gates?\b'` over the rulesets and skills finds the word only for `jig gate` and the gate step.
- [ ] **`jig catch-up`** (from `rename-job-sync`): it merges trunk into a job's branch, which is today's job half of `jig sync`, unchanged. `jig sync` is removed outright: the parser has no such command, no alias stands in for it, and no message, rule, skill or page says it was there. Reading what another repo changed is `jig cites`. Every job-sync test runs through `catch-up`, the worker's `sync` step in `jig roles` and `jig flows` is renamed with it, and a search for "sync" as a jig word finds nothing in `jig.py`, the rulesets, the skills, `docs/` or `AGENTS.md` (smoke).
- [ ] `marketing/FEATURES.md`'s rows still hold, and none describes a restated rule.
- [ ] This job runs right after `tests-by-module`, as the owner placed it. A job after it writes its text to this job's rule: a skill points, a ruleset states.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The gate runs the tests the change touches, and the complete suite runs once per batch.

**From the 0.20.0 retro** (the owner, 2026-12-05: "take the triage's recommendations"):
- [ ] The designer skill says what `--folder` names (the designer's own folder), and its Workers section no longer prescribes read-only workers, as the owner ruled: "Standard shouldn't say".
- [ ] Every skill that adds `AGENTS.md`'s `process.md` pointer line adds it only when it isn't there; the worker's path creates `process.md` from its template when a task first needs it; the update and init skills name `templates/process.md`.
- [ ] `/jig:rig auto` treats a staged file marked `; unreviewed` as open, or names it, and never writes a spec from it silently.
- [ ] The stage skill's compaction window ends when the findings are written, not when they are fixed and shown.

## Out of scope
- New rules: this job only removes restatements, shortens rulesets and renames two words.
- Renaming `jig gate`, or an alias that keeps `jig sync` merging trunk: the owner wants each word to mean one thing.
- The tests' split: job 4, `tests-by-module`, runs just before this one.

## Touches
- `plugin/skills/**`
- `plugin/templates/jig/process/rules/*.md`
- `.jig/process/scripts/check.sh` (the repeat check)
- `plugin/templates/jig/jig.py`, through its modules (`cmd_sync`, a new `cmd_catch_up`, printed messages)
- `docs/`: the pages that name `jig sync` (`board.md`, `commands.md`, `interoperability.md`, `jobs.md`, `reviews.md`, `workflows.md`), and `data.md` for the hazard checks
- `tests/` (job-sync tests through `catch-up`), `AGENTS.md`
- `marketing/FEATURES.md`

## Alternatives considered
- Run this job earlier: rejected, because every job before it changes rules or skills, so rewriting the skills first would mean rewriting them again. [assumed]
- Run it before the skill-text specs drafted since (`requirement-sources`, `cards-every-turn`, `reported-fixes`, `record-and-handoff`, `promises`): rejected for the same reason; each adds or moves skill sentences this job would then restate-check again. [seen: their Touches]


## Decisions
- The owner, 2026-12-24, asked whether sync should keep its name for a repo reading what it cites: "Fold it into cites". On what `jig sync` does once nothing is called sync: "not just unknown, unnamed, nonexistent, gone". These replace the 2026-11-11 half that kept sync for a pararepo and its metarepo.
- The owner, 2026-11-30, on the order: last of the five, "Go ahead and split into 5 jobs in that order." It runs after `jig-modules` and `tests-by-module`.
- The owner, 2026-12-29, on `rules-docs.md`, which tightening alone can't bring to 200 lines: "split the docs ruleset into smaller ones". On the tier text, one of three exceptions: "land the three rulesets with the three small exceptions".
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": its place in the order, `--folder`, what is still called a gate, the docs pages, and the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
