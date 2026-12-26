---
id: 01MA26XHVT4RMDE17RV4VB6RB4
kind: spec
target: this
change: new
destination: .jig/project/specs/hubnode-guardrails.md
source: The owner (owner), 2026-11-25, in jig's hubnode session, after layout-and-formats part 2 took eleven review rounds and seven strikes in a day without him: "Seven failures without talking to me is unacceptable, jig has a 3 strike rule". Then: "Instead of canning your work and making memories so you dont make the mistake again, what would be more useful is making sure this can't happen again in any hubnode … figure out why jig allowed you to go off the rails and waste so much time and effort." The hubnode's analysis named six causes. The owner took five ("1. yes 2. yes 3. yes 4. drop 5. yes 6. yes") and amended two of them, as quoted under Decisions.
---
# hubnode-guardrails: no branch moves backwards, and no work is wiped, without the owner

Source: The owner (owner), 2026-11-25, in jig's hubnode session, after layout-and-formats part 2 took eleven review rounds and seven strikes in a day without him: "Seven failures without talking to me is unacceptable, jig has a 3 strike rule". Then: "Instead of canning your work and making memories so you dont make the mistake again, what would be more useful is making sure this can't happen again in any hubnode … figure out why jig allowed you to go off the rails and waste so much time and effort." The hubnode's analysis named six causes. The owner took five ("1. yes 2. yes 3. yes 4. drop 5. yes 6. yes") and amended two of them, as quoted under Decisions.

Moved out, 2026-11-28, on the owner's word ("pull \"no full suite mid-build\" out and into group 1"): "A build never runs the complete suite" is staged as `no-full-suite-mid-build.md`, with the work on what checks cost.
Moved out, 2026-11-28, on the owner's word ("split out \"what checks and reviews cost\" as its own spec"): findings under a bug spec going to the owner, jig's review brief and the optional cap are `.jig/specs/review-cost.md`. This spec keeps the ref hook.

Build after `handoff-review-flow`

## Intent
No agent can rewind trunk or a job's branch, or wipe uncommitted work, without the owner's
approval.

## Why (from the analysis)
A review subagent's failed `cd` ran `git reset --hard HEAD~2` in the owner's trunk checkout. No
hook covers a branch moved backwards, and nothing covers uncommitted work.

## Done when
- [ ] `jig init` and `jig update --apply` install a `reference-transaction` hook. It refuses any
  update of the trunk branch or a job's branch that isn't a fast-forward: a reset, a rewind, an
  amend or a forced update. It names the branch and says it is the owner's call. Two moves pass:
  `jig merge`'s deletion of a merged job's branch, and the gate's detached checkouts (smoke,
  with reset, amend, `branch -f`, and a fast-forward that passes).
- [ ] The init and update skills show the owner the Claude Code permission rules that make these
  ask first: `git reset --hard`, `git checkout -- `, `git restore`, `git clean`, `git branch -D`,
  `git push --force` and `git stash` without `-m`. The owner adds them to the settings, since
  Claude Code's settings are the owner's to edit; jig writes none of them.
- [ ] The rulesets (Hooks) name the hook and why, with no Claude-specific text, and
  `docs/hooks.md` and `docs/commands.md` describe it.
- [ ] `.jig/decisions.md` Unreleased has an Added line and a Breaking line for the ref hook.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass.
  The complete suite runs at the gate only.

## Out of scope
- Protecting uncommitted work from tools other than an agent's shell, such as an editor. The
  permission rules cover the agent, and the ref hook covers branches from any tool.

## Touches
- `plugin/templates/jig/jig.py`: `install_hooks` and a new `reference-transaction` hook, and
  `cmd_merge`'s branch deletion
- `plugin/templates/jig/rules/rules-jobs.md` (Hooks)
- `plugin/skills/init/SKILL.md`, `update/SKILL.md`
- `tests/smoke.sh`
- `docs/hooks.md`, `docs/commands.md`
- `.jig/decisions.md`

## Alternatives considered
- Approval through an environment variable or a jig command the hook reads. Rejected: an agent can
  set either itself. Only the host's permission prompt is an approval only the owner can give.
  [assumed]

## Decisions
- The owner, on resets (item 6): "yea, reset should require my approval. You could erase more than
  an afternoon, that shouldn't be possible."
- The owner, 2026-11-25: "Build these as one spec, then save it for later."
- The owner, 2026-11-30, reviewing the waiting work ("Batch 2: agreed on all, settled"): taken, as a spec of its own, built after the staged `jig-modules`, so the hook lives in its module.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
