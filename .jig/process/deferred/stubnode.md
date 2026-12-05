# Deferred: stubnode

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The privacy case proves a commit under the owner's email is refused, not the email in a message's text on a public remote | `sec_stubnode` in `tests/smoke.sh` | Both go through the same pre-push privacy check, and a smoke remote is a folder, which reads private; the hubnode accepted it as is [seen] |
| 1 | optional | After the merge the scope's branch stays on the remote, and the stubnode's worktree of it stays | `clean_up_job` in `plugin/templates/jig/jig.py`, which removes only the hubnode's local branch | Deferred by the hubnode; nothing reads a merged scope's branch again, so it is clutter, not a wrong answer [assumed] |
| 2 | optional | A check asked of the hubnode about a commit on a scope's branch fails at `worktree add` unless the branch is fetched first, and nothing says whether the node or the checker makes the detached worktree | `/jig:hubnode` (Two machines, A check asked of you); `/jig:checker` names only a gate's checkout or a worktree of trunk | Deferred by the hubnode; a check on the scope's branch is asked of the stubnode, which has it, far more often than of the hubnode [assumed] |
| 2 | optional | A scope's current part that is only a hand-resolved sync reads as `jig take`'s step, not review-change: `git diff-tree -r` prints nothing for a merge commit | `scope_step` in `plugin/templates/jig/jig.py` | Deferred by the hubnode; a stubnode's scope branch is synced rarely, and the next build commit in the part reads as built [assumed] |
| 5 | optional | On a merge of a branch already in trunk, ": already in <trunk>, entry deleted" lands at the end of the last done-elsewhere line rather than on the subject | `cmd_merge` in `plugin/templates/jig/jig.py`, which adds the done-elsewhere lines to `msg` before the suffix | Message placement only, nothing parses the line [seen] |
