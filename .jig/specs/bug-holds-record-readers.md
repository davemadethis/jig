# bug-holds-record-readers: roles-help-holds' reviews end blocking on roadmap paths the spec never named

Source: the hubnode, 2026-11-28, at job roles-help-holds' third strike: "three review rounds ended blocking". The rounds: review-work at c43a2dd (1 blocking), review-change c43a2dd..1db92c7 (1), 1db92c7..c7bdb67 (0), c7bdb67..70717e2 (2 blocking, 3 should-fix, 3 optional), as `.git/jig/notes/roles-help-holds-reviews.md` records them.

Bug-for: roles-help-holds

## Intent
The job's roadmap paths all work end to end on the new records. A touch naming a page of the
repo that commits is checked against that commit, so M can merge a pararepo's up move. A
placement rig offers is one `jig roadmap hold` takes. Every round-4 finding is closed or
answered by the owner, and each closure has a smoke case that runs the path to its last step.

## Why
- Q: Why did three of four reviews end blocking? A: Each blocker sat on a roadmap path whose last step the Done when didn't observe: a moved page's scopes (1, 2), M's merge and a taken placement (4).
- Q: Why wasn't it observed? A: The spec changed what a record is (items to entries, scopes as containers) and listed only the new commands. It never listed the old commands that read records.
- Q: Why didn't the rulings close it? A: Rulings 2 and 5 each named an outcome, not their path's last step. The smoke stops before that step, so the reviewers did the inventory, one path a round. Root.

## Givens
Line numbers are `plugin/templates/jig/jig.py` at HEAD 70717e2 unless named.

The rounds:
- [seen] Rounds 1 and 2's blockers were both in the follow-the-page path: a moved page's scope landing in the receiver, then the docs it held left behind in the sender. Round 3's should-fix was the same path's silent deletion. Ruling 2 removed that path (70717e2).
- [seen] Round 1 already pointed at the fork: should-fix 4 ("a lost route the owner never ruled on") and about 25 deleted smoke cases, "with features removed on the worker's Interpreted lines". The owner ruled on it three rounds later.
- [seen] The first roadmap-holds spec (c4c5b56) names no `jig move`, `move-in`, sweep, products rule or gate. Its Touches name only the new holds code. Each of those paths got its behaviour from an Interpreted line (spec :221-239) or a fix.
- [seen] Round 4's two blockers are the two rulings built in the last delta: fork 2 (touches re-pointed) and ruling 5 (rig's placement step).

Finding 1 (blocking), the pointer touch check:
- [seen] `dead_touches` (14569) checks a touch `<repo>/<path>` against `repo_files(repo_path(repo))` (14581). That is `ls-tree` of that repo's trunk (14590-14596), even when the repo is the one committing.
- [seen] Its sibling `Family.pages_of` (13216-13230) already has both guards: this repo reads HERE, the commit's index (13224-13225), and an owner out of reach reads None, not judged (13222-13223). `repo_files` was added in 70717e2 without either guard.
- [seen] The `move` smoke's up case (tests/smoke.sh:12155-12158) checks the proposal branch's `touches` and stops. No case merges that proposal in M. The sideways cases (:12160, :12171) stop the same way.
- [seen] The reviewer's probe adds that merge to the up case. I reran it through `jig queue` for `move` (probe at the scratchpad path round 4 names; output in the shared notes folder, `bug-holds-record-readers-probe.out`). Every case before it passes. Then "PROBE merge rc=1", with
  M's hook saying "Tamble alpha/lu1 touches M/docs/lu.md, which this commit leaves with no page",
  and "FAIL  probe: M merges L's lu proposal". The probe returns there, so the section's later
  cases didn't run in it.
- [seen] Code reading gives the reverse case too: a commit in M deleting a page that a self-pointer touch names passes, because trunk still has the page.

