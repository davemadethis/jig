---
id: 01MA26XHVZGQEW0MG61QPAT0CV
kind: spec
target: this
change: new
destination: .jig/project/specs/trim.md
source: the owner, jig hubnode session, 2026-12-01 (staged as trim.md)
---
# trim: cut jig to what 1.0.0 keeps, and drop every pre-1.0 shape

Source: the owner, jig hubnode session, 2026-12-01 (staged as trim.md)

Source: the owner, 2026-12-01, in jig's hubnode session: "sometime soon we convert every repo, and stop supporting jig older than that version, and trim out aaaaalll the excess code. That'll be version 1.0.0." Then: "before we cut 1.0.0 I want an inventory of every command and flag and an audit aimed at reducing the total number of commands and flags we keep and clarifying when something should be a command vs when its a flag vs when it's a skill or something else", and "command-audit seems like it's part of trimming, and trim and update still feel different, like trim should go first and then update." On old shapes: "agreed, pre-1.0 cannot be skipped by any repo". On retro: "Why does the retro skill change per repo, should the retro's create some kind of update to that repo's agents or rules or docs or logs or something? the skill itself should be consistent. I'd rather the default be for skills to be in jig and not be copied in." From the roadmap's `trim` scope, which this spec takes over: "Remove every pre-1.0 migration path from jig.py and its smoke cases; keep update's refresh of jig's own files".
Source: the owner, 2026-12-09, on item-ids: "we need to release another jig before 1.0.0". And 2026-12-10: "half the goal of 1.0.0 is to lose the thousands of lines of old migration code that are costing us so many hours of rework."

## Intent
jig keeps only the commands, flags and skills it needs, with one rule for which is which, and no code, hook or test for any shape older than 0.22.0, which every repo is on.

## Done when
**Every repo first.**
- [ ] The handoff note lists every registered repo with its layout stamp, each on 0.22.0 or later, as `jig repos` shows it. Removing a conversion strands any repo that hasn't run it.

**The audit.**
- [ ] An inventory of every command, every flag of each, and every skill: what it does, who runs it (the owner, a role, a hook), and the release it appeared in. It's committed as a table in `docs/commands.md`, with each entry's verdict: keep, merge into another, or cut.
- [ ] One rule for when something is a command, a flag or a skill (or something else), written once in `docs/commands.md`'s lead and pointed to from AGENTS.md's Code section. Each verdict in the table follows it.
- [ ] Every cut or merged command, flag and skill is gone, with its smoke cases. The note gives the count of each before and after.

