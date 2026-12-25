---
id: 01MA2X73FVAE7BY7D9WY6HWK9K
kind: spec
target: this
change: new
destination: .jig/project/specs/file-origin.md
source: a repo on jig, 2026-12-14 (staged as feedback-2026-12-14-survey-strays-lack-provenance.md, §1)
joined-from: 01MA26XHW2DDVXAY2PGGTV7VJX
---
# file-origin: every listing that asks where a file goes says where it came from

Source: a repo on jig, 2026-12-14: "survey's homeless documents come with no provenance". The owner, after `jig update` said 7 documents have no home and survey listed them, wanted "not just their names but when they were made, why, from where, etc".

Build after `survey-page-paths`

## Why
1. Why can't the owner place a stray from survey's list? Each line is a path, a line count, an inbound count and a last-commit date: nothing says who made it or why. [seen]
2. Why is that missing? Survey reads `git log -1` and an inbound count. It never reads the commit that added the file, though git and `jig merge` recorded it then. [seen]
3. Why is that the root? jig's rule is that the act records origin (`merge <job>` subjects, handoff notes); the listings that ask the owner to decide never read it back. [seen]

## Givens
- [seen] `plugin/templates/jig/jig.py`, `cmd_survey`: a markdown entry is `{path, lines, last_commit (git log -1), inbound}`; a homeless one adds `kind, to, fold, naming, named_at` from `doc_homes`.
- [seen] `cmd_survey`, the stray lines: `path, lines, N inbound, last <date>`. `naming` is collected for every homeless file and printed for other kinds (`named_by`), never for a stray.
- [seen] The heading over unlinked strays says "written once, never read since". That is a guess: nothing reads whether a file was read.
- [seen] `naming` skips handoff notes on purpose ("a handoff records what was true then"), so a stray its own job's note explains counts as unlinked.
- [seen] `home_findings` (the review list `jig update` prints) ends with "N documents have no home" → `/jig:survey`, naming none of them.
- [seen] `cmd_merge` writes every merge subject ending `merge <job>`; three readers already take the job back out with `(?:^|: )merge (\S+)$`.
- [seen] Handoff notes stay on trunk as `.jig/process/handoffs/<job>-<date>[-N].md` (221 in this repo); a spec is removed once its job merges (`rules-docs.md`, Homes).
- [seen] `not_docs` lives in `.jig/process/systems.json` (`DOCMAP_DEFAULTS`, and this repo's own file), as survey's hint says. The owner's quoted rule 1 in the report says `config.json`: a slip.
- [seen] The sibling listing `jig staging` already shows origin: each line names its kind, target, destination and `from <repo>`.
- [seen] Survey's code files in no system (`code_unclaimed`) and orphan datasheets (`datasheets_orphan`) also ask the owner where a file goes, and print a bare path.
- [assumed] One `git log` pass over the history is fast enough for a repo of thousands of files, where one per file is not. The worker measures it on this repo.

## One layer up
- Sibling: `jig staging` already shows where each staged file came from. Survey and update, which ask the same question of tracked files, don't. The difference is only that their origin is in git, not in a header.
- Sibling: every homeless kind but `stray` prints `named_by`; strays drop it. The same data, one kind left out.
- Existing pattern: the `merge <job>` subject regex, read in three places, and the handoff note named for its job. Both are the origin jig already records; nothing new needs writing at the act.

## Correction
A correction, not a workaround: the record exists at the act, so the fix is that the readers read it. One helper gives a tracked file's origin: the commit that added it (short hash, date, subject), the job whose `merge <job>` commit brought it to trunk, and that job's handoff notes that name the file. Every survey and update line that asks the owner where a file goes prints it: each homeless kind, code in no system, orphan datasheets, and update's no-home line, which also lists the paths. Survey proposes nothing by code: the survey skill tells the session how to propose each stray's home from those lines, by the owner's rules, and nothing moves before the owner answers through `findings`.

## Intent
An owner reading survey's or update's list of files with no home can tell each one's job, date and reason from the list itself, without asking a session to dig it out of git.

## Done when
- [ ] In a throwaway repo where job `harness` adds `tools/bench/README.md` and `jig merge harness` brings it to trunk, `jig survey` prints under that stray its adding commit's short hash, date and subject, `job harness`, and the path of harness's handoff note when that note names the file (`homes` smoke).
- [ ] `jig survey --json` carries the same on each homeless entry, as `origin: {commit, date, subject, job, notes: [paths]}`, with `job` empty for a file committed straight to trunk and `origin` empty for an untracked-history file (`homes` smoke).
- [ ] A file committed straight to trunk, with no merge, shows its commit and no job; a file added before the repo took jig shows its commit alone (`homes` smoke).
- [ ] A stray prints the files that name it (`named_by`), as the other kinds do. A stray named only by non-Markdown files carries the line that `not_docs` in `.jig/process/systems.json` would cover it, with the glob of its folder (`homes` smoke).
- [ ] The heading over unlinked strays no longer says "never read since": it says nothing links them, and a stray its job's note names stays there, with the note on its origin line (`homes` smoke).
- [ ] Survey's code-in-no-system and orphan-datasheet lines carry the same origin, on the file's own line (`homes` smoke).
- [ ] `jig update`'s "N documents have no home" row lists the N paths, each with its job or commit date (`update` smoke).
- [ ] Origin is read in one `git log` pass per survey or update run, not one per file; on this repo `jig survey` takes no more than a second longer than before (the worker shows both timings).
- [ ] The survey skill's no-home bullet tells the session to propose a home for each stray from its origin line and its `named_by`, by the owner's rules: a licence or release-source file that ships with code stays and gets a `not_docs` glob; a harness's README says when the harness runs, and its steps go to `.jig/process/process.md` § Release and its command to `AGENTS.md`'s Commands or the release script when it runs before a release, or to its system's page in `docs/` when it runs while working, the README then deleted or kept as a pointer under `not_docs`; a prototype's notes are deleted when the prototype wasn't kept (git keeps them), or what they established goes to its system's page and the file is deleted; anything else gets its Homes line from `rules-docs.md`. It waits for the owner's answer on each through `findings` before moving, deleting or listing anything.
- [ ] The symptom is gone: in a repo with seven strays its jobs added, survey's list shows each stray's job and date with no session asked to look them up (`homes` smoke, three strays from three jobs).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `homes` and `update` smoke sections pass while building.

## Out of scope
- Moving, deleting or homing any stray: the owner's word, through `findings`, as now.
- A system moved under another counting as new (§2 of the same report): the hubnode splits it into G7's work.
- A sketcher's staging reaching its designer, and the blanked `source:` line, from the same group: `record-and-handoff` carries the first, privacy-tokens (4b61d3c0) fixed the second.
- Pages a system names (`page_shapes`, the page contract): their system is their origin, and the fix each line prints is mechanical.
- A per-file classifier that guesses a harness, a prototype or a licence from the text: the session proposes from the facts, by the skill's rules (simple lists over clever matching).

## Touches
- `plugin/templates/jig/jig.py`: one origin helper beside `naming`; `cmd_survey` (homeless entries of every kind, `code_unclaimed`, `datasheets_orphan`, the stray printing and its heading); `home_findings`' no-home row. Survey's JSON is read by `cmd_survey`'s own printing and the `homes` smoke; update's row by `cmd_update`. Each has a Done when line.
- `plugin/skills/survey/SKILL.md` (No home in the taxonomy).
- `tests/smoke.sh` (`homes`, `update`).
- `marketing/FEATURES.md` (a row for origin in listings, before the code).

## Alternatives considered
- Count a stray its job's handoff note names as linked, as the report asks — rejected because `naming` skips handoffs on purpose: a note records what was true then, not that anything reads the file now. Origin and use are two facts, and the note belongs on the origin line — this reason is [seen].
- Have survey compute a proposed home per stray by the owner's four rules — rejected because telling a harness README from a prototype's notes is text matching the owner has ruled against; the session proposes from the origin and the skill's rules, and the owner answers — this reason is [seen] (the owner's rule on simple lists over clever matching).
- Fold this into `survey-page-paths`, which also touches `cmd_survey` — rejected because that spec checks a page against its code, a different fact with a different reader; the two can build in one job if the hubnode opens one, without one spec holding two intents — this reason is [assumed].
- Print only the first-commit date — rejected because a date says when, not why or from where; the job and its note do — this reason is [seen].
- Leave it to the session that reports survey — rejected because every session would rerun the same git queries by hand, and the survey skill tells it to report the output — this reason is [seen].

## Decisions
- Interpreted: "every listing that asks someone to decide" is every survey and update line that asks the owner where a tracked file goes: the homeless kinds, code in no system, orphan datasheets and update's no-home row. `jig staging` already shows origin and is left as is.
- Interpreted: a file's job is the one whose `merge <job>` commit first brought it to trunk; the adding commit's subject gives the why. A spec is removed at merge, so the job's handoff notes that name the file are the "spec or note" the report asks for.
- Answered: the owner's four rules from the report are general jig rules for proposing a stray's home, written into the survey skill, not code, and `not_docs` is named in `.jig/process/systems.json`, where it lives. The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- Interpreted: "written once, never read since" is dropped because nothing measures reading; "nothing links them" is the fact survey has.
- Interpreted: the survey skill waits for the owner's answer on each stray in the session and doesn't name `findings`, because `rules-docs.md` says "A stray and a metarepo page in no genre have no id", so the config can hold no answer for one. Nothing moves before the owner answers, as the Done when asks.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
