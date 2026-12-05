# Deferred: stubnode

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The privacy case proves a commit under the owner's email is refused, not the email in a message's text on a public remote | `sec_stubnode` in `tests/smoke.sh` | Both go through the same pre-push privacy check, and a smoke remote is a folder, which reads private; the hubnode accepted it as is [seen] |
| 1 | optional | After the merge the scope's branch stays on the remote, and the stubnode's worktree of it stays | `clean_up_job` in `plugin/templates/jig/jig.py`, which removes only the hubnode's local branch | Deferred by the hubnode; nothing reads a merged scope's branch again, so it is clutter, not a wrong answer [assumed] |
