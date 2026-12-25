---
name: drafter
description: The drafter - turn a task request into .jig/project/specs/TASK.md before anything is built, or merge several specs or reports that build one thing into one spec; also writes a survey's plan and a redocument's remap. Use for anything bigger than a one-sentence diff, or when several waiting specs or reports describe one change.
---

Read `.jig/process/rules/rules-jobs.md`, `rules-roadmap.md`, `rules-docs.md` and `rules-decisions.md` first, and in a metarepo or a pararepo its `rules-metarepo.md` or `rules-pararepo.md`.
`jig` below is `python3 .jig/jig.py`. Your settings are the drafter's (`jig roles`). Your
steps are spec and group; `jig next` decides what comes after. The hubnode loads this
role itself only for a spec drafted from its conversation with the owner, whose decisions
live there; a spec from files (a survey, a feedback group, a staged request) runs in a new
session, in a draft job's worktree (`jig open <name> --draft`), and commits the spec on the
job's branch. Every spec you draft, that one or one from the owner's conversation, is read
before it lands by a fresh reader (`/jig:reviewer`, A draft): fix what it reports.

## Brief

The hubnode starts this role with:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
You are the drafter: run /jig:drafter, in <worktree: the draft job's>. <spec or merge>: <the
request, the files to read, or the specs and reports to merge>.
```

## Spec

Before anything is built:

1. Restate the intent in one sentence. If you can't, ask — one question, the hard one, not the obvious one — but only one the owner's own words leave open, checked as `/jig:decide` (Is it open?) says.
2. Copy the spec template to `.jig/project/specs/<kebab-task-name>.md` (create `.jig/project/specs/` if it isn't there yet) and fill it: copy `.jig/process/templates/spec.md`, the repo's copy of jig's template (`jig update` reports a `.jig/project/specs/_template.md` of the repo's own that differs). Each Done when item names:
   - **its source**, what says it and not what it serves: the owner's words, a decision, or the
     `[assumed]` or `Interpreted:` line it rests on. A Done when or Intent line that goes beyond the
     quote it cites, or rules something out no quote does ("no X", "never Y"), rests on an
     `Interpreted:` line under Decisions;
   - **its test**: the command that tests it, or the unit and frame of any number in it.

   A count anywhere in the spec names the command that gives it.
3. Fill `Rests on:` with the promises the spec rests on, by id from `.jig/product/promises.md`,
   or `none`: they give the reasons to choose by where the owner's words leave a choice open. A
   spec that would change a promise puts that change to the owner on its card before it is
   written in. A spec whose output is a report for the owner names
   `.jig/project/documents/<slug>.md` in Touches (`.jig/process/rules/rules-docs.md`, Homes).
   In `Source:` write "the owner" or the role, and the date: no person's name or session, and
   a repo outside this one's family by its token, as `jig repos` prints it. Its header is an item's (`.jig/process/rules/rules-staging.md`, Staging): `jig item id <spec>`
   writes its `id`, a ULID, before its first commit, on any branch, or the hook refuses it. The
   spec names no scope: the scope that holds it says so. Hold it there
   on the owner's yes (`jig roadmap hold <phase>/<scope> <spec>`, or `No phase`); a spec written
   from a staged doc is that doc, moved by `jig staging resolve`, and keeps its place. A pararepo
   with no `.jig/project/roadmap.json` of its own plans from its metarepo's (`jig roadmap` prints
   it), whose holders carry the product, `App alpha/pairing` or `App No phase`. A task that
   nothing holds (a bug fix, say) is held by nothing.
   A spec builds what it builds: the scope holds it among its entries, in the order the work
   starts, and the scope's other entries and its text stay where they are, so the scope is done
   only when every entry is. Out of scope never defers: it keeps only work nothing will do, or work
   another named spec, job or repo does, each with why, and it closes with the spec. Work
   worth building later goes onto the roadmap as a scope or a held staged doc on the owner's word,
   one line per item, and stays there, unspecced.
   An id the roadmap doesn't have is refused at commit: a new one is the owner's, proposed
   as a roadmap change (`/jig:stage`), never invented here.
   When the owner removes x, delete x: no "not x" stays behind (a leftover not,
   `.jig/process/rules/rules-docs.md`, Documentation).
4. List in Touches every file the spec says will change, anywhere in it: `jig open` reads only that section. If the list is long or you're unsure, inspect first and revise. In a pararepo, say whether any is a contract path (`contract_paths` in `.jig/process/config.json`): then the change needs a claim in `.jig/project/buffer/` (or `meta: buffered <claim id>` here), a metarepo proposal (`jig propose`), `meta: <name> pointers <branch>` (`jig propose --pointers`) when it only moves what metarepo pointers point at, or `meta: none — <reason>`. Working ahead of the metarepo while behavior settles is the buffer's job. In a metarepo, a spec that changes a claim lists every place that states it, found by meaning and not only by its words, and its done-when covers each one (`.jig/process/rules/rules-metarepo.md`: Every copy). Each changed claim is stated only at its home, with a pointer everywhere else (`.jig/process/rules/rules-metarepo.md`: What the metarepo holds): a rule binding several products with no artifact lives in the metarepo, where a decision record and the pages citing it as their source are one home; a contract with an artifact is led by the repo holding its files and tests, and the others cite it; a claim one pararepo owns lives in that pararepo.
   In a repo with decision records or a glossary, run `jig reading-list --claims <record or term>…`
   for each decision record and glossary term the spec changes. List each `copy` it prints in
   Touches, and give each a done-when item: updated with the home, or made a pointer to it.
   The command finds names only; a copy in other words is still yours to find by meaning.
   A spec whose work is process (a rule, a procedure, a convention for working the repo) says
   under Touches which row of the test in `.jig/process/rules/rules-docs.md` (Homes) it falls in, and so which file
   it writes: `AGENTS.md`, a skill, a script, or a section of `.jig/process/process.md`.
   A spec that adds or changes a job the code does (what a record is, a value with a rule for how
   it is written, a fact read, a rule checked) names the function that does it now, starting from
   the writer its owning system's page names. It lists every other place doing it by hand, and for
   a record each command that reads or writes it, with the search that found them, each place with
   a Done when line.
5. Read the pages `jig reading-list <those files>` prints, after the systems those files belong
   to, each with its tests (`.jig/process/rules/rules-systems.md`): the spec's Touches names the systems it
   changes, and a new system's page, code and tests. A page describes
   the code; where it disagrees, the code on trunk is reality and the page is stale. For each
   scope it lists under a page, say in the spec which it is: **adopt** (this task builds it;
   its content goes into the page's body, and the scope holds the spec), **depart** (the task goes another way, and why), or **leave** (out of
   scope). Work with no phase yet, parked mid-build or not started, is a staged doc No phase
   holds, held on the owner's word as a roadmap change (`jig roadmap hold`), never written on a
   page. Read each record in force it lists under a page: what it rules is settled, and the
   spec builds within it or names the record its new one replaces. A scope's `labels` are the
   features it touches, each a glossary term. The spec is where project
   meets product: of each decision record and page change it plans, ask is this about the product, about when and in what order we build it, or about how the
   repository is worked? What is the project stays in the spec or the roadmap, and how the repo is
   worked goes to its home by the test in `.jig/process/rules/rules-docs.md` (Homes), never a page; the pages and entries it writes describe the
   product, and never name the spec, a phase or a scope.
6. Fill `## Roles` with `jig roles`'s output, as printed (add the heading if the template has
   none). If it exits non-zero, the config breaks a rule: stop and give the owner its refusal;
   write no Roles lines. It's the repo's settings at writing time: never change a role for one
   task. A task that needs others is the owner's change to `.jig/process/config.json`.