Finding 2 (blocking), the placement:
- [seen] `placements` (19378-19391) gives each waiting No phase entry the step "`jig roadmap hold <phase>/<scope> <entry>`". The rig skill offers it (plugin/skills/rig/SKILL.md:48-52).
- [seen] `roadmap_hold` (14134) refuses a staged doc held anywhere: "is held by No phase already: a staged doc has one place in the plan" (14170-14171).
- [seen] For a spec, the scope branch (14181-14189) adds the entry and leaves the No phase record, which is only touched when the holder is a list (14190-14195). The spec's `Scope:` line gets both holders (14202-14206).
- [seen] The rig skill's §3 has no block for a placement (from :99), and §4 has no action for one. §4 says "The roadmap itself is the owner's to edit: never change it here" (:170-171).
- [seen] The skill already hands one roadmap change to the hubnode: an unconfirmed wait's ruling, "rig changes no roadmap … the hubnode makes it as its skill's 'A roadmap change' says" (:162-168). The hubnode skill's "A roadmap change" already says to place planned work with `jig roadmap hold`, on the owner's yes (hubnode/SKILL.md:301-306).
- [seen] A wait names `<phase>/<scope>`, `<phase>`, or a No phase entry `<list>/<entry>` (`ref_problems`, 12733-12734). No ref names an entry a scope holds. Ruling 1a writes waits as `No phase/staged:<file>` (`item_ref`, 15754-15761).
- [seen] The rig smoke (tests/smoke.sh:10345) checks that the placement is listed, last. Nothing takes it.

Should-fix 3, the spec's text against the rulings (`.jig/specs/roles-help-holds.md` at HEAD):
- [seen] :113 "open while none is under way or done". The build reads a scope holding a waiting spec as taken (`holds_state`, 13432-13440), and so do the rules and the smoke.
- [seen] :216-218 "every 0.17 scope holds a staged doc of its own text" (fork 4 replaced it), :223 "drops each wait on an item" (1a), :230-233 "No phase entries are no step of rig's walk" (ruling 5), :238-239 "stages each `## Undefined` entry there, untracked" (3a).
- [seen] Done when :78-82 says every 0.17 No phase item becomes a staged doc. `holds_plan` gives an item a spec takes that spec alone, by fork 4's words: "you wouldn't turn an old scope into both a staged doc and a spec".

Should-fix 4, rig's order in the rules:
- [seen] `plugin/templates/jig/rules/rules-workflow.md:152` says "The order is fixed (kind, dependency, path)". `rig_state` sorts by `order` first (19357-19360, 19606), and its count paragraph (:152-156) names no placement. The rig smoke expects "4 things waiting", placements counted.

Should-fix 5, an unreachable checkout:
- [seen] `repo_files` runs `git` with `cwd=` the listed path (14593-14595). For a missing folder that raises FileNotFoundError: a traceback in the hook. `pages_of` returns None for an unreachable owner instead. Finding 1's cause covers this one too.

Optional 6 and 7, No phase entries that have a rig step of their own:
- [seen] `rig_state` orders an item No phase holds `(4, 0)` (19357), and `placements` lists it again `(5, n)` (19360). A ready spec No phase holds is offered "start it as a job?" (block 4) and asked where it goes.
- [seen] A staged file No phase holds is skipped before its kind is read (19339-19341), so a feedback report there never becomes a `feedback` item. Rig's "start `/jig:fix` on each new feedback item" never fires for it. Feedback's trigger is staged feedback (rules-workflow.md:53).

Optional 8, pointer-form touches at a move:
- [seen] `repoint_moved` (20386-20404) matches a touch with `same_page(t, page)` (20398), the bare page only. A touch `M/docs/x.md` in a pararepo's section of M's roadmap is not re-pointed when M moves `docs/x.md`.
- [seen] Once finding 1's fix checks a self-pointer against the index, that commit is refused instead of passing dangling. So fixing finding 1 without this one makes `jig merge` produce a commit its own hook refuses. The two go together.

