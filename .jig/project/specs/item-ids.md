# item-ids: one id per item, work where it's built, and `jig gate` judging a `propose/` job's scratch merge as that branch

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
Source: a repo on jig, 2026-12-08 (staged as feedback-2026-12-08-move-in-drops-no-phase-and-holds.md): The rule gives two ways to merge `propose/<repo>-move-in`: "in a job opened on it (`jig open <job> --branch propose/<repo>-move-in`), or on its trunk on the owner's yes". The job route fails at the gate: "R5 the roadmap is the owner's: .jig/project/roadmap.json is edited on main only, or on a propose/ branch `jig propose` opened that isn't merged yet"
Scope: 1.0.0/release-0-20-1

## Intent
Every staged file and spec is one item with one id from the moment it lands on trunk to its end, and its folder is its state. The roadmap holds ids, never file names, so no entry is rewritten as work moves. In a family each item lives in the repo that builds it; the metarepo's roadmap orders the ids and is told only when an item ends. And `jig gate` gates a metarepo job opened on a pararepo's `propose/` branch that changes the roadmap, a move-in or a roadmap edit, with trunk moved past it: the gate's merge is judged as the job's branch, and R5 keeps refusing every other branch's roadmap change.

## Done when
From item-ids:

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

**The migration, by hand.**
- [ ] `jig update` installs this checker (STAMP 19) and converts no item, header, roadmap entry or note. Its dry run lists, under Repo files to review, each staged file and spec still in the old form (no number, a `staged:` or `status:` header, a spec's `Scope:` line), each roadmap entry or `after` ref that is a file name, and each held spec whose note has no `Id:`, each with its hand step, and says up to date only when none is left (smoke: an old-layout repo's dry run lists them; after the hand steps it lists none).

