# trim: cut jig to what 1.0.0 keeps, and drop every pre-1.0 shape

Source: the owner, jig hubnode session, 2026-12-01 (staged as trim.md)

Source: the owner, 2026-12-01, in jig's hubnode session: "sometime soon we convert every repo, and stop supporting jig older than that version, and trim out aaaaalll the excess code. That'll be version 1.0.0." Then: "before we cut 1.0.0 I want an inventory of every command and flag and an audit aimed at reducing the total number of commands and flags we keep and clarifying when something should be a command vs when its a flag vs when it's a skill or something else", and "command-audit seems like it's part of trimming, and trim and update still feel different, like trim should go first and then update." On old shapes: "agreed, pre-1.0 cannot be skipped by any repo". On retro: "Why does the retro skill change per repo, should the retro's create some kind of update to that repo's agents or rules or docs or logs or something? the skill itself should be consistent. I'd rather the default be for skills to be in jig and not be copied in." From the roadmap's `trim` scope, which this spec takes over: "Remove every pre-1.0 migration path from jig.py and its smoke cases; keep update's refresh of jig's own files".
Source: the owner, 2026-12-09, on item-ids: "we need to release another jig before 1.0.0". And 2026-12-10: "half the goal of 1.0.0 is to lose the thousands of lines of old migration code that are costing us so many hours of rework."
Source: a repo on jig, 2026-12-08 (jig-?feedback-2026-12-08-superseded-records-removal): "`jig update` tells the owner to delete decision records that the hook refuses to delete"
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-superseded-records-removal.md)
Source: a repo on jig, 2026-12-04 (jig-?feedback-2026-12-04-roadmap-edit-phase-rename), §1: "Update tells you to remove a superseded decision record, then the hook refuses the removal"
Source: a repo on jig / 2026-12-04 (staged as feedback-2026-12-04-roadmap-edit-phase-rename.md)
Scope: 1.0.0/build

## Intent
jig keeps only the commands, flags and skills it needs, with one rule for which is which, and no code or test for any shape older than the last pre-1.0 release (0.21.0), which every repo is on.

## Done when
**Every repo first.**
- [ ] The handoff note lists every registered repo with its layout stamp, each equal to 0.21.0's, as `jig repos` shows it. Removing a conversion strands any repo that hasn't run it.

**The audit.**
- [ ] An inventory of every command, every flag of each, and every skill: what it does, who runs it (the owner, a role, a hook), and the release it appeared in. It's committed as a table in `docs/commands.md`, with each entry's verdict: keep, merge into another, or cut.
- [ ] One rule for when something is a command, a flag or a skill (or something else), written once in `docs/commands.md`'s lead and pointed to from AGENTS.md's Code section. Each verdict in the table follows it.
- [ ] Every cut or merged command, flag and skill is gone, with its smoke cases. The note gives the count of each before and after.

**Old shapes.**
- [ ] Every path that reads, converts or tolerates a shape older than the last pre-1.0 release is gone. That covers:
  - `LAYOUT`'s old paths;
  - the update `STEPS` and the retired lists for those shapes;
  - the conversion flags (`--merge-log`, `--sweep`, `--glossary`) and any command that only converts (`move-in`), unless the audit keeps one with a reason;
  - the readers that accept old forms (old `D-NNN` ids, the old log's headings, a docmap fallback, legacy board names);
  - 0.21.0's check for items left in the old form (`staged:` and `spec:` roadmap entries, `Scope:` lines, `status:` headers, `(staged as …)` marks) and its hand-step text, once every repo passes it.
- [ ] `superseded_kept` is gone, with its lines in `jig update`'s review list. It was written for the single log; now it tells the owner to remove a replaced decision record, which the hook refuses. On a repo with a replaced record, a dry run has no "remove it" line.
- [ ] `jig update` keeps its refresh of jig's own files from the plugin, unchanged.
- [ ] The smoke fixtures for old generations (`tests/fixtures/ai-dev`, `jig-0.2`, `dot-jig-v7`, and any case building an older layout) are gone.
- [ ] `/jig:redocument` and `/jig:adopt` are kept or cut by the audit, each with its reason. Adopting a repo that never ran jig isn't an old jig shape.

**Retro.**
- [ ] `/jig:retro` writes no skill into a repo. A recurring fix becomes one of:
  - a section of `process.md`;
  - a line on a page;
  - a decision record;
  - a feedback report to jig, when the know-how isn't this repo's alone.

**Every part.**
- [ ] `marketing/FEATURES.md`: every cut row says retired, and why.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs where the release does.

**From the 0.20.0 retro, for trim's drafter** (the owner, 2026-12-05: "settle the done and moot rows as triaged, and note the 14 in trim.md"): fourteen deferred findings were settled as moot on the assumption that trim cuts code this spec doesn't yet name. Name each cut here, or reopen its findings:
- [ ] `contract_holders`, survey's scan for the old Now/Rules/Checks page contract, is cut (six findings rest on it).
- [ ] `contract_removals` and `trunk_answers`, update's catch-up after an older P2, are cut (two).
- [ ] The smoke `folders` guard for 0.17 path twins, and the old-notes fixture, are cut (five).
- [ ] The `--merge-log` conversion guard is cut (one).
- [ ] The smoke case in `sec_movein` for a moved page's citations moves to a section trim keeps.

## Out of scope
- The new update (numbered hand migrations, the shape check, templates for every shape, `copy-in/`, skills shipped in jig): `update-1-0`, after this.

## Touches
- `plugin/templates/jig/jig.py`
- `plugin/skills/**`
- `plugin/templates/jig/process/rules/*.md`
- `tests/**`
- `docs/**`, `AGENTS.md`, `marketing/FEATURES.md`

## Decisions
- The owner, 2026-12-01: the audit is part of the trim, and the trim goes before the new update.
- The owner, 2026-12-03, on the two bugs a repo reported in update: "don't build the update bugs: I check for changed section names when each old repo updates, and drop the wrong remove line in trim".
- The owner, 2026-12-01: corner cases that almost never happen rank optional at most.
- The owner, 2026-12-04, placed the roadmap-edit report's section 1 here, as moot once `superseded_kept` is gone.

- The owner, 2026-12-11: "we can go ahead and cut 0.20.1, actually its probably 0.21.0". The last pre-1.0 release is 0.21.0, and its layout is trim's floor; item-ids' format is migrated by hand in it.

Kept separate from update-1-0: the owner, 2026-12-01, "trim should go first and then update".


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