Also:
- [seen] `move_step2`'s docstring (20727-20728) still says "a moved page's items follow by each plan's own route". The Done when says nothing describes roadmap items following a moved page.
- [seen] Round 3's optional O1 (help routes to `/jig:update` for "Approved in findings, held back" and pending pointer lines; plugin/skills/help/SKILL.md:25-28) is unchanged at HEAD. It had its round (rules-workflow.md:86-87).
- [assumed] No other path that reads or writes roadmap records is broken on entries. Four reviews read them, and the inventory below lists them. Only the move cases and the placement stop before their last step. This is a risk, not a fact: the full suite at the gate is where it is seen.

The paths that read or write roadmap records at HEAD, by command:
- the hook: `holds_rules`, `roadmap_rules`, `boundary_rules`/`dead_touches`, the shape check;
- `jig roadmap show`, `--json`, `--draft`, `--edit`, the label checks; `hold`/`unhold`;
- `jig staging resolve`/`drop` (`finish_held`);
- `jig update --apply` (`convert_holds`, `convert_roadmap`) and `--sweep`;
- `jig rig` (`rig_order`, `rig_next_step`, `placements`, `rig_state`);
- `jig move` steps 1 and 2 and `jig merge` (`repoint_moved`, `touches_follow_moves`);
- `jig move-in` (`moving_in`, `moved_in`);
- the gate's fold-in and the pages' checks (`roadmap_items`).

## Readers of a wait and a touch
Every command and function that reads or writes a roadmap wait (`after`/`needed_by`) or a
`touches`, at round 5, with how each treats the held-entry ref `<phase>/<scope>/<entry>` and the
pointer touch `<repo>/<path>`:

Waits:
- `roadmap_phases` (the parser): reads refs as strings; no form is special. Both pass through.
- `ref_problems` (the hook, `jig roadmap`): accepts a held-entry ref, its ring edge to the
  scope; refuses a scope's wait on its own held entry and a phase's on an entry its scopes hold
  (B1). A No phase entry ref `<list>/<entry>` is a scope of the list phase.
