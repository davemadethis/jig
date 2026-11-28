# role-names: roles are named for who, steps for what

Source: The owner (owner), 2026-11-27, in jig's hubnode session, asking whether role and step names match one to one: "my map had different names for each. I just want them to be consistent." On the hubnode's table (investigator, drafter, worker, reviewer, checker as roles; the steps as they are): "Yep I like that solution. Lets rename the roles and keep the step names as they are. write the spec". His map of 2026-11-14 named the roles solver, drafter, worker, reviewer and checker, and the bug step's owner "Investigator".

## Intent
Each role has an agent's name and each step an action's, so no name means both a who and a what:
investigator (bug), drafter (spec, consolidate), worker (work, handoff, fix, sync), reviewer
(review-work, review-change) and checker (check, trace, survey). The steps keep their names.

## Done when
- [ ] `ROLES` in jig.py is keyed `drafter`, `investigator`, `worker`, `reviewer`, `checker`, each
  with its settings and steps unchanged. `jig roles`, `jig flows` and `jig next` print the new
  names, and every step keeps its own (smoke: `jig flows` reads `bug (investigator)`,
  `spec (drafter)`, `review-work (reviewer)`).
- [ ] `roles` in `.jig/config.json` takes the new names. An old key (`spec`, `bug`, `work`,
  `review`, `check`) is still read as its new one, and `jig update --apply` rewrites each with
  its value and reason unchanged, naming it (smoke).
- [ ] A spec's `## Roles` lines are read under either name, so every spec on trunk today still
  gives `jig gate` its review line; the spec template and `jig roles` write the new names
  (smoke: a spec with `review: tier 2, effort 2` gates as before).
- [ ] The role skills are `/jig:drafter`, `/jig:investigator`, `/jig:worker`, `/jig:reviewer` and
  `/jig:checker`; `/jig:spec`, `/jig:bug`, `/jig:work`, `/jig:review` and `/jig:check` are gone.
  Every brief, the subnode skill, `jig open`'s kickoff and the session-start line name the new
  skills (grep finds no old skill name outside `jig update`'s rewrite table and its tests).
- [ ] `jig update --apply` rewrites jig's retired AGENTS.md Rulebook line to the new skill names,
  and lists a repo's own lines that name an old role skill, as it lists other retired names.
- [ ] Text that names a role by its old word now says the new one: "the bug role" is the
  investigator, "the spec role" the drafter, "the work session" the worker's, and so on, in the
  rulesets, skills, templates, `docs/` and `README.md`, with `scripts/roles_svg.py` and its
  drawing in `assets/` redrawn (`python3 scripts/roles_svg.py --check` passes). A step's name
  is unchanged where it means the step.
- [ ] `.jig/decisions.md` Unreleased has a Changed line and a Breaking line (the five skill names
  and the `roles` keys).
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass;
  the complete suite runs once, at the gate.

## Out of scope
- Renaming any step, workflow or node: the owner kept the steps' names, and `hubnode`,
  `subnode` and `designer` already name who.
- A supporter role for the hubnode's small steps, from the owner's map of 2026-11-14: not asked
  for here.

## Touches
- `plugin/templates/jig/jig.py` (`ROLES`, `jig roles`/`flows`/`next`, the Roles-section reader,
  `jig open`'s kickoff, the update step)
- `plugin/skills/spec/`, `bug/`, `work/`, `review/`, `check/` → `drafter/`, `investigator/`,
  `worker/`, `reviewer/`, `checker/`; `plugin/skills/*/SKILL.md` (briefs and mentions)
- `plugin/scripts/session-start.sh`, `plugin/templates/AGENTS.md`, `AGENTS.md`
- `plugin/templates/jig/rules/*.md`, `plugin/templates/jig/templates/spec.md`
- `scripts/roles_svg.py`, `assets/**`
- `docs/*.md`, `README.md`
- `tests/smoke.sh`, `tests/fixtures/**`
- `.jig/decisions.md`

## Alternatives considered
- Keep the skills under their step names and rename only the roles in the settings: rejected,
  because each role is one skill, and a skill named for a step is the who-and-what mix the
  owner asked to end. [seen: the owner's "I just want them to be consistent"]
- The owner's first names (solver for the bug role): rejected for investigator, the name his
  own step table gave the bug step's owner and the one the owner accepted here. [seen: his map
  of 2026-11-14 and "Yep I like that solution"]

## Decisions
- Interpreted: the role skills take the roles' new names. On 2026-11-16 the owner chose `spec`,
  `bug`, `review` and `check` as the role skills' names when they were also the roles' names;
  with the roles renamed, the skills follow them.
- Interpreted: the work role's steps include `fix` and `sync`, as `ROLES` lists them, so the
  worker takes work, handoff, fix and sync.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
