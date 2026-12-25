---
id: 01MA2XCK0DSSHM7DT7E35NWMEZ
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-one-judge.md
source: /jig:fix, group G8 (one rule, one judge), 2026-12-17, from four reports by repos on jig
joined-from: 01MA2XHYDK9DQVWZBNG6QEAEES, 01MA26XHW43M5NCS4WZERD4KRH
---
# bug-one-judge: each rule jig judges in two places is one function, so what one command makes the next takes

Source: a repo on jig, 2026-12-17, on 0.22.0: a pararepo's hook reports "the push of jig/messages/<repo> to <meta>'s origin failed" after every commit that ends an item; a pararepo's end messages never reach the metarepo's remote, and trunk's unpushed history refuses a push that doesn't send trunk, for a commit the hook took.
Source: a repo on jig, 2026-12-17, on 0.22.0: "`jig roadmap --draft` in a pararepo wrote a draft missing 3 No phase entries and 21 held items", and "`jig roadmap --edit` refuses a draft that removes an entry or a hold the roadmap has, unless the removal is the edit's point. It names each one, so a silent drop can't reach the commit."
Source: a repo on jig, 2026-12-15, on 0.21.0: "`staging resolve` removes a decisions file it could not read, and says "records confirmed"", and "`jig merge` deleted a spec whose job was handed off `--partial`".
Source: jig's hubnode, 2026-12-25, merging a job in this repo: `jig merge` stopped with "0005-member-schema-is-heads.md replaces itself". The owner, told the fix would join this spec: "settled".

## Why
1. Why did each symptom happen? Two commands judge the same thing with separate code, and the copies drifted: one takes what the other refuses.
2. Why separate code? Each rule was written where it was first needed, and its second site copied it ("Keep in step", `meta_problems`) instead of calling it.
3. Why did tests miss it? Each copy is tested alone; no test runs the producing command and then the judging one on its output.

