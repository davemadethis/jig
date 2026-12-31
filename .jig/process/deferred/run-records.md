# Deferred: run-records

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | optional | A gated commit merged by hand is credited to every open job whose branch holds it, one built on top of that job too | `src/jig/hooks/rules.py`, `jobs_carried` | Needs a hand merge of a commit its branch moved past, with a second job built on it [seen] |
| 3 | optional | The example merge card says "its complete check passed", which a gate no longer runs | `plugin/skills/decide/SKILL.md`, the two example cards | Not one of this job's files; an example, no instruction [seen] |
| 4 | optional | The second assertion of the changed `record --part` case can't fail | `tests/smoke.sh` § check_levels | The same rule is held for a complete check by the case before it [seen] |
| 5 | optional | A repo's own code ending with a capital, such as `.R`, isn't matched, so a map entry for a deleted test file stays owed | `src/jig/reviews/touched.py`, `tests_of` | None by default, and it shows at the gate rather than hiding [seen] |
| 5 | optional | The case on gone files no longer holds a name with a slash and no dot, or a dot and no slash | `tests/smoke.sh` § owed | Both were checked by hand in the review [seen] |
