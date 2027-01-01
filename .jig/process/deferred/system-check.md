# Deferred: system-check

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `jig check … \| head` ends in a traceback once the reader has gone, and the runners after it don't start | `src/jig/reviews/runners.py` `run_due`, `src/jig/queue/queue.py` `run_bounded` | what ended is recorded, and the next `jig check` runs the rest [seen] |
| 1 | optional | the test files no system names are worked out in two places | `src/jig/reviews/touched.py` `Ties.unnamed`, `runner_gaps` | one reads a git tree and the other a list of files; both are one line [seen] |
