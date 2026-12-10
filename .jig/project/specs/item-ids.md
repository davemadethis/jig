# item-ids

Source: the owner, 2026-12-09, in jig's hubnode session, on where a family's staged docs and specs live once a metarepo holds the roadmap:
- "I prefer staging to para and keeping work there, it makes more sense for sure"
- "an id at creation that meta tracked instead of the name, so the name could change and it didn't matter if the doc moved from staged to specced as long as it's id was the same"
- "one template for staged and specced and just required that specs had all of it filled out when staged could be partial with fewer required lines if any"
- "a minimal set of shared frontmatter and sections they can all share, with a status of staged or specced and kinds including feature request, feedback report, decision record, roadmap change, etc, etc. resolving anything staged gets routed/handled by status and kind."
- "id form: I sugest something like `reponame-#####` where reponame is taken from jig config and ##### are monotonically incrementing integers starting from 0"
- "could a status, if thats what we call it, of staged or specced simply be derived from the folder it's in? They already move folders when they go from staged to specced, so that data is in the filepath, which seems more reliable honestly."
- "why dont we just update paras first and not change the meta until it's done?"
- "I suggest a split creates all new docs with new ids, maybe they can include a line about being split from the original id so that original id still is findable. a merge does the same, a new id for the merge that references the old ids as merged in."
- "meta just defines the order to help sort cross-repo dependencies. paras just need to know what's ready, that's the meta's job after move-in."
- On the hubnode's answers: "the decision's solution applies nicely to id's", "keep the prefix of where they were born if they move. to be clear everything that just moved from a para into a meta can get a para prefix", "agreed status comes from path with no status in the doc needed", "agreed on the hubnodes messaging and recording", "agreed on splits and merges", "agreed spec id's never travel beyond specs".
Source: a repo on jig, 2026-12-08 (staged as feedback-2026-12-08-move-in-drops-no-phase-and-holds.md), faults 1 and 3: "It appends none of the pararepo's No phase entries, and no scope has `holds`." and "resolving a held doc in the metarepo whose `target` is the pararepo refuses"
Scope: 1.0.0/release-0-20-1

## Intent
Every staged file and spec is one item with one id from the moment it lands on trunk to its end, and its folder is its state. The roadmap holds ids, never file names, so no entry is rewritten as work moves. In a family each item lives in the repo that builds it; the metarepo's roadmap orders the ids and is told only when an item ends.

