---
id: 01MA26XHVTS4F4PH0YPF5JGAK0
kind: spec
target: this
change: new
destination: .jig/project/specs/jig-modules.md
source: the owner, jig hubnode session, 2026-11-30 (staged as jig-modules.md)
---
# jig-modules: jig's source as modules, one per system, built into one jig.py at release

Source: the owner, jig hubnode session, 2026-11-30 (staged as jig-modules.md)

Source: the owner, 2026-11-30, in jig's hubnode session, on whether `jig.py`'s length slows a job: "I agree splitting jig.py and compiling for install is a smart move", and "jig.py should be broken up, in fact our design system is supposed to match doc parts to product parts so they remain related. That means changing a component of jig.py narrows the docs that could be touched." Split from the staged `systems-and-modules` spec: job 3 of 5.
Source: a session, 2026-12-02 (jig-?depends-holds), on the map the modules follow: "jig's `systems.json` gives `jobs` and `hooks` no `depends`. The code disagrees." The owner asked for it: "Why don't you stage a spec to jig now for incorporation into 1.0 or into any of it's staged or specced documents to help shape it how you want."
Source: the owner, 2026-12-16, in jig's hubnode session, after privacy-tokens took five review rounds to route every repo name, written by hand in about fifty places, through one function: "how can we make sure jig doesn't allow us to build another piece of software like this". On one owner per fact: "Keep change 2".
Source: the owner, 2026-12-24 (staged as jig-modules-after-second-trim.md, `01MAMFJBWA2T5A51DKXF8WSTVG`), on this spec and `tests-by-module`: "could we already update it for what we've done so far?" Then: "Sounds like we can stage those, get the hubnode to settle them, so that thread can settle".

Build after `stubnodes-go`
Build after `cites-list`
Build after `family-machinery-goes`
Build after `family-declaration`
Build after `roadmap-entries`
Build after `moves-by-hand`
Build after `links-report`
Build after `publics-from-one-repo`
Build after `coordinator-reads-heads`

## Intent
jig's source is a package of modules, one per system in jig's `systems.json`. Release joins them into one plain `jig.py`, so every repo keeps the single file the hooks run.

## Done when
- [ ] jig's source lives in one module per system of jig, as jig's `systems.json` names them after `systems-map`. The modules are the board and jobs, hooks, records and ledgers, roadmap, staging, the family declaration, the repo registry, designers, cites, links, update, release and the rest. Each module maps to its system's page in `systems.json`.
- [ ] Release builds them into one plain, readable `plugin/templates/jig/jig.py`, and every caller stays unchanged:
  - the hooks' `git show <trunk>:.jig/jig.py`;
  - update's install;
  - `git hash-object` as `jig_version`;
  - `python3 <plugin>/templates/jig/jig.py`.
- [ ] `check.sh` fails when the built `jig.py` doesn't match a fresh build of the modules, naming the build command.
- [ ] A module imports only the modules of the systems its system's `depends` names in jig's `systems.json`. The same check reads each module's import lines before the build and fails on one outside `depends`, printing the import and both systems (smoke: a module importing a system its map doesn't list fails the check).
- [ ] Each fact jig writes by a rule (another repo's name, an item's id, a path's layout) is written by one module, its owning system's. The handoff note lists each fact with its module and the helpers that skip its rule (for repo names, `repo_token` and the plain name), a list the worker writes and the owner approves at handoff. The owning system's page names the writer in its body (`rules-systems.md`, one owner per fact, from requirement-sources).
- [ ] The import check also refuses a call to a listed helper outside its fact's owning module, by plain search for the listed names, printing the call, the fact and its owner. The owning page then states the fact under `## Invariants`, held by that step of the check script (smoke: a module calling `repo_token` outside its owner fails the check).
- [ ] jig's `systems.json` says what the code does: each system's `depends` lists every system its module imports after the split, `jobs` and `hooks` included, read from the code when the job starts. The handoff note lists each `depends` it added and why.
- [ ] A function that plainly belongs to another system than the banner it sits under moves to that system's module. The handoff note lists each move.
- [ ] The handoff note lists each module with its line count, and names each one over 1,000 lines.
- [ ] The refactor changes no behaviour: the complete suite passes at the gate with no test changed, except tests that read `jig.py`'s source (smoke's own checks of the file).
- [ ] AGENTS.md's Code section says the source is modules and the shipped file is built. "One file" now describes what ships.
- [ ] `marketing/FEATURES.md` has a row for the modules and the build, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.
 The complete suite runs at this job's own gate.

