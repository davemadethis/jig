# Deferred: cites-list

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | should-fix | The rule doesn't say that a sync which keeps both sides correctly still owes a review whenever the sides differ in anything but stamps; the code asks for one | plugin/templates/jig/process/rules/rules-docs.md:503-506 | Three rounds are done, and the code errs on the safe side: no row, guard or hold is lost [seen] |
| 3 | should-fix | `cites stamp` and `cites path` still say an ambiguous repo "isn't on this machine" and a repeated heading "isn't there"; `jig cites` gives the right reason | plugin/templates/jig/jig.py:7804, 7812, 7836 | Three rounds are done, and only the message is wrong: nothing is stamped or read [seen] |
| 3 | should-fix | A submodule under `guards` can never be committed: `guard_ids` skips it in the work tree but reads its commit id from the index | plugin/templates/jig/jig.py:7745 | Three rounds are done; narrowing the guards is the way out, and no row, guard or hold is lost [seen] |
| 3 | should-fix | With no jig config, no `origin/HEAD` and no local `main` or `master`, `repo_trunk` reads the checked-out feature branch as trunk even though `origin/main` exists | plugin/templates/jig/jig.py:7674 | Three rounds are done, and the case needs a clone missing all three; no row, guard or hold is lost [seen] |
