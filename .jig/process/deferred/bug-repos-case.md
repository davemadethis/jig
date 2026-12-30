# Deferred: bug-repos-case

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | scope question | After an add in another case, `jig repos` run inside the folder doesn't mark the entry "here", and `jig repos rename <new>` there says the folder isn't registered | `src/jig/commands/main.py`, `mine` in `cmd_repos`; read alike, not run: `this_repo_names` and `addressed_here` in `src/jig/family/names.py` | main does the same; `one-way` takes every place that compares checkouts as text, with `is_checkout` as the function to keep [seen] |
| 2 | optional | The stored-path line says adding again is the only way to repair a wrong spelling; `repos remove`, then `add`, does too, and loses the entry's keys | `.jig/project/specs/bug-repos-case.md`, Decisions | the decision stands either way, and the spec is deleted at the merge [seen] |
