---
id: 01MAXYS7KNWXKH2PG8S8G5DJX7
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-waits-end-early.md
source: the 0.24.0 retro, 2026-12-28
---

# A wait holds until what it names is done

Source: the reviews of the 0.24.0 jobs. The owner, 2026-12-28: "settle the 0.24.0 findings as listed".

## Intent

A wait written in an item's `after:` never ends before what it names is built, is never lost by a merge or a second line, and is read the same whichever way it names the item. Splitting or joining an item commits no unrelated edit.

## The findings

In the reviewers' words. Reproduce each on trunk before fixing it.

- **one-header-reader**, round 2, should-fix: An unindented second line for a key that holds a colon (`after: gone`, then `after: app:<item id>, r`) is written back by `with_item_header` as a bare line, so once an item with no `id:` is given one, the next read takes it as a new key and the wait is lost unrefused. Write each further unindented line back as its own `key: value` line. Where: plugin/templates/jig/jig.py `with_item_header`, called by `staging resolve`, `item id`, `item split` and `item join`. Then: The one round of should-fixes is spent; it needs a key given twice, a colon in the second value and no `id:` [seen]
- **roadmap-waits**, round 1, optional: `follow_afters` stages a whole waiting item, so an unrelated uncommitted edit in it goes into the split's or join's commit. `item_split` refuses a dirty roadmap but not a dirty waiting item. Where: plugin/templates/jig/jig.py `follow_afters`, `item_split`. Then: It loses nothing, and the edit is in the commit to see [seen]
- **roadmap-waits**, round 2, should-fix: A staged file another spec takes in (`carried by`) ends the wait on its name, so `jig open` starts what waited although the carrier isn't built. Point the wait at the carrier. Where: plugin/templates/jig/jig.py `cmd_staging`, `done`. Then: The rule now says so and tells the writer to name the item's id; pointing at the carrier needs a case for a carrier that waits on the file itself [seen]
- **roadmap-waits**, round 3, should-fix: `staging resolve` renaming a file in a job's worktree can't rewrite an item trunk gained after the branch was cut, so after the merge that item's wait is gone. Suggested: name such items and refuse until `jig sync`. Where: plugin/templates/jig/jig.py `follow_afters`, `cmd_staging`. Then: A review with nothing blocking ends the fixing; it needs an unsynced branch and a rename together [seen]
- **roadmap-waits**, round 3, should-fix: While a draft job turns an unheld staged file into a spec, trunk reads the file as gone, so `jig open` starts what waits on it before the draft merges. Where: plugin/templates/jig/jig.py `spec_waits`. Then: It predates the job's fixes and `rules-staging.md` describes it; whether a wait should hold is the owner's [seen]
- **roadmap-waits**, round 4, should-fix: A spec's `after:` naming a file no scope holds (`after: c1.md`) shows in `jig rig` as written, not as the spec or job it is, so a wave leaves the spec out; its id works, and `jig open` refuses either. Take each wait's key from `item_waits`. Where: plugin/templates/jig/jig.py `rig_state`. Then: A review with nothing blocking ends the fixing; the spec still shows as waiting [seen]