- `_roadmap_full` (states, blocked): a held-entry ref is done when that hold is done.
- `waits_of`: returns refs as written.
- `show_columns` (`jig roadmap show`): a held-entry ref is drawn one column past its scope (S2).
- `roadmap_step` (rig's walk): a held-entry ref walks to its scope (S2); a No phase entry ref
  goes no further.
- `rig_state` (`blocked_by`): passes the refs on; `waits_on` reads what isn't done.
- `unconfirmed` (cross-product waits): a held-entry ref is read as its scope's (S2).
- `roadmap_hold` (writes): placing a No phase entry rewrites `<list>/<entry>` to
  `<phase>/<scope>/<entry>`; a wait the holder or its phase has on it is dropped, the entry
  first in its holds (B1). `unhold` drops each wait on `<holder>/<entry>`, naming it, as
  `jig staging drop` takes a dropped doc's waits (round 6, O1).
- `finish_held` (resolve/drop, writes): a `<list>/<entry>` or `<phase>/<scope>/<entry>` ref
  follows a doc to its first spec, or goes when it drops (O4).
- `convert_holds`, `item_ref`, `holds_step_label` (`jig update`, writes): a 0.17 item's wait
  becomes `<list>/<entry>` (1a); no held-entry ref exists before the conversion.
- `mapped_sections`, `map_ref`, `moved_in` (`jig move-in`, writes): holds stay behind, so a
  held-entry ref maps to its scope and a No phase entry ref is dropped (S2).
- `record_line`, `waits_said`, `work_said` (md views, a doc's prose): print refs as written.
- `parse_roadmap`, `repeated_waits` (the 0.17 conversion's reader): the old md has neither form.

Touches:
- `touched`, `dead_touches`, `touch_files`, `touch_repo`, `files_at` (the hook): a pointer is
  `<member>/<path>`, a member of the family or this repo, never `docs` (S4); this repo reads the
  commit's index, a member its trunk, one out of reach not judged.
- `boundary_rules`' pararepo warning: reads through `touch_files` (S1).
- `stale_pointer_touches` (the hook at a merge adding a move line): asks for a touch still naming
  the page's old pointer, naming the touch it becomes (B3).
- `repoint_moved`, `touches_follow_moves`, `moved_page_road` (`jig move`, `jig merge`, writes):
  bare or this repo's pointer; at a merge in any section of this repo's own roadmap, in a
  proposal only the proposer's sections (B3).
- `retarget_touches` (`jig merge`, a rename in this repo): bare paths in this repo's sections,
  and this repo's pointer in any section, re-pointed in the merge commit (round 6, S1).
- `roadmap_items` (fold-in, reading-list): reads touches as this repo's pages; a pointer names
  no page here, so it is asked about nowhere.
- `rig_items`' next step (overlaps): a pointer meets no spec's Touches.
- `convert_holds`, `work_said`: an item's touches become its doc's prose.

## One layer up
- Sibling path: `Family.pages_of` is the one rule for which tree a touch is checked against. `dead_touches` uses it for bare touches. For pointer touches it added a second lookup, `repo_files`, without the rule's two guards. Findings 1 and 5 are that difference.
- Sibling path: `repoint_moved` and `dead_touches` both read a touch, and only `dead_touches` reads the pointer form. Optional 8 is that difference.
- Existing pattern: rig already hands a roadmap change to the hubnode's "A roadmap change", for an unconfirmed wait. A placement is the same shape: the hubnode's step, on the owner's yes, through `jig roadmap hold`.
- Existing pattern: the hold command already moves a spec's `Scope:` line with its holder. Moving a No phase entry into a scope is the same write, with the No phase record removed.
- Process: the drafter writes Done when items from the owner's words. Nothing in the drafter skill or the spec template asks which existing commands read a record the spec changes. Question 3 asks whether to add it.

## Correction
A correction, not a workaround. Each finding gets fixed where the code goes wrong, using the
pattern its sibling already has:
- Findings 1, 5 and 8: one lookup decides which files a touch is checked against. That is
  `pages_of`'s rule, keyed by repo: this repo reads the commit's index, an unreachable repo is
  not judged. `repo_files` goes. `repoint_moved` matches a touch naming the page bare or as
  `<this repo>/<page>`, in the sections the change may write: at `jig merge`, this repo's own
  roadmap, the pointer form in any section of it; in a proposal, the proposer's own sections
  only. The metarepo's hook asks for its own sections' stale pointer touches when it merges the
  proposal ("re-point its `touches` … in this commit"), and they are fixed in that merge commit
  (round 5, B3, the owner's option a).
- Finding 2: `jig roadmap hold <phase>/<scope> <entry>` on an entry No phase holds moves it
  there. It removes the No phase record, rewrites a held spec's `Scope:` line from `No phase`
  to the scope, and handles a wait naming the entry as question 1 says. Rig offers the
  placement, and the hubnode takes it as an unconfirmed wait's ruling is taken.
- Should-fixes 3 and 4, and the docstring: the text says what the rulings say.
- Optionals 6 and 7: question 2.

## Questions for the owner
1. [x] (answered: b) **A wait on a No phase entry when it is placed.** Ruling 1a keeps a 0.17 wait as
   `No phase/staged:<file>`. When that doc is placed in `alpha/screen`, the wait:
   (a) becomes `alpha/screen` and waits on the whole scope;
   (b) gets a new ref form, `alpha/screen/staged:<file>`, and keeps waiting on the entry alone;
   (c) holds the placement back: the hold is refused, naming each waiter, until the owner
   re-points it.
2. [x] (answered: c) **A No phase entry that rig already has a step for:** a ready spec (start it as a job) or, in
   the jig repo, a feedback report (`/jig:fix`). Today a spec is offered twice and a report not
   at all. It gets:
   (a) its own step only, with no placement question;
   (b) a placement question only, and a spec is offered to start once a scope holds it;
   (c) one block with both: start it (or fix it), place it in a scope, or leave it.
   A feedback report reaches `/jig:fix` in every option, because Feedback's trigger is staged
   feedback.
3. [x] (answered: a) **The process gap.** Should the drafter skill and the spec template's Touches comment get one
   line: "a spec that changes what a record is lists each command that reads or writes it, each
   with a Done when line"? (a) yes, in this job; (b) yes, as its own spec; (c) no.

## Done when
- [ ] **Finding 1:** the `move` smoke's up case merges `propose/L-move-docs-lu-md` into M, and the
  merge commit passes M's hook (rc 0). The two sideways cases merge their pointers proposals
  into M and pass too. The probe's failure ("touches M/docs/lu.md, which this commit leaves
  with no page") no longer happens.
- [ ] **Finding 1's reverse:** a commit in M deleting a page that a pointer touch naming M
  touches is refused, naming the scope and the page (smoke, `boundary` or `move`).
- [ ] **Finding 5:** with a family member's folder removed from disk, a roadmap commit with a
  pointer touch to it passes. Its touch is not judged, and there is no traceback (smoke).
- [ ] **Optional 8:** M moves a page that a pointer-form touch `M/<page>` names in a pararepo's
  section. `jig merge` re-points it (bare where the section's pages are the receiver's, else
  `<receiver>/<page>`), and the merge commit passes (smoke, `move`).
- [ ] **Finding 2:** in the rig smoke, `jig roadmap hold one/panel staged:offline.md` moves the
  No phase doc into the scope. `no_phase` no longer holds it, and the commit passes the hook.
  The next `jig rig` lists no placement for it and orders it as `one/panel`'s entry. A spec No
  phase holds, placed the same way, is held once and carries `Scope: one/panel`. A wait naming
  the entry does what question 1's answer says (smoke, `rig` or `holds`).
- [ ] **Finding 2, the skill:** rig's §3 has a block for a placement (the scope it plainly fits,
  recommended, or ask; "leave it in No phase" an option). §4 takes a yes as the hubnode's "A
  roadmap change": `jig roadmap hold`, the staged diff shown, committed on trunk. Rig itself
  still changes no roadmap. `placements`' `what` text names the same command.
- [ ] **Optionals 6 and 7:** rig does what question 2's answer says, and a feedback report No
  phase holds is a `feedback` item that rig starts `/jig:fix` on (smoke, `rig`).
- [ ] **Should-fix 3:** the hubnode corrects `.jig/specs/roles-help-holds.md` on trunk. :113 reads
  a scope with a waiting spec as taken. :216-218, :223, :230-233 and :238-239 say what fork 4,
  1a, ruling 5 and 3a say. The No phase done-when (:78-82) gives an item a spec takes that spec
  alone. The job syncs it in.
- [ ] **Should-fix 4:** `rules-workflow.md`'s rig paragraph gives the order as the holds have it
  (what a scope holds first, then staged docs held then loose, then No phase), then kind,
  dependency, path. Its count names each placement.
- [ ] `move_step2`'s docstring says nothing of items following a page, and a grep finds no
  "items follow" in `plugin/`, `docs/` or `README.md`.
- [x] Question 3's answer, if (a): the drafter skill and the spec template carry the line.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched sections (`move`,
  `rig`, `holds`, `boundary`) pass, output shown. The complete suite runs once, at the gate.

## Out of scope
- Round 3's optional O1 (help and standing update blocks): its round is spent. It gets a
  DEFERRED row at the handoff, as rules-workflow.md says.
- The rounds 1-3 findings whose code ruling 2 removed (the moved scope's landing, its docs,
  the snapshot drift, the carried doc's destination): nothing is left to fix.
- Re-reading every path in the inventory: four reviews read them, and the gate's full suite
  runs them. This spec fixes the two path classes whose last step no case ran.

## Touches
- `plugin/templates/jig/jig.py` (`dead_touches`, `repo_files`, `Family.pages_of`, `repoint_moved`,
  `roadmap_hold`, `placements`, `rig_state`, `move_step2`'s docstring)
- `plugin/skills/rig/SKILL.md`, `plugin/skills/hubnode/SKILL.md` (A roadmap change: placing a
  No phase entry)
- `plugin/templates/jig/rules/rules-workflow.md`, `rules-roadmap.md` (hold moves a No phase entry)
- `docs/commands.md` (`jig roadmap hold` on a No phase entry)
- `tests/smoke.sh`
- `.jig/specs/roles-help-holds.md` (the hubnode's, on trunk)
- on question 3 (a): `plugin/skills/drafter/SKILL.md`, `plugin/templates/jig/templates/spec.md`

## Alternatives considered
- Keep `repo_files` and add the two guards to it: rejected because `pages_of` already holds the rule, and two copies are how they came apart — [seen]
- Rig runs `jig roadmap hold` itself in §4: rejected because rig's Never forbids changing the roadmap, and the unconfirmed-wait ruling already sends such a change to the hubnode — [seen]
- Place an entry by `unhold` then `hold`: rejected because it leaves a 1a wait naming `No phase/<entry>` dangling, which the hook refuses, and a spec's `Scope:` line is rewritten twice — [seen, the reviewer's scenario and `ref_problems`]
- Fix finding 1 alone and leave optional 8: rejected because the fixed check then refuses the commit `jig merge` writes for an M move of a page a pointer-form touch names — [seen, by code reading of `repoint_moved` and the fixed check]
- A smoke case per inventory path: rejected because four reviews and the gate's suite cover them. Only the cases that stop before the hook's commit were blind — [assumed]

## Decisions
- The owner, 2026-11-28, on round 6's findings: "Yes, both", taking the hubnode's picks. S1:
  `retarget_touches` reads the pointer form at `jig merge`, as `touches_follow_moves` does. O1:
  `jig roadmap unhold` handles the waits naming the entry as `jig staging drop` does a held
  doc's: it drops each, naming it, since a drop takes the waits on the dropped doc away
  (`finish_held`). O2 to O5 get deferred.md rows at the handoff, each with its reason, the S1
  smoke that can pass vacuously (O3) among them: with one should-fix, the owner's cap allows
  one optional, O1.
- The owner, 2026-11-28, on round 5's findings, all seen: "Yes, send both", taking the hubnode's
  picks. B1, option a: placing an entry into a scope that waits on it drops that wait and puts
  the entry first in its holds, saying so, as for a phase's wait on an entry its scope holds;
  `ref_problems` refuses either written by hand. B2: a No phase spec stays in rig's overlap
  check and Build-after graph, not shown as a spec item. B3, option a: a move proposal re-points
  touches only in the proposer's sections; the metarepo's hook catches its own stale pointer
  touch at the merge, fixed in that merge commit. Should-fixes S1-S4 and optionals O1-O4 taken.
- The owner, 2026-11-28, on question 1: "option b then". The wait follows the entry as
  `<phase>/<scope>/staged:<file>` (or `…/spec:<name>`): `jig roadmap hold` rewrites every wait
  naming the No phase entry in the same change, and `ref_problems` accepts the ref. Its meaning
  is unchanged: "if x waited on the doc, but the doc is now on the roadmap, … x now can come
  after it on the roadmap since after the doc is done x's wait is done".
- The owner, 2026-11-28, on question 2: "never both, but either should be offered: start now
  (jig/fix) or place on roadmap (start later)" (c): one rig block for the entry, start now (the
  spec as a job, `/jig:fix` for a report) or place it on the roadmap to start later, in the scope
  it plainly fits (recommended), or ask; never offered twice, never only one of the two. A
  feedback report No phase holds is a `feedback` item.
- The owner, 2026-11-28, on question 3: "add it in this job, its part of implementing this job
  afterall" (a): the drafter skill and the spec template's Touches comment carry the line.
- The owner, 2026-11-28, on rig's placement: rig only suggests; on the owner's yes the hubnode
  runs `jig roadmap hold` as its skill's "A roadmap change" says.
- The owner has not objected to a No phase item a spec takes holding that spec alone (fork 4's
  reading).
- Interpreted: the No phase done-when follows fork 4. An item a spec takes holds that spec
  alone, because "you wouldn't turn an old scope into both a staged doc and a spec" covers a
  0.17 item as much as a scope. The hubnode's spec correction carries it to the owner.
- Interpreted: optional 8 goes with finding 1, so this pass fixes all three optionals, which is
  no more than the should-fixes.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
