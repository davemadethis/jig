# Handoff: roadmap-waits

Commit: bcac2a3414adb3892764876b1b127fafd56c194d
Date: 2026-12-25
Spec: .jig/project/specs/roadmap-waits.md
Id: 01MA26XHVXC32RTW4RKFJ3ZGE4
Replaces: .jig/process/handoffs/roadmap-waits-2026-12-25.md
Deferred: .jig/process/deferred/roadmap-waits.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
An item's `after:` may name a phase, a scope or an entry of the roadmap, or an item's id, beside a staged file's name. On trunk the hook refuses a ref to nothing and a ring. `jig roadmap`, its chart and `jig rig` show the item waiting, and `jig open` refuses a spec while anything it waits on, by its own `after:`, its scope's or its phase's, isn't done, naming each. A draft job opens, since it builds nothing. `jig roadmap` names each phase or scope waiting on a No phase entry. `jig staging resolve` (a rename), `jig item split` and `join` carry the waits along. `jig rig` and `jig wave plan` read an `after:` on a spec or job as they read `Build after`, so a wave takes the spec in as reading, and `jig open --dry-run` lists each wait. There is no override flag: the owner takes the wait off on trunk.

## Done-when evidence
Every line below is a `waits:` case of the `roadmap` smoke section, run on bcac2a34.
- Refs in `after:`, refused when they name nothing or make a ring: "an item's after: naming a scope the roadmap lacks is refused", "a misspelt one-word phase, words after a name and an id no item has are each refs to nothing", "a ring through an item's own after: is refused", "a ring through a phase that waits on a held entry is refused", "a phase the roadmap drops while an item waits on it is refused": PASS.
- A No phase entry waiting on a scope: "a No phase entry whose item says after: <Product> alpha/<scope> commits, and jig roadmap and its chart show it waiting" and "once the scope is done, jig open takes the spec that waited on it": PASS.
- `jig open`: "jig open refuses a spec by its own after:, its scope's and its phase's, naming each, and opens nothing", "a draft job on a waiting spec opens", "adopting a branch that alone has the spec reads its waits from the branch": PASS.
- `jig roadmap` on a No phase wait: "jig roadmap names the scope and the phase waiting on a No phase entry, and neither once it is placed": PASS.
- `rules-roadmap.md`, Dependencies: says an item's `after:` may name a roadmap ref and that every wait is hard; held by reading it.
- `check.sh` through `jig queue` on bcac2a34, the sync with wave-plan and family-declaration: exit 0.
- Smoke sections on bcac2a34: roadmap, items, staging, next: 354 PASS, 0 FAIL; rig, rig_batch, wave, waiting: 110 PASS, 0 FAIL. On aa615814, before that sync: staging_batches, rules, roadmap_edit, family_items, pararepo: 0 FAIL. On earlier commits of the job, after the first sync: rig_speed, feedback, report_fixes, family, labels, metarepo, holds, slash_names, structure, headings, frozen, merge_after_sync: 0 FAIL. There is no `open` section; the `jig open` cases sit in `roadmap`.
- Existing tests changed: one. The `sg` spec waits on work that isn't done, so its job `jsg` can no longer open and that fixture line stops opening it (source: the third Done when item).

## Review
Round 1, review-work main...6a784b71: 2 blocking (a one-word ref to nothing accepted; a ring through a phase waiting on a held entry), 6 should-fix, 3 optional; taken: both blocking, 6 should-fix (one in half: a rename at resolve, not a carry into another spec), 1 optional; deferred: 2 optional, and the other half with round 2. The draft question (its finding 8) went to the hubnode, who ruled that a draft opens; the spec's Decisions hold it.
Round 2, review-change 6a784b71..19fa7deb, with the hand-resolved sync 2baaec01: 1 blocking (the new ring case expected the wrong text; the code was right), 5 should-fix, 1 optional; taken: the blocking one, 4 should-fix, 1 optional; deferred: 1.
Round 3, review-change 19fa7deb..3a0f77fd, at aa615814: 0 blocking, 3 should-fix, 1 optional; taken: 0; deferred: 4, since a review with nothing blocking ends the fixing.
Round 4, review-change of the hand-resolved sync bcac2a34: 0 blocking, 1 should-fix, 2 optional; taken: 0; deferred: 3, for the same reason. It found no change of either side lost or doubled.

## Fold-in
- [x] docs/commands.md — updated   (2 files)
- [x] docs/data.md — no change because it covers the data rules, which didn't change   (1 file)
- [x] docs/hooks.md — no change because it says the hook holds the roadmap's shape, without listing each ref   (1 file)
- [x] docs/jobs.md — updated   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of an item's waits   (1 file)
- [x] docs/records.md — no change because a chart column one past what it waits on, and a resolve that moves the same file, still hold   (3 files)
- [x] docs/workflows.md — no change because its account of `/jig:rig` (what waits on what) still holds   (3 files)

## Shared files changed
- `plugin/templates/jig/jig.py`, `tests/smoke.sh`, `CHANGELOG.md`, `docs/commands.md`, `docs/jobs.md`, `rules-roadmap.md`, `rules-staging.md`: the spec's own change.
- `plugin/skills/rig/SKILL.md` and `rules-workflow.md`, shared by the hubnode after round 1: the rig skill turned a spec's `after:` header into prose `jig open` doesn't read. The header stays, and a cycle's answer takes names off it too.
- The spec: one `Interpreted:` line, on drafts.
- With wave-plan and family-declaration: one name both sides took (`family_heads`, now `family_item_heads` here), the wave reading an `after:` header, and `open --dry-run` naming waits.

## Test by hand
In a repo with a roadmap, give a waiting spec `after: <phase>/<scope>` naming a scope that isn't done and commit it on trunk. `jig roadmap show` marks it blocked, and `jig open <job> --spec <it>` refuses and names the scope. Take the line off, commit, and it opens.

## Left
Nothing on this job. The deferred rows wait for the release's retro. This job closes the second row of `one-header-reader`'s deferred file (words after a name in `after:`): an entry holding a space that names no phase or ref is refused.