**Every part.**
- [ ] The rules in `plugin/templates/jig/process/rules/` (`rules-staging.md`, `rules-roadmap.md`, `rules-handoff.md`, `rules-pararepo.md`, `rules-metarepo.md`, `rules-inbox.md`, `rules-decisions.md`, `rules-release.md`, `rules-workflow.md`) state the above, and no rule, skill or doc describes `staged:` or `spec:` entries, `Scope:` lines, `status:` headers or `(staged as …)` marks as current (smoke: a grep of `plugin/` and `docs/` for each finds only the dry run's check and its tests).
- [ ] `/jig:stage`, `/jig:drafter`, `/jig:hubnode`, `/jig:rig`, `/jig:fix` and `/jig:feedback` write and read items as above; the drafter numbers a hand-committed spec with `jig item id`, and the hubnode runs `jig roadmap record` after `jig inbox` in a metarepo.
- [ ] `docs/glossary.md` has `### Item` under Roadmap (a staged file or spec, one id from trunk to its end, its folder its state), and its Spec, Scope and Staging entries agree. `docs/records.md` (Roadmap, Staging), `docs/metarepos.md` (Editing the roadmap), `docs/jobs.md` and `docs/commands.md` describe the current version. `CHANGELOG.md` has Unreleased lines for each part, and `marketing/FEATURES.md` a row, written before the feature.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.
- [ ] By hand, the owner's: after the release, migrate a family's pararepos and then its metarepo by the release notes' steps; `jig roadmap` in the metarepo prints the same order as before, with every pararepo item's id, and the metarepo's staging holds no pararepo work.

From bug-gate-propose-branch:
- [ ] (the fix fires) Smoke, in `movein`: before its `gated` stand-in, `jig gate mj` runs on M's job on `propose/pd-move-in`, with trunk one commit past the noted commit (the job's open). Afterwards `.git/jig/worktrees/gate-mj`'s HEAD is a merge whose second parent is main's tip: the hooks judged the scratch merge and passed it. The case fails with main's jig.py (8ec1baf): the gate exits non-zero and the checkout is gone.
- [ ] (the symptom gone) The same case: `jig gate mj` exits 0, prints the complete check to run in the scratch, and no line of its output contains `R5`. The job then merges as it does today.
- [ ] (the report's `[assumed]` given) Smoke, in `roadmap_edit`: the metarepo opens a job on pa's `propose/pa-roadmap-<date>` branch. The job is reviewed and handed off, and trunk moves past it. `jig gate` exits 0 with no `R5` line. The case fails with main's jig.py.
- [ ] (R5 still holds) Smoke, in `roadmap_edit`: two jobs' roadmap changes, committed with the hooks off, are each refused at `jig gate` with output naming R5. One is a job on an ordinary branch. The other is a job on a hand-made `propose/` branch with no `jig propose` opening.
- [ ] `plugin/templates/jig/process/rules/rules-roadmap.md` (Roadmap, R5) says the gate's scratch checkout of a job opened on such a `propose/` branch is judged as that branch, as R6 reads it. `docs/jobs.md`'s R5 line names the `propose/` exception beside `pin`.
- [ ] `CHANGELOG.md` has a Fixed line under `## Unreleased`: `jig gate` gates a metarepo job opened on a pararepo's `propose/` branch that changes the roadmap.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, and so do the smoke sections `movein`, `roadmap_edit`, `family`, `pararepo`, `pararepo_commands`, `entry_globs`, `metarepo`, `r6_takes` and `rules`.

The gate fix's case in `movein` (`jig gate mj` on `propose/pd-move-in`) sits in the section item-ids' `jig move-in` item rewrites: it runs on the rewritten move-in, whose proposal still changes the metarepo's roadmap.

## Out of scope
From item-ids:
- Conversion code for items in `jig update`: the migration is by hand (the owner, 2026-12-10).
- The staged `move-in-fixes.md` and `meta-para-shape.md`, held in 1.0.0/families: their work is theirs. `move-in-fixes.md`'s check that no other pararepo's spec uses a removed scope has nothing left to read once `Scope:` lines go; its resolving session sees that.
- Ids for product files (pages, records, ideas, workarounds): they keep their own numbers, and an item's id ends where one is written.

From bug-gate-propose-branch:
- The rule's trunk route. M5 already asks for a recorded review there, so `rules-roadmap.md`'s sentence stands as it is.
- The `gated` stand-ins on `propose/` jobs that change no roadmap (`pararepo_commands`, `entry_globs`). R5 never guards them, and they keep testing what they test.
- `docs/metarepos.md`. It says nothing about how a proposal's merge is judged, so it stays current.
- `marketing/FEATURES.md`. A fix adds no feature row.

## Touches
- `plugin/templates/jig/jig.py`: items and ids (header, placeholder, numbering, `jig item id|show|split|join`), `status` (each job's scope), `staging check|resolve|drop`, `roadmap hold|unhold|record` and the roadmap's entries, refs and states, `handoff` (`Id:`), `merge` (numbering, the end message), `inbox`, `next` and rig, `move-in`, the hook, and the update's dry-run check (STAMP 19); for the gate fix, `check_rules` (R5's roadmap exception, the glossary-owners line), `roadmap_rules` (its proposal checks), and the reading of a detached checkout's job shared with `job_of_change`
- `plugin/templates/jig/process/rules/rules-staging.md`, `rules-roadmap.md` (R5 included), `rules-handoff.md`, `rules-pararepo.md`, `rules-metarepo.md`, `rules-inbox.md`, `rules-decisions.md`, `rules-release.md`, `rules-workflow.md`
- `plugin/templates/jig/process/templates/spec.md`, `plugin/templates/jig/process/templates/retro.md`
- `plugin/skills/stage/SKILL.md`, `drafter`, `hubnode`, `rig`, `fix`, `feedback`
- `tests/smoke.sh`, the gate fix's cases in the `movein` and `roadmap_edit` sections
- `docs/glossary.md`, `docs/records.md`, `docs/metarepos.md`, `docs/jobs.md` (the R5 line included), `docs/commands.md`, `CHANGELOG.md`, `marketing/FEATURES.md`
- Systems: records (staging, roadmap), metarepos (move-in, the end messages), jobs (handoff, merge), hooks (R5's reading of the gate's scratch), commands

## Alternatives considered
From item-ids:
- A metarepo entry naming a pararepo's spec (`spec:<repo>/<name>`), with resolve forwarding the doc and rewriting the entry — rejected because the rewrite still needs a commit in two repos at once, the seam this replaces — reason is [seen: rules-roadmap.md, Holds: resolve "rewrites the entry in place to `spec:<name>`, all in one commit"].
- Each product's roadmap back in its own repo — rejected because cross-product waits were hard to keep across several roadmaps, which is why families moved in — reason is [seen: the owner, 2026-12-09].
- The metarepo holding every spec — rejected because a spec goes with its job's branch in the repo that builds it — reason is [seen: rules-jobs.md and `jig gate`, which gate the spec on the job's branch].
- Random ids — rejected because the owner chose readable counters, and numbering on trunk, as records are numbered at the merge, removes the collisions a counter would have — reason is [seen: `number_placeholders` in `jig.py`].
- A pararepo writing its ends onto the metarepo's trunk itself — rejected because two writers on one trunk race, and the owner agreed the metarepo's hubnode records them — reason is [seen: the owner, 2026-12-09].
- The metarepo reading every end live from the pararepos — rejected because an unreachable pararepo would leave the order unknown — reason is [seen: the owner, 2026-12-09: "the meta can't organize work that has unknown or questionable states"].
- Recording every state in the metarepo, not only ends — rejected because staged, specced and under way change nothing that is blocked or next, and each write is a message between repos — reason is [seen: the owner, 2026-12-09: "not change the meta until it's done"].
- A `status:` header — rejected because it restates the folder and drifts from it — reason is [seen: the owner, 2026-12-09].
- Keeping `Scope:` lines beside ids — rejected because the line restates the hold, and in a pararepo names a scope in another repo that the metarepo's owner may move, a second link to keep in step across repos — reason is [seen: rules-roadmap.md, Specs take scopes: the hook keeps line and hold in agreement].

