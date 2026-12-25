# Deferred: file-origin

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | should-fix | A file a merge itself moves is credited to the merge commit, not the commit that added it, and loses the note naming its old path; one both sides already had gets a job that never added it. Fix: add `--combined-all-paths` to the `git log` call and, with an R in a merge's status, follow that parent's old path as a plain move is followed; only all-A means the merge added the file. The smoke case "a file the merge itself moved is the merge's, with its job" holds the wrong answer: it should expect `late: a file` | `plugin/templates/jig/jig.py`, `origins`; `tests/smoke.sh`, `homes` | this repo's history has no such merge, and the round for should-fix findings was spent [seen] |
| 2 | optional | No test fails if update's "no home: it goes to" row loses its origin line. Fix: also grep for `added … by` under one of the two rows | `tests/smoke.sh`, `homes`, the `OWNER-SETUP.md: no home` check | the row prints it, read in the code, and the round was spent [seen] |
| 2 | optional | A check that no stray is listed greps for "never read since", which survey no longer prints, so it can't fail. Fix: grep for "nothing links them" | `tests/smoke.sh`, `homes`, the `Pages outside the docs tree` check | found by the worker after the round was spent [seen] |
