# Deferred: cross-flavor-interop

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | should-fix | "jig then reads both trunks" holds only where jig's own trunk is `main`. With no `.jig` in the checkout, jig's config is looked for on `main` alone, so a listed repo with `.jig` on `master`, or on `main` held only at its origin, checked out on a branch whose other flavor's config names that branch as trunk and this repo's head, has its listed name pass. Its family name is still refused | `src/jig/family/family.py` `trunk_configs`, `docs/registry.md` § Entries | Fixed first in part 2: the hubnode ended part 1 at three rounds [seen] |
| 3 | should-fix | A repo that moved from `.jig` to another flavor on trunk is put in no family while its checkout is on a branch from before the move: its name is refused in its own family, and where it is this repo's head, this repo's own family name is refused in its own commits | `src/jig/family/family.py` `trunk_config` | Fixed first in part 2: the hubnode ended part 1 at three rounds [seen] |
| 3 | should-fix | A listed repo whose config gives `trunk` as a list or object raises a TypeError, so `jig repos` and the privacy search fail in every repo | `src/jig/family/family.py` `trunk_configs` | Fixed first in part 2: the hubnode ended part 1 at three rounds [seen] |