From bug-gate-propose-branch:
- Drop the job route from the rules and leave the trunk merge — rejected because for a roadmap proposal a job on the `propose/` branch is the only job route, and a trunk merge skips the gate where a job's complete check runs — reason is [seen: rules-roadmap.md, Moving in refuses a job merging it from another branch; cmd_gate sets up the check].
- Check the scratch out on the job's branch instead of detached — rejected because git refuses a branch another worktree holds, and the job's worktree holds it. Any other name is a branch on no job (R2) — reason is [seen: the repro's `git worktree add`].
- Skip the hooks for the gate's scratch merge — rejected because R6 and P2 judge that merge on purpose ("the gate checks the merge a sync makes"), and skipping would drop them for every job — reason is [seen: cmd_gate's comment, R6 in check_rules, job_of_change].
- Have `cmd_gate` name the branch to the hook in an environment variable — rejected because the hooks judge by what git holds, as R6 and P2 read the scratch. A variable is a claim the hook can't check, and one any caller could set — reason is [assumed].
- Sync and hand off again right before every gate — rejected as the fix because it holds only while nothing lands on trunk between that handoff and the gate. It stays the stopgap until the fix lands — reason is [seen: the repro].

## Decisions
From item-ids:
- The migration is by hand, checked by `jig update`'s dry run. The owner, 2026-12-10: "do the migration by hand and only check after that the docs were in the right format rather than trying to write more migration code when half the goal of 1.0.0 is to lose the thousands of lines of old migration code that are costing us so many hours of rework"; and, on where the check lives: "strip the conversion; jig update's dry run lists what's left to convert by hand". The hand steps go in the 0.21.0 release notes, written at the release.
- Interpreted: "we'll increase to six digits later" needs no later work: the number is padded to five digits and never cut, so the id pattern takes five or more.
- Interpreted: the placeholder is `<name>-?<slug>`, as a record's is `?-<slug>`, so a citation of it (an `after:`, a `split-from:`) is rewritten when it is numbered.
- Interpreted: the commands are `jig item id`, `jig item split` and `jig item join`; join, since `jig merge` is the job merge.
- Interpreted: an item keeps the `kind` it was staged with once specced; its folder, not its kind, says it is a spec.
- Interpreted: a pararepo item is done at its job's merge on the pararepo's trunk, not at the pararepo's release.
- Interpreted: recording an end asks the owner nothing: the end was the owner's word in the pararepo (a merge, a drop, a split), and the record only carries it.
- Interpreted: "everything that just moved from a para into a meta can get a para prefix" means the hand migration moves each staged file the metarepo holds under a pararepo's product back into that pararepo, numbered there.
- Ends are recorded only for items in another repo; an item on the repo's own trunk takes its end from there, as today, since nothing about it can be unreachable.
- Interpreted: a spec on trunk with no header is an item with no id, refused as a placeholder (naming `jig item id`). The owner, 2026-12-09: "an id at creation that meta tracked instead of the name".
- Interpreted: a stubnode's branch spec is held by its placeholder in a scope the stubnode builds, and the scope's merge numbers it and rewrites the hold. The owner, 2026-12-09: "the decision's solution applies nicely to id's". The board's reserved numbers were rejected: a stubnode on another machine can't commit to trunk, so each spec it drafts would cost a node-message round trip to the hubnode for a reservation, where the merge numbers it for free. In a pararepo the placeholder hold stays out of the metarepo's roadmap (its holds travel on a roadmap proposal the merge can't rewrite): a stubnode-drafted spec there is held by its id once its scope's merge numbers it on the pararepo's trunk.
- Interpreted: the metarepo records another repo's end in its `.jig/project/roadmap.json` under `ended`, mapping each id to `{"end": "done"}`, `{"end": "cancelled"}`, or `{"end": "split" | "joined", "into": [<id>…]}`. Each counts as ended for the hook; a wait on a split or joined id follows to the new ids. The note, reason and new ids stay in the record commit's message. Rejected: a separate ends ledger (a new file for one map) and marking each hold in place (it breaks one id per entry).
- The move-in report's first fault (move-in drops No phase entries and holds) and third (resolve can't forward a held doc back) end here: nothing moves into the metarepo, and an entry never follows a file.

