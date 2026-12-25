# Deferred: queue-slot-env

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | "outside a run no slot is told" tests only the smoke runner's own unset | tests/smoke.sh, `queue` | The spec asks for the case, so it stays [seen] |
| 1 | optional | A process a killed run left behind may still write its slot's cache while the next run holds the slot | plugin/templates/jig/jig.py, `cmd_queue` | The rule already states that trade: jig holds the slot, not the command [seen] |
| 2 | optional | The sync left `### Removed` above `### Added` under Unreleased | CHANGELOG.md | The order is put right when the release notes are written [assumed] |
