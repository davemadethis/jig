# Deferred: roadmap-entries

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | A wait on another repo's item never clears once that repo forwards the item to a third. `jig open` keeps refusing with "`<repo>:<id>`, by its own `after:`: not found in <repo>", which doesn't say where it went. By hand: name the repo that has it now in the item's `after:`, `<new repo>:<id>` | `jig.py`, `repo_item_state` | It fails safe, starting nothing early, and one line edited on trunk clears it [assumed] |
| 2 | should-fix | An item split in a member reads under way for good when one of its new staged docs is dropped before the head's roadmap holds it, since dropping an untracked file leaves no commit to read. What waits on it stays refused. By hand: in the head, put the new items that remain in the old one's place, or take the entry out; for `after: <repo>:<id>`, take that wait off | `jig.py`, `repo_states` | It fails safe, and the split already tells the member to stage that change in the head [seen] |
| 4 | optional | The changelog names no way out for a family whose head changed its roadmap before a pararepo's update. A likely one: untrack the staged doc, commit the update, and track it again after the config change | `CHANGELOG.md`, Unreleased, Removed | The right order is stated just before it, and the way out wasn't tried [assumed] |
| 6 | optional | Where a wait names an item of a repo that is listed but whose folder can't be read here, `jig open` says "`jig repos` lists no checkout of it here", though it does, as unreadable. By hand: read `jig repos`, then set `JIG_PATHS` or put the folder back | `jig.py`, `spec_waits` | It fails safe, starting nothing and naming the repo; `jig repos` shows the real cause [seen] |