From bug-gate-propose-branch:
- Interpreted: the scratch is judged as the job's branch only where a rule asks whether the change is on a `propose/` branch. R1, R2 and the rest keep the empty name, since R2 would refuse the scratch as outside the job's worktree.
- Interpreted: the job is the one `job_of_change` finds, the branch tip, else the one branch whose first-parent line holds HEAD. With none, or more than one, there is no branch and R5 refuses as it does today.

Kept separate from cards-every-turn: the owner, 2026-12-09, put this work in its own scope to ship in 0.21.0 ahead of the rest of 1.0.0: "The specs to address problems 1-3 need to be done next and we need to release another jig before 1.0.0"
Kept separate from hubnode-guardrails: the owner, 2026-12-09, put this work in its own scope to ship in 0.21.0 ahead of the rest of 1.0.0: "The specs to address problems 1-3 need to be done next and we need to release another jig before 1.0.0"

## Investigation (from bug-gate-propose-branch)

### Why
1. Q: Why does `jig gate` refuse R5? A: It merges trunk into a detached checkout of the noted commit. The hooks judge that merge with no branch name, so R5's `propose/` exception can't apply.
2. Q: Why does the exception need a branch name? A: `check_rules` reads it from `git branch --show-current` alone. R6 and P2 already read a detached checkout off trunk as its job's commit. R5 doesn't. Root.
3. Q: Why did it ship? A: Every smoke case of a job on a `propose/` branch stands in for the gate with the `gated` helper, so `jig gate` never merged trunk into one.