## Done when
**Items and ids, in every repo.**
- [ ] One template, `plugin/templates/jig/process/templates/spec.md`, is every item's: a shared header (`id`, `kind`, `target`, `change`, `destination`, `source`, and `after`, `split-from`, `joined-from` when used), then the spec's sections. A staged item needs only the header and any body; an item in `.jig/project/specs/` needs every section the spec check needs today. No item carries `staged:` or `status:`: the hook refuses either, and `jig staging check` names them (smoke).
- [ ] An id is `<name>-<number>`, `<name>` the repo's `name` in `.jig/process/config.json` and the number zero-padded to five digits, never cut: the 100,000th is six digits. Off trunk (a worktree, a job's branch, a file staged but not yet committed) an item carries the placeholder `<name>-?<slug>`, its file name's stem (smoke).
- [ ] A number is given only on trunk, one past the highest that prefix ever had in trunk's history, as `jig merge` numbers records: by `jig merge` for each item a merge brings, by `jig roadmap hold` for a staged file it commits, and by `jig item id <file>…` for an item committed by hand. No number is given twice, even after its item is deleted (smoke: two jobs each adding an item, merged one after the other, get consecutive numbers; a number freed by a delete isn't reused).
- [ ] On trunk the hook refuses a commit that adds an item with a placeholder id (naming `jig item id`), gives two items one id, or changes an item's id (smoke, each).
- [ ] An item keeps its id through a rename, every edit, the move from `staging/` to `specs/`, and a forward to another repo. Resolving a story, request, report or staged spec `git mv`s the same file into `.jig/project/specs/` and fills its sections; no `(staged as <file>)` mark is written. Resolving a doc, decisions, roadmap change or pin-bump ends the item there: the page, record or roadmap it writes carries no id, and the resolving commit names it (smoke: a request resolved keeps its id in `specs/`; a decisions file resolved leaves no `id:` in the record).
- [ ] An item's state is where it is: *staged* in `.jig/project/staging/`, *specced* in `.jig/project/specs/` with no open job, *under way* while an open job's spec is it, *done* once a handoff note on trunk names its id (`Id:` in the note's header, written by `jig handoff` from the spec), *cancelled* once dropped. `jig roadmap` prints each (smoke).
- [ ] `jig item split <id> --into <file>…` and `jig item join <id>… --into <file>` write new items with `split-from: <id>` or `joined-from: <id>, <id>`, remove the old ones and, where the roadmap holds them, put the new ids in the old one's place and turn every wait on an old id into a wait on each new one, in one trunk commit on the owner's yes (smoke: a split's waits follow; the old id is still found in the new items' headers).

**The roadmap holds ids.**
- [ ] A scope's `holds` and No phase's entries are ids; `staged:<file>` and `spec:<name>` entries are gone, and an entry's ref is `<phase>/<scope>/<id>` or `No phase/<id>`. `jig roadmap hold` takes files or ids; resolve, rename and forward never rewrite an entry (smoke: resolving a held request leaves `.jig/project/roadmap.json` unchanged).
- [ ] A spec carries no `Scope:` line: the scope's `holds` is the one link. The hook's checks that a line and a hold agree, and the metarepo's reads of pararepo `Scope:` lines, are gone. A scope is taken only by what it holds (smoke: a spec with a `Scope:` line is refused, naming `jig roadmap hold`).
- [ ] With no `Scope:` line, jig answers what holds an item: `jig status` names each open job's scope, found by its spec's id in the roadmap the repo plans from (in a pararepo, the metarepo's trunk in its local checkout, so it answers offline), and `jig item show <id>` prints an item's repo, state and every scope or No phase list that holds it (smoke: in a pararepo, both name the metarepo scope holding a job's spec).

**In a family, work lives where it's built.**
- [ ] An item lives in the repo that builds it: the pararepo its holding product's `Repo:` names, else the metarepo. A pararepo's staged files, specs and notes stay in the pararepo; the metarepo's roadmap holds their ids. An idea the metarepo forwards to a pararepo keeps its `<meta>-` id: the prefix is where an item was born, and nothing reads it as an address (smoke).
- [ ] A pararepo holds its own item with `jig roadmap hold` in its trunk checkout: the item is numbered and committed on the pararepo's trunk, and the hold goes onto its open roadmap proposal in the metarepo, the route a pararepo's roadmap edit takes today (smoke).
- [ ] When a pararepo's item ends (done at `jig merge`, cancelled at a drop, split or joined), the command that ends it commits a message for the metarepo's hubnode, naming the id, its end, and the note, reason or new ids that show it, on the `jig/messages/<repo>` branch in the metarepo and pushes it, as node messages travel between machines. `jig inbox` in the metarepo lists it (smoke: a pararepo's merge puts a message in the metarepo's inbox).
- [ ] `jig roadmap record` in the metarepo's trunk checkout writes each unrecorded end into `.jig/project/roadmap.json`, staged, for the hubnode to commit on trunk, with no owner question: it records an end the owner's word already made. A split or join puts the new ids in place as `jig item split` does (smoke).
- [ ] In the metarepo, a wait on another repo's item is done only once its end is recorded, and goes once it is recorded cancelled. Staged, specced and under way are read live from that repo's trunk for `jig roadmap` and rig, print `unknown` when it can't be reached, and never change what is blocked or next (smoke: an unreachable pararepo blocks nothing a recorded end freed).
- [ ] The metarepo's own items, and every item of a stand-alone repo, take their end from their own trunk as above: nothing is recorded for them.
- [ ] On the metarepo's trunk the hook refuses a roadmap change that removes a held id whose item hasn't ended, naming it: a check on its own file, with no pararepo read (smoke).
- [ ] A pararepo's `jig next` and rig name its ready items from the metarepo's order and recorded ends.
- [ ] `jig move-in` leaves the pararepo's staged files and specs where they are and proposes its phases and scopes holding their ids, No phase entries included (smoke: a pararepo with held staged docs and No phase entries moves in, and after the proposal's merge the metarepo's roadmap holds their ids and its staging holds none of them).

**The update (STAMP 19).**
- [ ] `jig update --apply` in a stand-alone repo gives every tracked staged file and every spec on trunk an id, numbered in the order each first appeared in trunk's history, rewrites its header to the shared one (dropping `staged:`, `status:` and `Scope:`), rewrites every roadmap entry and every `after` ref to an entry to its id, and adds `Id:` to each handoff note that completes a spec the roadmap holds. An untracked staged file gets the placeholder (smoke: an old-layout repo with held docs, specs and notes updates; `jig roadmap` prints the same states before and after).
- [ ] In a family the pararepos update first. A pararepo's update takes each staged file the metarepo holds under the products it owns into its own staging, gives it and each of its own specs a `<para>-` id, and records in each header where it came from. The metarepo's update then reads each pararepo's trunk, rewrites each entry to its item's id, adds to each scope the ids of the pararepo specs whose `Scope:` line named it, and `git rm`s the files that moved. An entry it can't map (a pararepo not reachable or not yet updated) refuses the update, naming the pararepo to update first (smoke).

**Every part.**
- [ ] The rules in `plugin/templates/jig/process/rules/` (`rules-staging.md`, `rules-roadmap.md`, `rules-handoff.md`, `rules-pararepo.md`, `rules-metarepo.md`, `rules-inbox.md`, `rules-decisions.md`, `rules-release.md`, `rules-workflow.md`) state the above, and no rule, skill or doc describes `staged:` or `spec:` entries, `Scope:` lines, `status:` headers or `(staged as …)` marks as current (smoke: a grep of `plugin/` and `docs/` for each finds only the update's conversion code and its tests).
- [ ] `/jig:stage`, `/jig:drafter`, `/jig:hubnode`, `/jig:rig`, `/jig:fix` and `/jig:feedback` write and read items as above; the drafter numbers a hand-committed spec with `jig item id`, and the hubnode runs `jig roadmap record` after `jig inbox` in a metarepo.
- [ ] `docs/glossary.md` has `### Item` under Roadmap (a staged file or spec, one id from trunk to its end, its folder its state), and its Spec, Scope and Staging entries agree. `docs/records.md` (Roadmap, Staging), `docs/metarepos.md` (Editing the roadmap), `docs/jobs.md` and `docs/commands.md` describe the current version. `CHANGELOG.md` has Unreleased lines for each part, and `marketing/FEATURES.md` a row, written before the feature.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.
- [ ] By hand, the owner's: after the release, update a family's pararepos and then its metarepo; `jig roadmap` in the metarepo prints the same order as before, with every pararepo item's id, and the metarepo's staging holds no pararepo work.

## Out of scope
- The move-in report's second fault, `jig gate` on a job opened on a move-in branch: its own spec, `bug-gate-propose-branch`, in the same scope. Its first and third faults are this design's (Decisions).
- The staged `move-in-fixes.md` and `meta-para-shape.md`, held in 1.0.0/families: their work is theirs. `move-in-fixes.md`'s check that no other pararepo's spec uses a removed scope has nothing left to read once `Scope:` lines go; its resolving session sees that.
- Ids for product files (pages, records, ideas, workarounds): they keep their own numbers, and an item's id ends where one is written.

## Touches
- `plugin/templates/jig/jig.py`: items and ids (header, placeholder, numbering, `jig item id|show|split|join`), `status` (each job's scope), `staging check|resolve|drop`, `roadmap hold|unhold|record` and the roadmap's entries, refs and states, `handoff` (`Id:`), `merge` (numbering, the end message), `inbox`, `next` and rig, `move-in`, the hook, and the update's STAMP 19
- `plugin/templates/jig/process/rules/rules-staging.md`, `rules-roadmap.md`, `rules-handoff.md`, `rules-pararepo.md`, `rules-metarepo.md`, `rules-inbox.md`, `rules-decisions.md`, `rules-release.md`, `rules-workflow.md`
- `plugin/templates/jig/process/templates/spec.md`, `plugin/templates/jig/process/templates/retro.md`
- `plugin/skills/stage/SKILL.md`, `drafter`, `hubnode`, `rig`, `fix`, `feedback`
- `tests/smoke.sh`
- `docs/glossary.md`, `docs/records.md`, `docs/metarepos.md`, `docs/jobs.md`, `docs/commands.md`, `CHANGELOG.md`, `marketing/FEATURES.md`
- Systems: records (staging, roadmap), metarepos (move-in, the end messages), jobs (handoff, merge), hooks, commands

## Alternatives considered
- A metarepo entry naming a pararepo's spec (`spec:<repo>/<name>`), with resolve forwarding the doc and rewriting the entry — rejected because the rewrite still needs a commit in two repos at once, the seam this replaces — reason is [seen: rules-roadmap.md, Holds: resolve "rewrites the entry in place to `spec:<name>`, all in one commit"].
- Each product's roadmap back in its own repo — rejected because cross-product waits were hard to keep across several roadmaps, which is why families moved in — reason is [seen: the owner, 2026-12-09].
- The metarepo holding every spec — rejected because a spec goes with its job's branch in the repo that builds it — reason is [seen: rules-jobs.md and `jig gate`, which gate the spec on the job's branch].
- Random ids — rejected because the owner chose readable counters, and numbering on trunk, as records are numbered at the merge, removes the collisions a counter would have — reason is [seen: `number_placeholders` in `jig.py`].
- A pararepo writing its ends onto the metarepo's trunk itself — rejected because two writers on one trunk race, and the owner agreed the metarepo's hubnode records them — reason is [seen: the owner, 2026-12-09].
- The metarepo reading every end live from the pararepos — rejected because an unreachable pararepo would leave the order unknown — reason is [seen: the owner, 2026-12-09: "the meta can't organize work that has unknown or questionable states"].
- Recording every state in the metarepo, not only ends — rejected because staged, specced and under way change nothing that is blocked or next, and each write is a message between repos — reason is [seen: the owner, 2026-12-09: "not change the meta until it's done"].
- A `status:` header — rejected because it restates the folder and drifts from it — reason is [seen: the owner, 2026-12-09].
- Keeping `Scope:` lines beside ids — rejected because the line restates the hold, and in a pararepo names a scope in another repo that the metarepo's owner may move, a second link to keep in step across repos — reason is [seen: rules-roadmap.md, Specs take scopes: the hook keeps line and hold in agreement].

## Decisions
- Interpreted: "we'll increase to six digits later" needs no later work: the number is padded to five digits and never cut, so the id pattern takes five or more.
- Interpreted: the placeholder is `<name>-?<slug>`, as a record's is `?-<slug>`, so a citation of it (an `after:`, a `split-from:`) is rewritten when it is numbered.
- Interpreted: the commands are `jig item id`, `jig item split` and `jig item join`; join, since `jig merge` is the job merge.
- Interpreted: an item keeps the `kind` it was staged with once specced; its folder, not its kind, says it is a spec.
- Interpreted: a pararepo item is done at its job's merge on the pararepo's trunk, not at the pararepo's release.
- Interpreted: recording an end asks the owner nothing: the end was the owner's word in the pararepo (a merge, a drop, a split), and the record only carries it.
- Interpreted: "everything that just moved from a para into a meta can get a para prefix" means the update moves each staged file the metarepo holds under a pararepo's product back into that pararepo, numbered there.
- Ends are recorded only for items in another repo; an item on the repo's own trunk takes its end from there, as today, since nothing about it can be unreachable.
- The move-in report's first fault (move-in drops No phase entries and holds) and third (resolve can't forward a held doc back) end here: nothing moves into the metarepo, and an entry never follows a file.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