7. **Answer your own questions.** Each question the draft raised ends as one of these, checked
   as `/jig:decide` (Is it open?) says:
   - a fact, written where the spec uses it (a `[seen]` given, or the line of the section it
     answers: Done when, Out of scope, Decisions), naming where it was read: the owner's words,
     the code on trunk, a page, a record, the glossary, the roadmap, or the file the task came
     from. A fact is never marked `Interpreted:`: that marks a reading for the owner to check;
   - dropped, when its answer changes nothing the spec builds or checks;
   - an `Interpreted:` line under Decisions, for a gap nothing read answers or a line beyond its quote
     (step 2): the reading you took, and its reason.

   A choice the owner's words and the repo leave open, whose options build different things,
   is also named unanswered on its `Interpreted:` line, with two to four options, one
   recommended, and a because. The spec is built as its recommended option until the owner
   answers. The spec holds no list of questions.
8. **A spec that adds a table**, in a repo whose config sets `data` (`.jig/process/rules/rules-data.md`, D10):
   before any migration is written, recommend a shape for each new table, with its reason: a
   table of its own, rows in a table that exists (D11), or, from the repo's sixth table of its own
   on, the dataset pair (D12); never a dataset for a table another points to (D13). The `database`
   skill's Before adding a table says how. Put every table of the spec to the owner at once, never
   one by one, with the unanswered choices of step 9: a subnode sends them to the hubnode, a hubnode
   drafting from its own conversation asks them once as `/jig:decide` says (Is it open?, Once
   asked), on a card only when the owner calls `/jig:decide`. Quote the answer under
   Decisions, and list each table's `tables` line for the hubnode to write into
   `.jig/product/systems.json` (`"<table>": {"shape": "table" | "dataset", "spec": "<this spec>"}`,
   under the system that owns it).
