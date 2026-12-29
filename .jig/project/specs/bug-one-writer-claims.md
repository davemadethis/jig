---
id: 01MB1BPJTZQM0T50QYNJ9TT8T3
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-one-writer-claims.md
source: the reviewer of jig-modules, 2026-12-29
---
# Promises and pages name only writers the code bears out

Source: the reviewer of `jig-modules`, 2026-12-29, in two blocking reviews in a row. The symptom, as the hubnode's brief put it: "promises and pages name a single writer the code doesn't have".
Bug-for: jig-modules
Rests on: none

## Why
1. Why do they name a writer the code doesn't have? Each names one function, taken from the job's facts list, and nobody searched for a second writer by what is written.
2. Why did one function look right? The rule gives a fact one owning system, and the build check one module. The sentences say one function, which is narrower than either.
3. Why did no check catch it? The build check refuses a call to a listed helper from another module. It can't see a path, a key or a file written some other way.

## Givens
- [seen] `FACTS` and `problems()` in `scripts/build_jig.py` refuse a line calling a listed helper in any module of `src/jig/` but the owner's, and nothing else. `check.sh` runs it.
- [seen] `rules-systems.md` (Systems) gives a fact "one owning system, whose code is its only writer and whose page's body names that writer". The job's spec asks the same of each page.
- [seen] `decided_new_ideas` numbers an idea in the same module as `give_numbers`. So "only this module" is true, and "only `give_numbers`" is false.
- [seen] `cite_read` gives the same hash as `cited_hash` and isn't on the check's list, so any module can get that hash and pass I5's check.
- [seen] 99 claims read against the code: the 7 promises and 92 on the pages and in the root files. All 7 promises say more than the check holds, 33 claims on 17 pages are false, and 59 are true.
- [seen] In a throwaway clone with this wording applied, `jig rules --staged` says ok. A planted call to each of the nine helpers in another module fails the build check, naming the call; a planted call to `cite_read` passes it.
- [seen] No smoke section reads the sentences this changes (a search of `tests/smoke.sh` for the pages' names).

## One layer up
The sentences that are true have the same form: `refuse_push` makes the code, `repo_token` makes the token, `cites_stamp` writes the stamp. What differs is the fact. Each of those is made at one point in the code. The false ones are about a file, a path or a number that several commands touch. The pattern to follow is `docs/messages.md`: it says what `cmd_send` decides, then who writes the messages it doesn't.

## Correction
A correction: each sentence says what the function or command it names does, and names the other writers where there are any. Each promise says what the build check holds, a module and its helpers.

## Intent
Every sentence saying who writes, decides, reads or names something is true of the code, and each promise says only what its check holds.

## The fix
One commit of wording. Line breaks are the worker's; the words are these. Each page still names its fact's writer. The numbered lines say what breaks the text now, so the reviewer can look there.

`docs/base.md`

1. `worktree_refusals` in `src/jig/update/review.py` builds the path by hand, twice.

```diff
- `worktrees_dir` names the worktrees' folder, and every part of jig that needs one asks it.
+ `worktrees_dir` names the worktrees' folder for the commands that make one; `jig update` works the path out itself when it looks for leftovers.
```

`docs/board.md`

2. `Board.load(working_tree=True)` reads the files as they are, for `open`, `share`, `mark`, `reserve`, `merge`, `gate`, `roadmap` and `staging resolve`; the hooks' own load reads trunk.
3. `cmd_init` writes all three files, `board_follows` (`src/jig/registry/registry.py`) the config's `name`, and `save_board` runs only from `jig update --apply`; every other edit of the config or the map is by hand.

```diff
- jig reads it before nearly every step, always as [trunk](glossary.md#trunk) has it, so no branch can change the rules it is judged by.
+ jig reads it before nearly every step. The git hooks read it as [trunk](glossary.md#trunk) has it, so no branch can change the rules it is judged by.
- The board's own `save` writes the open jobs, and `save_board` the config and the map below. Only the [hubnode](glossary.md#hubnode) edits either one, on trunk, and `.jig/product/systems.json`, the map of the repo's [systems](glossary.md#system), the same way.
+ The map of the repo's [systems](glossary.md#system), `.jig/product/systems.json`, is the board's too. `jig init` writes all three where a repo has none. After that `jig open`, `share`, `reserve`, `mark` and `merge` write the open jobs, and the config and the map are the [hubnode](glossary.md#hubnode)'s to edit by hand, on trunk. Two commands change those as well: `jig update --apply`, when it carries out your answers to its [findings](pages.md#findings), and `jig repos add` or `rename`, when the config's `name` has to follow.
```

`docs/registry.md`

4. The designer skill has a session add its folder's pointer to the list by hand where no shell can run jig (`plugin/skills/designer/SKILL.md`, Starting).
5. `stored_path` returns the path as this host sees it when no `JIG_PATHS` pair covers it.

```diff
- `save_repos` writes the list, and keeps every key it doesn't know.
+ `save_repos` writes the list for every jig command, and keeps every key it doesn't know. Where no shell can run jig, a designer's session adds its pointer by hand.
- The list only ever holds your own paths, so one given as a mount is saved as yours.
+ A path given as a mount that a pair covers is saved in the list as your own.
```

`docs/family.md`

6. `jig cites path` fills a copy of a cited file under `.git/jig/`.
7. `jig repos` and `jig status` list them, as the page's next paragraph says.
8. `addressed_here` (`src/jig/family/names.py`) and `cmd_repos` match a listed repo by its folder alone, so a second clone isn't the same repo there.
9. `repo_ref` is called only in `src/jig/staging/staging.py`. `cmd_grant` commits the names typed in `--repos` into `grant.json` without it.

```diff
- plans from the metarepo's roadmap and cites its docs, and nothing copies them.
+ plans from the metarepo's roadmap and cites its docs instead of committing a copy.
- Nothing lists the members.
+ No config lists the members.
- `my_entry` finds which repo in `jig repos` a checkout is: by its folder, or by the address of its git remote, so a second clone is the same repo.
+ `my_entry` finds which repo in `jig repos` a checkout is, for its family, its links and the privacy search: by its folder, or by the address of its git remote, so a second clone is the same repo there. A message's `to` and a staged file's `target` find a listed repo by its folder alone.
- `repo_ref` picks which, and text jig writes into a repo goes through it.
+ `repo_ref` picks which when jig forwards a staged file to that repo.
```

`docs/items.md`

10. `src/jig/roadmap/states.py` also reads the open jobs, the handoff notes and the commit messages.

```diff
- No key says how far along an item is: its folder does, and [the roadmap](roadmaps.md) reads its state from that.
+ No key says how far along an item is: [the roadmap](roadmaps.md) works that out.
```

`docs/systems.md`

11. `job_waivers` (`src/jig/systems/owners.py`) also takes the spec's `Allow-Frozen:` line, which no job entry keeps.

```diff
- The job keeps each waiver, with your words, in its `allow_frozen`.
+ A waiver given to `jig open --allow-frozen` is kept, with your words, in the job's `allow_frozen`.
```

`docs/pages.md`

12. `move_entries` and `remap_contradictions` (`src/jig/pages/findings.py`) and `unanswered_ending` (`src/jig/systems/owners.py`) build ids themselves.

```diff
- and each has an id, its kind and its path, which `finding_id` makes.
+ and each has an id: its kind, then its path or the thing it names. `finding_id` makes the id a finding is listed under; jig builds one of the same shape itself to look an answer up, or to keep it when a page moves.
```

`docs/roadmaps.md`

13. `cmd_update` never calls `ensure_roadmap`, and the other callers write it only in the trunk checkout, on trunk, with nothing staged (`seed_held`).
14. `roadmap_dumps` makes the text and writes no file. `jig roadmap hold` and `unhold`, `jig staging drop` and `jig item split` and `join` write the file too.

```diff
- `jig init` writes it, `jig update` adds it where it's missing, and a command that finds none on trunk writes it then.
+ `jig init` writes it. Where trunk has none, `jig roadmap`, `jig rig` and several other commands commit it, when run in the trunk checkout with nothing staged.
- `roadmap_dumps` writes the file, which is JSON in jig's folder, records nobody reads by hand. `jig roadmap draft` writes it as a draft to edit (`roadmap_draft`), and `roadmap edit` checks the draft and writes it back.
+ The file is JSON in jig's folder, records nobody reads by hand, and `roadmap_dumps` makes its text for every command that writes it. `jig roadmap draft` writes a draft of it to edit (`roadmap_draft`), and `roadmap edit` checks the draft and writes it back. Holding, dropping, splitting or joining an item changes the file too.
```

`docs/decisions.md`

15. `decided_new_ideas` (`src/jig/decisions/numbers.py`) numbers an idea one job opens and decides, and `jig staging resolve` on trunk numbers what it lands.
16. `jig staging resolve` on trunk calls `write_decisions_index` too.

```diff
- `give_numbers` gives each one, and a number is never used twice.
+ `jig staging resolve` on trunk numbers the records it lands. `give_numbers` works each number out, past every one the folder ever held, so none is given twice. An [idea](#ideas) that one job both opens and decides gets its number from `decided_new_ideas`, in the same way.
- `.jig/product/decisions/README.md`, which the merge writes, lists every record on disk with its status.
+ `.jig/product/decisions/README.md`, which jig writes whenever it numbers a record, lists every record on disk with its status.
```

`docs/reviews.md`

17. The gate takes a note written by hand under a name of that form (`handoff_notes` matches the name; `gate.py` allows for one).
18. `cmd_handoff` writes only the template with the job's name in it; the worker fills in the rows (`rules-handoff.md`, Handoff, gate, merge).
19. With no job, `cmd_gate` prints a `git worktree remove --force` for you to run; and the same section says a checkout with someone's work in it stays.

```diff
- The name of the note's file is made there and nowhere else.
+ It names the note's file after the job and the day.
- wait in `.jig/process/deferred/<job>.md`, which the handoff writes, until
+ wait in `.jig/process/deferred/<job>.md`, which `jig handoff` starts and the worker fills in, until
- Every other worktree a step needs is made by a jig command and removed by the command that records the step, so no step ends with its worktree left behind.
+ Every other worktree a step needs is made by a jig command, and the command that records the step removes it. Working alone, with no job, you remove the gate's checkout yourself, with the command `jig gate` prints.
```

`docs/grants.md`

20. `cmd_grant` checks no caller: the command typed in a terminal or run by another agent tool starts one. The hook that refuses the model (`plugin/scripts/grant-guard.sh`) covers Claude Code's shell tool.
21. `grant_state` also reads the record's `end`, the wave's specs on trunk, and the scope's state in the roadmap.

```diff
- Only your typed line starts one: the skill runs
+ Your typed line starts one: the skill runs
- Whether it is live comes from the clock and the board alone.
+ Whether it is live is worked out from its recorded end, the clock, and the wave's specs or the scope's state on trunk, never from what a session says.
```

`docs/hooks.md`

22. `hook_text` makes the text; `cmd_install_hooks` writes the files, and `jig init` calls it too.
23. As for grants.md: the command itself starts one from any terminal.
24. `plugin/scripts/grant-guard.sh`, before a shell command, doesn't look for the opt-in marker; `check.sh`, `format.sh`, `inbox.sh` and `wave-workers.sh` do.

```diff
- `hook_text` writes every hook, for `install-hooks` and for `jig update`.
+ `hook_text` makes each hook's text. `install-hooks` writes them, and `jig init` and `jig update --apply` do the same.
- naming `/jig:grant`: only the owner's typed `/jig:grant` starts one.
+ naming `/jig:grant`, the line the owner types to start one.
- The other hooks run only in a repo that opted in. The session-start hook runs nothing of the repo's: it reads and prints one line.
+ Two of these need no opt-in, since they run nothing of the repo's: the one before a shell command, and the one at session start, which reads and prints one line. The others run only in a repo that opted in.
```

`docs/jobs.md`

25. `jig open` refuses another job's owned file as well, and `jig rules` runs the same check, as the page says.
26. `cmd_open` takes the number given in `--reserve <counter>=<n>`.

```diff
- The hook alone decides R1 to R4, from the board on trunk.
+ The hook decides R1 to R4 from the board on trunk.
- `next_number` picks each.
+ `next_number` picks the next free one, unless `--reserve <counter>=<n>` names a number an adopted branch already holds.
```

`docs/survey.md`

27. `cmd_survey` calls `ensure_roadmap`, which commits an empty roadmap on trunk where there is none.

```diff
- It changes nothing and refuses nothing.
+ It refuses nothing, and changes nothing but a missing [roadmap](roadmaps.md#what-a-roadmap-holds), whose empty structure it commits on trunk.
```

`docs/commands.md`

28. As for survey.md.
29. As for survey.md.

```diff
- `/jig:survey` takes a read-only inventory of a repo against the jig shape
+ `/jig:survey` takes an inventory of a repo against the jig shape
- Read-only inventory of this repo against the jig shape
+ Inventory of this repo against the jig shape
```

`docs/update.md`

30. `cmd_init` writes your changelog, glossary and promises where they are missing, as the page's Commands say.
31. `write_templates` rewrites the templates jig builds on every run, and `ensure_roadmap` removes an empty roadmap from a pararepo.
32. `carry_out` also renames the page in the systems map and moves its other answers, and `settle` drops an approval or a deferral whose finding is gone.

```diff
- Both keep to jig's own files: what is yours is listed for you, never converted.
+ Neither converts what is yours: update lists it for you.
- `jig init` never overwrites: a file that is already there stays as it is.
+ `jig init` never overwrites a file of yours: one that is already there stays as it is.
- Pages you have approved moving are the one thing of yours it touches: it moves each with `git mv` and drops the finding.
+ It also carries out your answers to its [findings](pages.md#findings): it moves each page you approved with `git mv`, points the systems map and the page's other answers at the new path, and drops an approval or a deferral whose finding is gone.
```

`docs/privacy.md`

33. `jig release` runs the same search before it builds, and `jig merge` runs it on the merge message.

```diff
- The search runs in the [git hooks](hooks.md#git-hooks), and hooks can't stop everything.
+ Commits and pushes are searched in the [git hooks](hooks.md#git-hooks), and hooks can't stop everything.
```

`.jig/product/promises.md`, the entries under `## Invariants`, in full. What breaks each one now: I1, a designer's session writes a folder by hand; I2, `src/jig/privacy/search.py` reads remotes itself; I3, `jig roadmap edit <file>` takes a draft from anywhere; I4, `decided_new_ideas`; I5 to I7, the check holds the module, not the function.

```
### registry

- I1 In `src/jig/`, only `registry/registry.py` calls `swap_prefix`, which turns a folder on this host into the path this machine's repo list stores, and back. Why: a second module turning paths its own way could store a session's mount, which no other session would find. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### family

- I2 In `src/jig/`, only `family/names.py` calls `remote_address`, which puts the address of a checkout's git remote in the form two checkouts are compared by. Why: an address compared in two forms would make two clones of one repo look like two repos. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### roadmap

- I3 In `src/jig/`, only `roadmap/edit.py` calls `draft_path`, the place `jig roadmap draft` writes to and `jig roadmap edit` reads when it is given no file. Why: a draft put anywhere else would be missed there, and one inside a tree could be committed as a second roadmap. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### decisions

- I4 In `src/jig/`, only `decisions/numbers.py` calls `highest_in_history`, which finds the highest number a decision record or an idea ever had. Why: a number worked out from the files on disk alone could repeat a deleted record's or idea's, and a citation would then name two things. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### cites

- I5 In `src/jig/`, only `cites/cites.py` calls `cited_hash`, which gives the hash of a cited text. Why: `jig cites` compares that hash with the one a row holds, so one made another way would show a text as changed when it isn't. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### messages

- I6 In `src/jig/`, only `messages/inbox.py` calls `message_text` and `inbox_dir`, which make the text of a message `jig send` writes and find the inbox it goes in. Why: `jig inbox` and `jig watch` read that header in that folder, and would miss a message written another way. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### privacy

- I7 In `src/jig/`, only `privacy/search.py` calls `push_code` and `short_code`, which make the code that lets one refused push or release through. Why: the owner's yes covers that one alone, so the code has to come from exactly what it holds and where it goes. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.
```

If the owner drops I5, its entry and the `### cites` heading go, and so does `docs/cites.md`'s Invariants section, which only points to it. The other ids stay.

## Done when
- [ ] This, run at the repo's root, prints nothing: every text marked `-` above is gone from its page and every one marked `+` is there once. Before the fix it prints all of them. Source: The fix

```sh
python3 - <<'PY'
import re, pathlib
flat = lambda s: re.sub(r"\s+", " ", s)
spec = pathlib.Path(".jig/project/specs/bug-one-writer-claims.md").read_text()
for page, block in re.findall(r"^`(docs/\S+)`\n.*?```diff\n(.*?)```", spec, re.M | re.S):
    for sign, text in re.findall(r"^([-+]) (.*)$", block, re.M):
        if flat(pathlib.Path(page).read_text()).count(flat(text)) != (sign == "+"):
            print(page, sign, text)
PY
```

- [ ] `.jig/product/promises.md` holds the entries above word for word, or all but I5, as the owner rules. Source: Decisions
- [ ] The symptom is gone: for each changed sentence and promise, a search of `src/jig/`, `plugin/skills/`, `plugin/scripts/` and the rulesets by what is written (the path, the key, the git call) finds no writer the new text denies. Source: the symptom above
- [ ] For each promise, a planted call to its helper in another module makes `python3 scripts/build_jig.py --check` fail, naming the call; the plant is never committed. Source: Givens
- [ ] The fix's commit changes only the files under Touches, and `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes. Source: AGENTS.md

## Out of scope
- The code that goes round an owner's function: `worktree_refusals` builds the worktrees' path, and three functions build a finding's id. The job changes no function's text, and what each one writes is right today.
- The build check: it stays as it is, and the promises say what it holds.
- `docs/glossary.md`, Board and Family: "Only the hubnode edits them" and "nothing lists the members" are trunk's text, which this job didn't change.
- `/jig:survey`'s own description, which says "read-only": skill text.

## Touches
- `.jig/product/promises.md`
- `docs/base.md`, `docs/board.md`, `docs/registry.md`, `docs/family.md`, `docs/items.md`, `docs/systems.md`, `docs/pages.md`, `docs/roadmaps.md`, `docs/decisions.md`, `docs/reviews.md`, `docs/grants.md`, `docs/hooks.md`, `docs/jobs.md`, `docs/survey.md`, `docs/commands.md`, `docs/update.md`, `docs/privacy.md`
- `docs/cites.md`, only if the owner drops I5

## Alternatives considered
- Correct only the two sentences the review named — rejected because 33 claims on 17 pages are false in the same way, and the next review would find another — this reason is [seen]
- Change the code so each sentence is true — rejected because the job changes no function's text — this reason is [seen]
- Widen the build check until it holds each sentence — rejected because a search for a function's name can't see a path or a file written without it — this reason is [seen]
- Take the function names off the pages — rejected because the rule and the job's spec ask each page to name its fact's writer — this reason is [seen]
- Drop all seven promises and keep the check alone — rejected because the owner asked for them as promises, and six still say something true that the check holds — this reason is [seen]

## Decisions
- The owner, 2026-12-29, on the list: "approve the facts list, with the seven checked ones as promises". Every text above says less than its row on that list, so none is committed before the owner's yes to these words.
- Recommended: drop I5. Any module can get the same hash from `cite_read` and pass the check, so the promise protects nothing.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
