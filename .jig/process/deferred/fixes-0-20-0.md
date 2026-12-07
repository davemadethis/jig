# Deferred: fixes-0-20-0

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The skills don't mention `jig designer --drop` or the shared-folder flag | `plugin/skills/designer/SKILL.md`, `/jig:repos` | The refusal names `--drop` where it's needed, and skills point rather than restate; the hubnode didn't take it [seen] |
| 1 | optional | The remote branch is deleted before the merge reaches the remote's trunk | `delete_remote_branch` in `plugin/templates/jig/jig.py` | Nothing is lost: the merge holds the tip, and the stubnode keeps its branch until the remote's trunk holds it [seen] |
| 2 | optional | A refused push of trunk, or a `--dry-run`, still deletes a hand-finished merge's branch | the pre-push call of `delete_merged_branches` in `plugin/templates/jig/jig.py` | Nothing is lost: the merge holds the tip, and the stubnode keeps its branch [seen] |
| 2 | optional | A push of trunk to a bare URL, or to a remote with no tracking refs, walks all of history and deletes every old merged job's branch | `delete_merged_branches` in `plugin/templates/jig/jig.py` | That is the intended end state: merged branches gone [seen] |
| 2 | optional | A failed `ls-remote` in the pre-push deletion is silent | `delete_merged_branches` in `plugin/templates/jig/jig.py` | The next push of trunk tries again [seen] |
| 4 | optional | A lease refused at the server in a race reads "remote rejected" and gets the plain retry | `delete_remote_branch` in `plugin/templates/jig/jig.py` | A millisecond race between the client's lease check and the server's lock; the merge-holds-tip test already ran, and the stubnode keeps its branch [seen] |