## Out of scope
- Shipping a zipapp: the shipped `jig.py` stays one plain `.py`, diffable in every repo that commits it.
- Any behaviour change: this job only moves code.
- Cutting anything from a module: `review-to-cut`'s, after this job.
- Merging the functions written many times over: the staged `one-way.md`'s, the last step of the build scope, which makes each job jig does in more than one place happen in one.
- The tests' split: job 4, `tests-by-module`.
- Rewiring the job loop so `jobs` and `hooks` depend on nothing (the rest of `depends-holds`): it adds a way for other systems to attach to open, handoff, gate, merge and the hook, which is more code than the map's correction, and `check-records`' reuse is right with a true map. It is a cut candidate on the 1.0.0 roadmap, for the owner.

## Touches
- `plugin/templates/jig/jig.py`, which becomes the built file, and its new source modules
- `.jig/process/scripts/release.sh`, `.jig/process/scripts/check.sh` (the build, its check and the import check)
- `AGENTS.md` (Code)
- the `docs/` page of each system owning a fact (one sentence naming its writer, and its Invariants entry)
- jig's `.jig/process/systems.json` (the modules' globs and each system's `depends`)
- `tests/` (the import check's case)
- `marketing/FEATURES.md`

## Alternatives considered
- Keep one source file: rejected by the owner, since its size slows every job's search for what a change touches. [seen: the owner's words above]
- Ship the modules as a package: rejected, because the hooks run `git show <trunk>:.jig/jig.py` into one temp file and run it. [seen: the hook's text]
- Make `jobs` and `hooks` depend on nothing, as `depends-holds` proposes: deferred to the owner as a cut candidate, since correcting the map gives `check-records` a true `depends` at no new code. [assumed: the attach mechanism's size wasn't measured]

## Decisions
- The owner, 2026-12-29, choosing between fitting the modules to today's systems, today's systems with calls running one way, and a new set of systems designed from what each piece is responsible for: "I think its now or never to do it the first principles way, that's what I favor." So this job starts from a new map of systems, each with its own page, calls running one way. The owner sees that map before any code moves, and the Done when lines that name today's map change with it.
- The owner, 2026-12-16: "Keep change 2", one owner per fact, held by a repo's check step where it can be checked mechanically; this job builds jig's.
- Interpreted: the check reads calls as it reads imports, by plain search for the listed names, with no parser: the worker's list, approved by the owner, says what to search for, so no code works out variants.
- The owner, 2026-11-30, on the order: after `systems-map`, whose map names the modules.
- Seen in `depends-holds`: `cmd_merge`, `cmd_gate`, `cmd_handoff` and `check_rules` call other systems' functions by name, so the job loop reaches other systems' code.
- The owner, asked 2026-12-23 whether the second-trim specs go ahead of this one: "Yes, before modules". Asked the same of all nine on 2026-12-24: "resolve them".
- The owner, 2026-12-23, on the repo registry and designers, which sat under the `pararepo` banner: "why is it organized like that, those should be in their own systems, no?", then "agreed; settled - part of refactor scope".
- Interpreted: "families" in the module list is the family declaration: what a repo's config says, the one function that answers docs-only, and the one that names a repo meta, para or ortho (`family-declaration`).
- The owner, 2026-12-23: "Sub 1000 lines should be a target for each part." On the three limits in other specs, 2026-12-24: "keep all three as one ladder, stated once". 1,000 is what jig aims its own parts at; this job only moves code, so a part over 1,000 is listed, not cut.
- Interpreted: four parts will still be over 1,000, by their size on 2026-12-23: survey (2,308), decision records (1,488), review and handoff (1,343) and items (1,019). `review-to-cut` takes up three of them after this job; decision records stay, and their near-copies are `one-way.md`'s.
- Interpreted: a function in the wrong banner moves to its system's module, with no change in behaviour. Seen 2026-12-24: the reading list and the systems listing sit under `review + handoff`, and about 600 lines of commit rules for docs and roadmaps sit under `family report`.
- The owner, 2026-12-23: "I found many examples of the same function basically being written 50 times. But that feels like a refactor to me. Probably worth doing at some point." Interpreted: that work is the staged `one-way.md`'s, not this job's, which only moves code.
- Interpreted, unanswered (the owner's, from `depends-holds`: "whether this is in 1.0.0"): (1, recommended) this job carries the import check and corrects the map; (2) also rewire the job loop to depend on nothing, `depends-holds` whole, as a job after this one; (3) leave `depends` unchecked. Because 1 makes the map true for `check-records` with a check and a JSON edit, and 2 adds code to a release meant to shed it.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
