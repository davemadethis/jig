# Deferred: item-ids

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | optional | O2': the full first-parent `git log` runs three times per read (`ended_items`, `carried_items`, `forwarded_items`) in `holds_rules` and `entry_states`; one `read_once`-cached `trunk_messages` per rev would cost one | plugin/templates/jig/jig.py `trunk_messages` | The hubnode deferred it (review 2's O2, grown); the commands stay correct and only cost time, and the tests finish in their usual time [seen] |
| 4 | optional | O1: `leaving_held` in a pararepo calls `plan_holders` on every trunk commit, even one deleting no item; `staged_refusal` calls it once per staged file | plugin/templates/jig/jig.py `leaving_held`, `staged_refusal` | Deferred by the hubnode at review 4; a cost, not a wrong answer: return early when nothing leaves, read once [seen] |
| 4 | optional | O2: an offline split, in a pararepo with the metarepo out of reach, of a held spec into staged files leaves the new files untracked, while the metarepo comes to hold their ids | plugin/templates/jig/jig.py `item_split` | Deferred by the hubnode at review 4; a rare corner (offline, a held spec split into staged files) [assumed] |
| 5 | optional | O1: a carried request whose carrier spec is dropped with no note reads unknown in its own repo, not cancelled, and holds its scope open until `jig roadmap unhold` | plugin/templates/jig/jig.py `entry_states` | Deferred by the hubnode at review 5; the brief chose "none found reads unknown", and with search by id "none found" is mostly this case: the owner's call [seen] |
| 5 | optional | O2: in a pararepo, `holds_rules` calls `plan_holders` (a metarepo read and a proposal lookup) on every hooked commit while a staged item is tracked | plugin/templates/jig/jig.py `holds_rules` | Deferred by the hubnode at review 5; the same cost as review 4's O1, settled with it [seen] |
