# Deferred: bug-old-handoff-notes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | should-fix | A merge made with the hooks off, whose job deleted a deferred row after its review, passes a metarepo's pre-push: once trunk holds the tip, `deferred_deleted`'s trunk adjustment cancels the deletion | `plugin/templates/jig/jig.py` `deferred_deleted` | It exists at every layout since 0.13, needs the hooks off, and this fix doesn't widen it; M5 at merge time and `jig merge` refuse it with the hooks on. For the owner at the 0.19.1 retro. [seen] |
| 1 | optional | An old ledger's deleted row is reported under the new folder's name, `.jig/process/deferred/`, in what `changed_since` lists | `plugin/templates/jig/jig.py` `changed_since` | Cosmetic: only an old-layout branch merged after the update shows it, and such a branch hits git's move conflicts first. [seen] |
| 1 | optional | Each half of the sync widening (`config_at(...)`'s `append_files`, `REVIEWED_LOGS`) is enough on its own for the fixture, so the smoke guards neither alone | `tests/smoke.sh` folders old notes | The spec's a4 names both; `REVIEWED_LOGS` covers only a log an owner took out of `append_files`, where a union resolution is no hand edit. No change needed. [seen] |
