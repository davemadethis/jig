# Deferred: worker-chain

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `jig next` keeps saying `bug fix` when the fix is in the bug spec's own commit or changes only specs | `jig.py`, `review_step` | The investigator commits its spec before the owner rules, so the fix is a later commit [seen] |
| 2 | optional | A comment still says "a feedback group's bug", the step's old name | `plugin/scripts/session-start.sh:56` | Not this job's file, and a comment only [seen] |
| 2 | optional | After a blocking review of the handoff note's own commit, `jig next` still says `gate` and `jig gate` goes ahead | `jig.py`, `chain_step` | This job didn't write that shortcut, and `jig handoff` refuses there [seen] |
| 3 | should-fix | After a worker's third strike and one more commit, `jig handoff` asks for a review-change that `jig reviewed` then refuses | `jig.py`, `cmd_handoff` | A review with no blocking findings ends the fixing; `jig next` names the investigator there and the refusal says what to do [seen] |
