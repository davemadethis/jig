# Deferred: bug-items-by-name

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O4: notes already carrying different `Id:` lines for one spec: `items_by_hand` offers the first, silently | plugin/templates/jig/jig.py `items_by_hand` | Two ids on one spec's notes is a hand error the migration list doesn't cause; the next update run lists the notes still without one [assumed] |
| 1 | optional | O5: `render_show` writes `label` into holds that may come from `roadmap_full`'s cache | plugin/templates/jig/jig.py `render_show` | roadmap_full returns a deep copy to each caller, and nothing reads `label` but the chart, so no output changes today [seen] |
| 2 | optional | O1: the roadmap hook's refusals still print the bare id | plugin/templates/jig/jig.py ~15423-15454 | A refusal names the id the hand-written roadmap holds, which is what the fixer edits; naming there is outside the spec's printers [assumed] |
| 2 | optional | O2: the rig skill names `--json`'s `waits_on` but not the new top-level `names` map | plugin/skills/rig | Skill text is the rig skill's own job to update; the agent reads ids from `waits_on` as before [assumed] |
