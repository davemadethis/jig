# Deferred: update-with-open-jobs

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | 5: `stray_worktree` doesn't check `MERGE_HEAD`, where `checkout_problem` does | plugin/templates/jig/jig.py `stray_worktree` | A conflicted merge already shows in `git status`, so only a merge in progress with a clean tree goes unnamed, and that is rare [assumed] |
| 3 | optional | 1: `path.exists()` reads a permission error as gone, so a stray that can't be stat'ed gets `git worktree prune`, which strands it | plugin/templates/jig/jig.py `worktree_refusals` (the gone record) | Prune deletes no files, the case needs a folder at mode 000, and it predates this job [seen] |
| 3 | optional | 2: the toplevel guard compares resolved paths case-sensitively, so on a case-insensitive disk a wrong-case worktree path gets repair forever | plugin/templates/jig/jig.py `stray_worktree` | Nothing is removed, and it needs a wrong-case name for an existing folder; `samefile` would end it [seen] |
| 3 | optional | 3: an empty gitdir file reads as the main checkout (`Path("").parent`), and the real worktree goes unnamed | plugin/templates/jig/jig.py `worktree_refusals` (the records) | Corruption only, and git refuses to remove the main working tree, so nothing is lost [seen] |
| 3 | optional | 4: `moved_within` reads a moved checkout's `.git` unguarded, so an unreadable one crashes update with a traceback | plugin/templates/jig/jig.py `moved_within` | A crash, not a false account; it needs a `.git` file at mode 000 [seen] |
| 3 | optional | 5: the proposal list leaves out keep after a failed read, and the unreadable-record line | plugin/skills/update/SKILL.md, the refusal paragraph | Both lines explain themselves on screen [seen] |