### Givens
- [seen] The report's `jig_version` (`72ef03a5e345`) is not a `jig.py` blob in this repo's history. The report says 0.20.0. `git diff v0.20.0 HEAD -- plugin/templates/jig/jig.py plugin/templates/jig/process/rules/` is empty, so trunk (8ec1baf) runs 0.20.0's code. Not already fixed.
- [seen] `cmd_gate` runs `git worktree add --detach <scratch> <commit>`, then `merge_trunk`, which runs `git merge --no-edit <trunk>` there. When a hook refuses, it runs `git commit --no-edit` with `check=True`, and the gate dies with the hook's output.
- [seen] R5 in `check_rules`: `f in guarded and branch != trunk and not (f == ROADMAP and meta is not None and proposed_branch(branch, trunk))`, with `branch = git("branch", "--show-current")`. `proposed_branch` is false for any name not starting `propose/`, the empty name included.
- [seen] During the scratch merge, `base()` returns trunk: `AUTO_MERGE` in pre-merge-commit, and `MERGE_HEAD` (trunk) in pre-commit. So the changed paths are the branch's whole change against trunk, `.jig/project/roadmap.json` included.
- [seen] Two more readers ask the same question by the branch name alone. One is the glossary-owners line after R5 (`branch == trunk or proposed_branch(branch, trunk)`). The other is `roadmap_rules`' proposal checks (`proposed_branch(branch, trunk) and ROADMAP in paths`). In the scratch both are skipped, not refused.
- [seen] R6 in `check_rules` reads "a detached HEAD off trunk" as "the gate's scratch checkout of a job's commit", the job whose branch holds HEAD. `job_of_change` does the same for P2 ("the gate's scratch checkout is the job's commit, detached, with trunk merged into it").
- [seen] Reproduced in a throwaway metarepo M and pararepo pd, with `JIG_CONFIG`, `XDG_CONFIG_HOME` and `XDG_STATE_HOME` set on every jig and git command and hooks on. The steps: `jig move-in --product Delta --apply` in pd. In M, `jig open mj --branch propose/pd-move-in` committed on trunk, putting trunk one commit past the branch. In the job, `jig reviewed`, `jig handoff`, the note committed. Then `jig gate mj` exits 2, printing the report's R5 line twice: from pre-merge-commit, then from `git commit --no-edit`. The scratch checkout is removed.
- [seen] The report's `[assumed]` given, run in the same repos: after move-in step 2, pd's `jig roadmap --edit` adds scope `z` on `propose/pd-roadmap-<date>`. M opens job `mr` on it, the job is reviewed and handed off, and `jig gate mr` fails with the same R5 line, exit 2.
- [seen] The report's "the job can never be gated" doesn't hold. The note commits on the branch, where the exception applies. If the job runs `jig sync` and hands off again, with nothing new on trunk before the gate, `git merge` is a no-op, no hook runs, and `jig gate mj` exits 0. `jig checked`, `jig mark mj gated` and `jig merge mj` then land Delta alpha on M's trunk. So the gate fails whenever trunk holds a commit the noted commit lacks. `jig open`'s own trunk commit guarantees that unless the job syncs after it.
- [seen] The branch-named judgement of the same merge passes. `jig sync` in mj's worktree merged the same trunk into `propose/pd-move-in`: "merged main; nothing to resolve".
- [seen] The trunk route works. `git merge --no-ff propose/pd-roadmap-<date>` on M's trunk, with a review recorded on the branch, makes the merge, and M's roadmap holds `Delta alpha/z`.
- [assumed] From the report: M5 refuses that trunk merge without a recorded review. Not run, and the fix doesn't depend on it.
- [seen] `tests/smoke.sh`: the jobs on `propose/` branches in `pararepo_commands`, `entry_globs` and `movein` all reach `jig merge` through `gated`, "standing in for the gate, the complete check and `jig mark`".
- [seen] `rules-roadmap.md`, Moving in, gives the job route. It refuses "a job merging it from another branch" (R5). So for a roadmap proposal, a job opened on the `propose/` branch itself is the only job route. Edits merges every pararepo roadmap change "at the next sync the owner calls".
- [seen] `git worktree add <dir> <job's branch>` while the job's worktree holds it: "fatal: … is already used by worktree".

### One layer up
- The sibling merge, `jig sync` of trunk into the job's branch, is the same merge and passes. The one structural difference is the detached HEAD.
- `jig merge` on trunk passes: `branch == trunk`. The gate's scratch is the only checkout that merges a `propose/` branch's roadmap change while named neither trunk nor the branch.
- R6 and P2 already solved this shape. They find the job whose branch holds a detached HEAD off trunk (`job_of_change`, R6's loop) and judge the scratch as that job's. R5's `propose/` exception, the glossary-owners line and `roadmap_rules`' proposal checks never got that reading.
- Any `propose/` job that changes the roadmap meets this: a move-in, and every pararepo roadmap edit taken in as a job. A `propose/` job that changes only pages or the glossary isn't guarded by R5 and gates today.

### General?
Picture any metarepo whose pararepo has moved in. Every roadmap change the pararepo makes reaches the metarepo as a `propose/<repo>-roadmap-<date>` branch. The only job route for one is a job opened on that branch, and `jig open`'s own commit puts trunk past it. So a metarepo following the rules as written, with no mistakes, can't gate its first roadmap proposal. It works only by syncing and gating before anything else lands, or by leaving the job route. Fixing it is a general improvement, not one repo's stricter need.

### Correction
A correction. `check_rules` asks whether a change is on a `propose/` branch through one reading. That reading is the current branch, or for a detached HEAD off trunk, the branch of the one job `job_of_change` finds. R5's roadmap exception, the glossary-owners line and `roadmap_rules`' proposal checks all use it. The gate's scratch merge is then judged as `jig sync` judges the same merge into the same branch, which passes [seen]. Every other rule keeps the empty name: R2 would refuse the scratch as outside the job's worktree. This changes the reading that produced the refusal, so it is no workaround. Until it lands, the stopgap is the trunk merge, or `jig sync` and a new handoff right before the gate.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
