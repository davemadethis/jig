---
id: 01MA26XHVTS4F4PH0YPF5JGAK0
kind: spec
target: this
change: new
destination: .jig/project/specs/jig-modules.md
source: the owner, jig hubnode session, 2026-11-30 (staged as jig-modules.md)
---
# jig-modules: jig's systems drawn from first principles, each with its own modules and page, built into one jig.py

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
jig is 29 systems, each responsible for one thing, with its own page, and calls between them run one way. Its source is a package of modules, each belonging to one system. A build joins them into one plain `jig.py`, so every repo keeps the single file the hooks run.

## The map
A system uses only systems with a lower number. Measured on `af203094`: 1,321 named pieces in 20,796 lines, each placed by moving whole functions, no function's text changed. [systems-map.json](jig-modules/systems-map.json) gives every piece its system and module, and each system its page, code, tests and `depends`. [pages.md](jig-modules/pages.md) gives what each page takes.

| # | System | What it is responsible for | Lines | Uses |
|---|---|---|---|---|
| 1 | **base** | Reading and writing files, calling git, file locks, reading Markdown, and where jig's own files live. | 1,081 | nothing |
| 2 | **board** | The repo's settings, its list of open jobs, and the systems map file: reading, writing and checking their shape. | 423 | 1 |
| 3 | **registry** | This machine's list of repos: names, aliases, folders, and the secret token that stands for a name. | 366 | 1, 2 |
| 4 | **family** | Which repos belong together, and how one repo may name another in text. | 335 | 1, 2, 3 |
| 5 | **items** | What a spec or staged file is: its header, its id, what it waits on, its attachments. | 378 | 1, 3 |
| 6 | **workflows** | The roles, their models and efforts, and the order of steps in each workflow. | 313 | 1, 2, 4, 5 |
| 7 | **queue** | Sharing the machine between test runs. | 313 | 1 |
| 8 | **systems** | Which system owns a file, which tests guard it, what is frozen, and a page's address. | 451 | 1, 2, 5 |
| 9 | **pages** | The docs folder: what a page must hold, where each page goes, the glossary, promises and guides. | 2,138 | 1, 2, 3, 4, 5, 8 |
| 10 | **roadmap** | The plan: phases, scopes and what they hold, each item's state, the chart, and editing it. | 2,450 | 1, 2, 3, 4, 5, 9 |
| 11 | **decisions** | Decision records, ideas, workarounds and the changelog: their form, numbers and what they touch; what to read first. | 1,896 | 1, 2, 4, 8, 9, 10 |
| 12 | **cites** | What one repo relies on in another, and what between them isn't settled. | 576 | 1, 2, 3, 4, 5, 10 |
| 13 | **messages** | The inbox: sending, reading and waiting for messages between sessions. | 227 | 1, 2, 3, 4, 5 |
| 14 | **staging** | What waits to be taken in: checking, resolving, dropping, forwarding and splitting items, and the commit that says so. | 941 | 1, 2, 3, 4, 5, 6, 9, 10, 11 |
| 15 | **privacy** | What may leave the machine: the search before every commit and push, and the owner's identity. | 729 | 1, 2, 3, 4 |
| 16 | **data** | The database rules, the check of a schema against them, and the form of the data and hazard settings. | 483 | 1, 2, 4 |
| 17 | **designers** | Design sessions and sketchers: their folders, pointers and marks. | 313 | 1, 3, 4, 5 |
| 18 | **reviews** | Judging a job: its next step, bringing trunk into it, reviews, findings put off, handoff and gate, and the checkouts they run in. | 1,596 | 1, 2, 4, 5, 6, 8, 9, 10, 11, 12 |
| 19 | **export** | Building and publishing a public repo from a private one. | 457 | 1, 2, 3, 4, 15, 18 |
| 20 | **rig** | What the whole repo can start now: the picture, and running several jobs as a wave. | 921 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18 |
| 21 | **grants** | Work done on the owner's word given in advance, and its limits. | 343 | 1, 2, 3, 4, 5, 10, 20 |
| 22 | **jobs** | Opening a job, its files and numbers, and merging it. | 898 | 1, 2, 5, 8, 9, 10, 11, 15, 18, 20, 21 |
| 23 | **release** | The version, the retro, what a declared hazard blocks, and the release itself. | 314 | 1, 2, 3, 4, 9, 11, 12, 14, 15, 18, 22 |
| 24 | **hooks** | The git hooks: what a commit or push is refused for. | 625 | 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15, 16, 18, 19, 21, 22 |
| 25 | **survey** | A read-only report of where a repo differs from jig's shape. | 630 | 1, 2, 5, 8, 9, 10, 11, 24 |
| 26 | **update** | Setting jig up in a repo and bringing it to a newer version. | 1,123 | 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 18, 24, 25 |
| 27 | **commands** | The command line itself: every command and flag, `jig status`, `jig repos`. | 431 | 1 to 26 |
| 28 | **firmware** | The firmware rules, the board page and the size check. No code in `jig.py`. | – | 1, 2, 8, 9, 26 |
| 29 | **interoperability** | The contract all jig flavors meet. A page and its tests, no code. | – | 2, 3, 4, 5, 9, 10, 12, 14 |

