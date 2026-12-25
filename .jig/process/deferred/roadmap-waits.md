# Deferred: roadmap-waits

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `follow_afters` stages a whole waiting item, so an unrelated uncommitted edit in it goes into the split's or join's commit. `item_split` refuses a dirty roadmap but not a dirty waiting item | plugin/templates/jig/jig.py `follow_afters`, `item_split` | It loses nothing, and the edit is in the commit to see [seen] |
| 1 | optional | An `after:` naming the id of a staged file that isn't tracked yet is refused as an id no item has; the message should say it isn't on trunk yet | plugin/templates/jig/jig.py `ref_problems`, `wait_problems` | The refusal is right; only its wording misleads [seen] |
| 2 | should-fix | A staged file another spec takes in (`carried by`) ends the wait on its name, so `jig open` starts what waited although the carrier isn't built. Point the wait at the carrier | plugin/templates/jig/jig.py `cmd_staging`, `done` | The rule now says so and tells the writer to name the item's id; pointing at the carrier needs a case for a carrier that waits on the file itself [seen] |
| 3 | should-fix | `staging resolve` renaming a file in a job's worktree can't rewrite an item trunk gained after the branch was cut, so after the merge that item's wait is gone. Suggested: name such items and refuse until `jig sync` | plugin/templates/jig/jig.py `follow_afters`, `cmd_staging` | A review with nothing blocking ends the fixing; it needs an unsynced branch and a rename together [seen] |
| 3 | should-fix | `jig roadmap` doesn't report a bare one-word wait on nothing that trunk already holds, as when a metarepo renames the phase a member repo's spec names. Keep the exemption for the hook and `roadmap edit`, and have `jig roadmap` name it | plugin/templates/jig/jig.py `wait_problems` | A review with nothing blocking ends the fixing; the hook refuses a new one [seen] |
| 3 | should-fix | While a draft job turns an unheld staged file into a spec, trunk reads the file as gone, so `jig open` starts what waits on it before the draft merges | plugin/templates/jig/jig.py `spec_waits` | It predates the job's fixes and `rules-staging.md` describes it; whether a wait should hold is the owner's [seen] |
| 3 | optional | Splitting an item whose `after:` holds a bare name that is gone is refused, with the split's changes staged. Write the name as `x.md` when the split copies it | plugin/templates/jig/jig.py `item_split`, `wait_problems` | The message gives the fix [seen] |