**Old shapes.**
- [ ] Every path that reads, converts or tolerates a shape older than 0.22.0 is gone. That covers:
  - `LAYOUT`'s old paths;
  - the update `STEPS` and the retired lists for those shapes;
  - the conversion flags (`--merge-log`, `--sweep`, `--glossary`) and any command that only converts (`move-in`), unless the audit keeps one with a reason;
  - the readers that accept old forms (old `D-NNN` ids, the old log's headings, a docmap fallback, legacy board names);
  - the check 0.21.0 added for items left in the old form (`staged:` and `spec:` roadmap entries, `Scope:` lines, `status:` headers, `(staged as …)` marks) and its hand-step text, once every repo passes it.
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
- The owner, 2026-12-03, on the two bugs a repo reported in update: "don't build the update bugs: I check for changed section names when each old repo updates".
- The owner, 2026-12-01: corner cases that almost never happen rank optional at most.

- The owner, 2026-12-11: "we can go ahead and cut 0.20.1, actually its probably 0.21.0". Item-ids' format is migrated by hand in 0.21.0.
- The floor is 0.22.0. The owner, 2026-12-21: "All our repos are updated to 0.22.0 at least. So there's no need to have extra tests or hooks for old style repos. The workers should focus on updating jig in the present, not getting bogged down by backwards compatibility and bloated code and tests. Be lean." What a 0.22.0 repo needs to move to a later format, one check with its hand step, stays.

- The owner, 2026-12-21, on the audit's rule for what is a command, a flag or a skill: "beutiful, yes. a founationally important distinction." The rule: a command is something jig does or refuses with no judgment, one job each; a second job on the same thing is an action word after the command, never a flag; a flag changes how a command does its one job (an input, a filter, an output form, the go-ahead for a dry run) or names a second step of that job; a skill needs a model's judgment or the owner's words; a hook must happen whether or not anyone remembers; a config key is a standing choice of the repo; a rule is what a session must know and nothing can run. No second name for anything.
- The owner, 2026-12-21, on the audit's verdicts: "All the rest as recommended." Those verdicts:
  - cut the old names `jig check`, `jig workflow`, `jig docmap`, `reviewed --recheck`, `release --major` and `--minor`;
  - cut the conversions `update --merge-log`, `--sweep` and `--glossary`, so `/jig:adopt` moves a never-jig repo's decision folder and changelog by hand;
  - `jig job` merges into `jig status`; `jig ideas` and `jig systems` stay;
  - `/jig:redocument` merges into `/jig:adopt`, which loses its parts for jig's predecessors; `/jig:repos` and the other skills stay;
  - `roadmap --draft` and `--edit` become action words; the other flags naming a second step of their command's job stay;
  - the guards refusing an old form (`Later:` and `Scope:` lines, the `queue` config key) go;
  - update's steps that add a missing file, and its mechanism for retired `AGENTS.md` lines, go.
- The owner, 2026-12-21, on `jig move-in`: "I think we should update the rule: where a meta has one para, the para may hold it's own roadmap. The roadmap move-in is only necessary when there are multiple paras to coordinate, hence one roadmap makes that easier."
  Interpreted: `jig move-in` is the step a family takes when a second pararepo joins, not a conversion, so it stays with its smoke section. Accepted by the hubnode, 2026-12-21.
- From the audit, 2026-12-21: the by-hand checks for items without ids and for superseded records kept are 0.22.0's own. They go once every repo's `jig update` dry run lists nothing under them. The readers of a metarepo's one-file decision log at a pinned release go once every pararepo's pin names a release holding records.
- The owner, 2026-12-21, in the hubnode's session, on the readers of a metarepo's one-file decision log that a pararepo's sync still runs: "Cut now". This replaces the wait in the line above for those readers. A pararepo whose cache still holds the one-file log syncs once across the change: that sync finishes cleanly, updates the cache, refuses nothing, and prints one line saying the older side has no records, so the report of the metarepo's changes is skipped and the owner reads them by hand. One smoke case covers that sync, and the release notes carry the hand step.
- Interpreted, accepted by the hubnode, 2026-12-21, from the owner's ruling above ("Be lean"): the readers that answer a pointer into a one-file log or ideas file from the records (`body_at`, `body_now`, `old_log_view`) are cut. The check that stays is the pointer rule's: with them gone, a pointer written `<metarepo>/.jig/decisions.md § <id>` is listed or refused, never silent, and a smoke case holds that. The hand step, in the release notes: the pointer names the record's file instead.
- Interpreted: a pararepo's sync reports only the metarepo changes this repo cites, since sync began reading the metarepo's trunk. A glossary term the repo doesn't use is left out by that rule, so the smoke case that expected an unused term in the report was wrong, and it now uses the term. The code is unchanged.
- Interpreted: `jig move` of an entry inside the one-file log or ideas file is an old shape, and it was the only code using two names jig.py never defined. That branch goes. An id still moves as its record or idea file, and a line of the changelog is refused as no claim.
- Interpreted: the inventory in `docs/commands.md` lists what jig has today, with no verdict column. A page describes the current version only, so a row for something cut, or a column that says keep on every row, has no place there. The verdicts for what went are in this section, and the handoff note carries the counts before and after.
- Interpreted: a cut takes its holders with it: the template's line telling a repo to write a skill and the skill template retro alone used, the comments beside each git read that a cut test checked, the hook markers of jig's earlier names, and each comment, docstring or rule sentence that described a conversion as current.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