What happens to today's pages: commands, data, glossary, hooks, interoperability, jobs and workflows stay, most of them smaller. metarepos and records go, their text moved to the pages of the systems that own it. Twenty-three pages are new files. base, registry, survey, update and firmware are nearly all new text, since no page describes them today.

## Done when
**The code**
- [ ] jig's source lives in `src/jig/<system>/<module>.py`, outside `plugin/` so it never ships, each module in the system the map gives it. A system may have several modules. No module is over 1,000 lines, and the handoff note lists each module with its line count.
- [ ] A build joins them into one plain, readable `plugin/templates/jig/jig.py`, and every caller stays unchanged:
  - the hooks' `git show <trunk>:.jig/jig.py`;
  - update's install;
  - `git hash-object` as `jig_version`;
  - `python3 <plugin>/templates/jig/jig.py`.
- [ ] `check.sh` fails when the built `jig.py` doesn't match a fresh build of the modules, naming the build command. Each job rebuilds `jig.py` and commits it, since its own tests run it (`rules-jobs.md`, Keeping merges mechanical: the lockfile's case), so it isn't in `derived_files`. A conflict in it is settled by rebuilding.
- [ ] A module imports only from its own system and the systems its system's `depends` names in jig's `systems.json`, and those `depends` form no ring, so calls run one way. `check.sh` reads each module's import lines before the build and fails on one outside `depends`, printing the import and both systems, and on a ring, naming it (smoke: a module importing a system its `depends` leaves out fails, and so does a `depends` that closes a ring).
- [ ] The refactor changes no behaviour. No function's text differs from trunk's: a comparison of every named piece, before and after, shows only moves, and the handoff note gives its output. No test changes, except those that read `jig.py`'s source or name a page that moved.
- [ ] A piece the map places where its code turns out not to fit is moved to a system that does fit, and the handoff note lists it with the reason. A change to what a system is responsible for, or to the number of systems, is the owner's.
- [ ] Each fact jig writes by a rule (another repo's name, an item's id, a path's layout) has one owning system. The handoff note lists each fact with its owner, its writers and the helpers that skip its rule (for repo names, `repo_token` and the plain name), a list the worker writes and the owner approves at handoff. The owning system's page names the writer in its body (`rules-systems.md`, one owner per fact).
- [ ] For a fact written in one module only, the check also refuses a call to a listed helper outside that module, by plain search for the listed names, printing the call, the fact and its owner. One invariant in `.jig/product/promises.md` covers the whole list, in the owner's approved words (Decisions), held by that step of the check script; the page of the system that owns the build script points to it (smoke: a module calling a listed helper outside its owner fails the check).

**The map and the pages**
- [ ] jig's `systems.json` on trunk is the map above: each system's page, code, tests and `depends`. The hubnode commits it from the worker's exact text before the first module's commit, since the hook refuses code no system lists, and again when a piece moves.
- [ ] Each system has its page, in the shape `rules-docs.md` gives a page. `docs/metarepos.md` and `docs/records.md` are gone. Every statement in today's pages is in one of the new ones, or the handoff note lists it with the reason it went (nothing goes only for length).
- [ ] No page states what another page states: the second one points.
- [ ] Every line in the README, the skills, the rulesets, the templates, the docs, the open specs, the staged files and the tests that names a page or section that moved names its new place. Handoff notes and retros stay as written. `git grep -E '(docs/|\()(metarepos|records)\.md'` finds only those, this spec and its attachments, and every link to a page's section resolves.
- [ ] AGENTS.md's Code section says the source is modules and the shipped file is built. "One file" now describes what ships. Its Commands section has the build command.
- [ ] The handoff report has the text of a `marketing/FEATURES.md` row for the systems, the modules and the build.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the smoke sections of each part pass while building. The job is gated `--batch`, and the complete suite passes on trunk after the merge, before another job opens.

## Out of scope
- Shipping a zipapp: the shipped `jig.py` stays one plain `.py`, diffable in every repo that commits it.
- Any behaviour change: this job only moves code.
- Cutting anything from a module: `review-to-cut`'s, after this job.
- Giving a file that several systems write (the config, the roadmap, the job list, the systems map, a repo's token) one writer: it means changing code, so it is the staged `one-way.md`'s. So are `AUTO_MERGE` and `GENRES`, changed while jig runs and read from other modules: only the built file runs, never a module on its own.
- Merging the functions written many times over: the staged `one-way.md`'s, the last step of the build scope, which makes each job jig does in more than one place happen in one.
- The tests' split: job 4, `tests-by-module`.
- Making `jobs` or `hooks` depend on nothing: the map puts them above what they use.

## Touches
- `plugin/templates/jig/jig.py`, which becomes the built file, and its new source modules
- the build script, and `.jig/process/scripts/check.sh` (the build's check and the import check)
- `docs/*.md`: twenty-three new pages, `docs/metarepos.md` and `docs/records.md` gone, the rest edited
- `README.md`, `AGENTS.md` (Code)
- `plugin/skills/`, `plugin/templates/` (only lines that name a moved page)
- `.jig/product/promises.md`, if the owner approves an invariant
- `.jig/project/specs/`, `.jig/project/staging/` and `.jig/product/systems.json`, on trunk, by the hubnode
- `tests/` (the check's cases, and lines that name a moved page)
- `CHANGELOG.md` (Unreleased, Changed)

## Alternatives considered
- Keep one source file: rejected by the owner, since its size slows every job's search for what a change touches. [seen: the owner's words above]
- Ship the modules as a package: rejected, because the hooks run `git show <trunk>:.jig/jig.py` into one temp file and run it. [seen: the hook's text]
- Fit the modules to today's systems, or keep today's systems and make their calls run one way: rejected by the owner for a new map. Measured, the first leaves every change able to reach all of jig, and the second 61% of it on average; this map, 44%. [seen: the owner's words of 2026-12-29]
- Fold survey into update and messages into workflows, for 27 systems: rejected, since each has its own command and its own readers. [seen: the owner approved 29]
- Make `jobs` and `hooks` depend on nothing, as `depends-holds` proposes: rejected, because the hook judges what every other system owns and a merge touches most of them, so both sit near the top of a one-way map. [seen: the map]

## Decisions
- The owner, 2026-12-29, choosing between fitting the modules to today's systems, today's systems with calls running one way, and a new set of systems designed from what each piece is responsible for: "I think its now or never to do it the first principles way, that's what I favor." Shown the map above, with folding to 27 as the other choice, the owner, 2026-12-29: "Start it".
- Interpreted: the one-way rule holds between systems. Modules inside one system may call each other both ways, as eight systems' do.
- The code moves first and the pages after, in separate commits: the order the owner was shown before "Start it".
- The owner, 2026-12-29, first approved seven promises, one per checked fact. Reading them against the code showed each could only say which file calls which function, which the build check's own list already says. Offered one promise for the list, six of the narrowed ones, or none, the owner, 2026-12-29: "one promise is fine". Its text, as shown: "In `src/jig/`, each function on the `FACTS` list in `scripts/build_jig.py` is called only from the file listed as its owner, and a fact leaves that list only on the owner's word. Why: each of these facts is written one way, by the part that owns it, and a session could otherwise drop a check to get past it."
- The owner, 2026-12-16: "Keep change 2", one owner per fact, held by a repo's check step where it can be checked mechanically; this job builds jig's.
- Interpreted: the check reads calls as it reads imports, by plain search for the listed names, with no parser: the worker's list, approved by the owner, says what to search for, so no code works out variants.
- Seen in `depends-holds`: `cmd_merge`, `cmd_gate`, `cmd_handoff` and `check_rules` call other systems' functions by name, so the job loop reaches other systems' code.
- The owner, asked 2026-12-23 whether the second-trim specs go ahead of this one: "Yes, before modules". Asked the same of all nine on 2026-12-24: "resolve them".
- The owner, 2026-12-23, on the repo registry and designers, which sat under the `pararepo` banner: "why is it organized like that, those should be in their own systems, no?", then "agreed; settled - part of refactor scope".
- The owner, 2026-12-23: "Sub 1000 lines should be a target for each part." On the three limits in other specs, 2026-12-24: "keep all three as one ladder, stated once". Interpreted: a part is a module, so a system over 1,000 lines is split into modules under it.
- The owner, 2026-12-23: "I found many examples of the same function basically being written 50 times. But that feels like a refactor to me. Probably worth doing at some point." Interpreted: that work is the staged `one-way.md`'s, not this job's, which only moves code.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