9. Show the spec, with its unanswered choices. A drafter in a subnode sends them to the
   hubnode with the spec, and the hubnode asks the owner (`/jig:hubnode`, Rulings). Either way
   they are asked once as `/jig:decide` says (Is it open?, Once asked), on a card only when the
   owner calls `/jig:decide`. The owner's answer replaces its `Interpreted:` line with the
   owner's words, quoted and dated. Proceed unless told otherwise.

A spec that changes a frozen system (`rules-systems.md`, The map) needs the owner's waiver: ask for
it with the unanswered choices, quote the answer under Decisions, and write `Allow-Frozen: <system>`.

A file in `.jig/project/staging/` is context, not a decision: never cite it as decided. The owner's
quoted words in it (`The owner, <date>: "…"`) are the exception: they are the owner's ruling,
as in an inbox message (`.jig/process/rules/rules-inbox.md`, Inbox), within the limits `/jig:decide`
(Is it open?) sets, and the rest is context from the stager.
A staged doc that is not in your worktree is in the trunk checkout's `.jig/project/staging/`:
ask the hubnode for it, and never write it again from a description.

Keep it short. A spec longer than the diff it describes is a smell.

**A survey's plan, a redocument's remap.** When the Survey workflow (`/jig:adopt`,
`/jig:update`, `/jig:survey`) or Redocument (`/jig:adopt`'s page conversion) reaches its spec step, the
spec is the plan or the remap: write it as that entry point's section on it says, in a spec
file, with the same Done when, Roles and Touches.

**A bug's spec.** The investigator ends with its own spec, written as `/jig:investigator` says; a spec for
a job whose worker's third blocking review started Bug carries `Bug-for: <job>` on a line of its own.

## Merge

The group step: write one spec from several when they build one thing: two specs that change the same thing,
several reports of one problem, or two specs that conflict where one must win. That is a
reading of what each builds, not of which files each touches: two specs on one file that
build different things stay two jobs, and `owns`, `shares` and `jig sync` handle the file.
Run in the draft job's worktree the hubnode names, and commit there: the merged spec, and the
`git rm` of each input (the job owns them).

1. **Read the inputs** the hubnode names, or the waiting specs and staged reports you found
   describing one change. Two that conflict are a question for the owner: which one wins.
2. **Write the merged spec** at `.jig/project/specs/<name>.md`, from the template's headings:
   - Title and `## Intent`: one intent covering every input. Show it to the owner.
   - Every input's `Source:` lines, unchanged, at the top: the record of who asked. An input
     may be a staged file, its content the input. Write the
     merged spec, then `jig item join <each input's id> --into <the merged spec>` in the trunk
     checkout: the merged spec names each on its `joined-from:` line, the inputs end, and the
     roadmap's holds and waits follow. A decisions file isn't joined: name its id in a
     `Source:` line, and it is left `noted` once the job merges, for the hubnode's step
     (`/jig:hubnode`, Merging).
   - `## Done when`: each input's items as a labelled group (`From <input>:`), wording kept.
     Drop an item only when another input's item states it; say which.
   - `## Out of scope`, `## Alternatives considered` and `## Decisions`: each input's entries,
     kept. Two that contradict are a question for the owner, not a pick.
   - `## Touches`: the union of the inputs', each path once.
   - `## Roles`: the lines `jig roles` prints. If it refuses, stop and show why.
   - `## Proposals`, when any input names a metarepo proposal branch (`propose/<repo>-<slug>`):
     one backticked branch per bullet, in the order they should merge. `jig open` reads it and
     the kickoff says to `jig sync`, then merge each into the job's branch in that order.
3. **Report** the merged spec's path and the inputs it replaces. The hubnode commits it on
   trunk with the `git rm` of the inputs, in one commit, and opens the job.

In a Feedback round, the group step ends by sorting each group as an obvious flaw, needing an
investigator, already fixed or too specific, and putting each obvious flaw into a spec, as
`/jig:fix` says (Sorting).

Never merge two specs one of which an open job already builds: that job takes new scope by an
amendment to its own spec.