## Givens
Five pairs, each [seen] in `plugin/templates/jig/jig.py` at 9ee79a1b (v0.22.0, blob 43ba06efd0a0):
- [seen] **Message branches.** `send_ends` writes a pararepo's ends on `jig/messages/<repo>` in the metarepo's checkout and pushes from there. `node_push_refusals` in that clone refuses every `jig/messages/` branch but its own node's, so a pararepo's branch is refused. A pararepo is no node.
- [seen] `send_ends` drops git's stderr and names `git -C <meta> push <remote> <branch>` as the route, which the same hook refuses.
- [seen] The reporter reproduced both faults in throwaway copies with a bare remote, and a fresh clone recorded four ends once both were lifted.
- [seen] **M4, two copies.** The commit hook's M4 (`meta_rules`) reads `changed_paths(trunk, staged)`, which leaves deletions out (`--diff-filter=ACMRT`); `meta_problems` (push and release) reads `git diff --name-only`, which lists them. A trunk commit that only deletes superseded records passes the first and is refused by the second. Its message blames "a fast-forward, or a commit made with the hooks off", neither true.
- [seen] `jig update` lists each superseded record still on disk: "superseded by …: remove it; git keeps it" (`jig.py` ~21923). In a metarepo the owner does that on trunk.
- [seen] **The push judges what it doesn't send.** In pre-push, `for rev in pushed or ([""] if meta else [])` judges local trunk's whole history when the push sends no trunk ref, a message branch included. Since 8dfc477c the fallback kept "every push judges trunk" from before the push named its refs; a tag push (a hand-made tag skips the release) is the case it still has to cover.
- [seen] **A spec's state.** `completing_notes` takes a spec as complete when any landed note for it isn't partial, whatever came later. In a throwaway repo, a spec with a full note dated 2026-12-14 and a `Partial: yes` note dated 2026-12-15 is in both `completing_notes` and `partial_specs`; `finished_specs` reads only the first, so `jig merge` closes it. The reporter's cause, tagged [assumed] there, is now seen.
- [seen] Six readers filter notes with their own `landed and not partial` (`completing_notes`, `job_note`, `send_ends` twice, carried-item ends, entry states), and rig subtracts `complete_specs` from `partial_specs`: each decides "done" its own way.
- [seen] **A staged decisions file's records.** In `cmd_staging_resolve`, `change: new` refuses a file that parses no `# ?. <title>` record ("holds no decision records"); `change: update` checks only that each parsed title exists, so with none parsed it prints "records confirmed" and deletes the file.
- [seen] **A roadmap edit's changes.** In a pararepo planning from the metarepo's roadmap, `roadmap_edit` lists what the edit adds, changes and removes (`roadmap_changes`). In a repo planning from its own roadmap it writes and prints only "wrote .jig/project/roadmap.json", so a removal is not named.
- [seen] The roadmap report's drop does not reproduce. In a clone of the reporting repo at its commit (0.22.0, `kind: para`, its own `roadmap.json`), `Family` is "own", so `roadmap_base` is trunk's roadmap, not the metarepo's. `--draft` wrote a file byte-identical to trunk's `roadmap.json` (59 file refs, 24 No phase entries). `--edit` of that draft unchanged refused every `staged:` entry ("an entry is an item's id, a ULID") and wrote nothing. So a draft reaching `--edit` without those refusals had lost the entries before it, in the reporter's substitution step. The reporting repo's next commit holds the conversion done from `git show HEAD:` instead.
- [seen] **A record's next number.** `highest_in_history` reads `git log --name-only`, which lists no file a merge commit creates, and a merge is where a record gets its number. When a merge deletes the newest record, the number is judged free and given again, and M2 then refuses the new record as replacing itself. With `--diff-merges=first-parent` the same log lists every numbered record.
- [assumed] Two machines that both send ends for one pararepo (a stubnode's clone, say) write diverging `jig/messages/<repo>` branches, and the second push is not a fast-forward. Not run; the Done when below tests it.

## One layer up
- Sibling: `jig send` pushes a node's message branch from that node's own clone, and the node rule fits it. An end is the only message written in a clone that isn't its writer's.
- The same shape, solved once: `bug-mark-gated-board`, `bug-share-owned-path`, `bug-foldin-unticked` and `bug-wrapped-invariants` each mend one pair of this class and are waiting. The 2026-12-14 superseded-records fix (1893a777) taught M2 and `jig update` one rule, but not M4's second copy: its residue is fault 2 here.
- The existing pattern this follows: `Family` ("every roadmap reader takes it, so no site reads the roadmap its own way") and `roadmap_home` ("the one test of it").

## Correction
A correction. Each rule below becomes one function that both the producing command and every judge call:
- **Who writes a message branch**: one function, used by `send_ends` to name the branch and by the pre-push hook to judge it. A node's branch is pushed only from that node's clone; a pararepo's end branch from any clone of its metarepo, fast-forward only.
- **What may land on a metarepo's trunk outside a merge (M4)**: one function, judging one change from its old tree to its new one, deletions counted. The commit hook calls it on the index against HEAD; the push and the release call it on each first-parent commit against its parent. Its keeps are listed once: jig's bookkeeping, the old roadmap view, the layout renames, the single log's conversion, and a decision record whose status names a successor the tree holds.
- **What a push is judged on**: the refs it sends. Trunk's ref is judged by its history to the commit sent, and a tag by the tag check and the history to its commit. A push sending neither is not judged by trunk.
- **A spec's state**: one reader, the newest landed note naming the spec (by `Date:`, then path) and whether it is partial. Every reader of done or in flight takes it.
- **A staged decisions file's records**: one reader that refuses a file parsing no record, and lines before its first, for `new` and `update` alike, before either path runs.
- **What a roadmap edit changes**: `roadmap_changes` is printed by every `--edit`, whatever roadmap it writes.
- **The highest number ever given**: `highest_in_history` reads merge commits too (`--diff-merges=first-parent`), so the number `jig merge` gives is one M2 takes.

## Intent
What one jig command writes, the next command that judges it takes, because both ask the same function. A refusal's suggested route is a command that passes.

## Done when
Each line is a smoke test unless it says otherwise. Each runs the producing command and then the judging one.
- [ ] A metarepo with a bare remote and a pararepo, hooks installed: a pararepo trunk commit that ends a held item prints no "failed", and `git ls-remote` on the remote lists `jig/messages/<pararepo>`. A fresh clone of the remote runs `jig roadmap record` and records the end. That is the first report's symptom, gone.
- [ ] In the metarepo's hubnode clone, a push of `main:jig/messages/<a stubnode>` is still refused, and so is a push of the hubnode's branch from a stubnode's clone.
- [ ] From a stubnode's clone of the metarepo, a pararepo's end branch pushes when it is a fast-forward and is refused when it isn't.
- [ ] When the remote's `jig/messages/<pararepo>` is ahead of the local one, `send_ends` writes its message on top of the remote's tip, and the push passes.
- [ ] When an end's push fails, the pararepo's line carries git's reason, and the command it names passes once that reason is gone.
- [ ] `stubnodes` in the config refuses a name that is one of the metarepo's pararepos' (`node_board_rules`).
- [ ] On a metarepo's trunk, a commit that only deletes records whose status names a successor the tree holds passes the commit hook, a push of trunk and `jig release`. That is the first report's §2 symptom, gone.
- [ ] Deleting a record in force straight on a metarepo's trunk is refused by the commit hook, the push and the release, each naming M4.
- [ ] A push of a message branch from a metarepo whose trunk holds an unreviewed commit isn't refused for that commit; a push of trunk is; so is a push of a tag made by hand.
- [ ] `meta_problems`' refusal no longer says "a fast-forward, or a commit made with the hooks off" for a commit the hook would take today; it names M4 and what the commit changed.
- [ ] A job handed off in full and then `--partial` for the same spec: `jig merge` keeps the spec, and rig and `jig next` show it in flight. That is the third report's §2 symptom, gone.
- [ ] A spec whose newest note is a full one, after a partial: `jig merge` closes it, as today.
- [ ] `jig staging resolve` on a `kind: decisions`, `change: update` file whose records are headed `### …`: exits non-zero, names the heading it expects (`# ?. <title>`), and leaves the file in place. That is the third report's §1 symptom, gone. The same file with `change: new` gives the same refusal.
- [ ] In a repo planning from its own roadmap, `jig roadmap --edit` of a draft that drops a No phase entry and a scope's hold writes the roadmap and prints `removed <id>` for each; `--draft` then `--edit` with no change prints no change and leaves `roadmap.json` byte-identical, file refs and ULIDs alike. The second report's drop does not reproduce (Givens); this names any removal before the commit, which is the report's own second Done when.
- [ ] In a repo whose newest decision record got its number in a merge, `jig merge` of a job whose record replaces it gives the next number, not the same one, and the merge commits. An idea's number behaves the same.
- [ ] `grep -n "landed and not n.partial" plugin/templates/jig/jig.py` finds only the one spec-state reader; the M4 keeps appear once in `jig.py`.
- [ ] `docs/` pages and `rules-metarepo.md`'s M4 row describe M4 with deletions counted and the superseded-record keep; `rules-roadmap.md` § Ends and `rules-inbox.md` say which clones push an end branch.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections (`pararepo`, `pararepo_commands`, `metarepo`, `stubnode`, `merge_after_sync`, `staging`, `roadmap_edit`) pass while building.

## Out of scope
- `jig privacy` rewriting job branches (the fourth report): already fixed. 5c83dc1c (privacy-tokens, v0.22.0) removed the rewrite and its open-job refusal. `privacy history` reads every branch and tag, and the commit hook refuses the owner's other identity before a job commit is made. The hubnode drops that report.
- The four waiting `bug-*` specs (`bug-mark-gated-board`, `bug-wrapped-invariants`, `bug-share-owned-path`, `bug-foldin-unticked`): instances of this class, built as written.
- Doc-edit-regate's §2 and §4 (handoff, gate and merge each check a different pair of commits): `handoff-review-flow` and `check-records` carry them.
- A sweep of every rule coded twice across jig: `one-way` (staged, 1.0.0 build) owns it. This spec's pairs go there as candidates (Decisions).

## Touches
- `plugin/templates/jig/jig.py`: `node_push_refusals`, `send_ends`, `end_branch`, `node_board_rules`, the pre-push branch of the hook runner, `meta_rules` (M4), `meta_problems`, `changed_paths` callers for M4, `completing_notes`, `partial_specs`, `complete_specs`, `finished_specs`, `job_note`, `scope_takers`, rig's in-flight carriers, `entry_states`, `cmd_staging_resolve` (decisions), `roadmap_edit`, `highest_in_history`
- `plugin/templates/jig/process/rules/rules-metarepo.md` (M4 row), `rules-roadmap.md` (§ Ends), `rules-inbox.md`
- `docs/` pages naming M4, end messages, merge's close and `roadmap --edit`, as `jig reading-list` names them
- `tests/smoke.sh`: the sections above

## Alternatives considered
- Patch each pair where it broke (the reporters' trials: limit the node rule, keep `[""]` for tags, mirror the deletion in `meta_problems`) — rejected because the copies stay two and drift again, as superseded-records' fix drifted into fault 2 — this reason is [seen].
- `send_ends` pushes with the hook skipped — rejected because the privacy search runs in that hook — this reason is [seen].
- Give ends their own namespace (`jig/ends/<repo>`), so the node rule needs no exception — rejected because every metarepo's existing `jig/messages/<repo>` branches and `take_ends`' fetch pattern would move, a format change for a rule one function settles — this reason is [seen].
- Refuse a superseded record's deletion on a metarepo's trunk, so it goes through a job — rejected because `jig update` tells the owner to remove them on trunk, and trunks that already did would stay unpushable — this reason is [seen].
- `--edit` refuses a draft that removes an entry unless told the removal is meant — rejected because removing an entry is an edit's ordinary point, and the owner already approves the edit as printed; naming each removal shows a silent drop at the same moment — this reason is [assumed].
- A spec is in flight while any partial note names it (rig's reading today) — rejected because a full handoff after a partial one finishes the spec, and that would keep it forever — this reason is [seen].

## Decisions
- Answered: a stubnode's clone may push a pararepo's end branch, fast-forward only, though the reporter's Done when kept it refused. The branch's writer is the pararepo; the clone only carries it, and refusing it there would strand every end made on a stubnode's machine. Rejected: refusing it there, as the report has it. The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- Interpreted: an end branch whose name is neither a node nor a pararepo of this metarepo is let through from a hubnode clone and refused from a stubnode's. The name is checked at config time by `node_board_rules`, not guessed at push.
- Interpreted: a spec's state is its newest landed note's, ordered by `Date:` then path. A partial note after a full one reopens the spec.
- Interpreted: the roadmap report's drop is not jig's (Givens); the spec takes only its second Done when, as naming, not refusing.
- Candidates for `one-way` (staged, the owner's 2026-12-16 refactor): the five pairs above, plus `n.landed and not n.partial` written in six places, and the hook comment "Keep in step" in `meta_problems`.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
