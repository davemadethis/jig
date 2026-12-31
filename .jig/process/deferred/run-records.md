# Deferred: run-records

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | This repo's release runs no suite, and `jig release` asks for a complete check only after a `Check: batch` merge, so a release before part 2 can run no tests on trunk's tip | `.jig/process/scripts/release.sh` | Part 2 makes `jig release` ask every time; until then a trunk check before a release covers it [seen] |
| 1 | optional | The pytest example exits 5 when the passed file already names every test file, which a `check.sh` takes for a failure | `docs/queue.md` | The file always starts empty in part 1; part 2, which fills it, fixes the example [assumed] |
