# review-cost: what checks and reviews cost, when a rule or a hubnode overreaches

Source: The owner (owner), 2026-11-25, in jig's hubnode session, after layout-and-formats part 2 took eleven review rounds and seven strikes in a day without him: "Seven failures without talking to me is unacceptable, jig has a 3 strike rule". Then: "Instead of canning your work and making memories so you dont make the mistake again, what would be more useful is making sure this can't happen again in any hubnode … figure out why jig allowed you to go off the rails and waste so much time and effort." The hubnode's analysis named six causes. The owner took five ("1. yes 2. yes 3. yes 4. drop 5. yes 6. yes") and amended two of them, as quoted under Decisions.
Source: The owner (owner), 2026-11-28, in jig's hubnode session, on the hubnode's reading that three of hubnode-guardrails' items cut review rounds and runs that happened only because a rule or a hubnode overreached: "split out "what checks and reviews cost" as its own spec, the rest are group 1". Split from `hubnode-guardrails`, which keeps the ref hook.

## Intent
A job's review rounds stop when they stop paying: under a bug spec they return to the owner
instead of looping, a review gets only its standard inputs, and a fix round takes few optionals.

## Why (from the analysis)
1. Once a part's bug spec is committed, `jig reviewed` lifts the strike limit for that part with
   no end. Strikes 4 to 7 went straight back to the work session. Nothing returned to the owner.
2. `/jig:review` says to give the reviewer the diff, the spec and AGENTS.md, and nothing else. The
   hubnode wrote its own briefs, adding "look hard at…" and "try to get past it…". Those steered
   reviewers into edge hunts and their own suite runs.
3. A fix round may take any number of optionals at the hubnode's pick. Nearly every round took
   several, which added commits and reviews.

## Done when
1. **Under a bug spec, a review's findings go to the owner.**
   - [ ] Before a part's bug spec, a review's blocking and should-fix findings go to the work
     session as fixes, with no owner step, as today.
   - [ ] `jig reviewed` records a review with findings under a part's bug spec and prints that the next
     step is the owner's, with three options: fix, rescope, or another bug investigation. It no
     longer prints "the work session fixes them" (smoke).
   - [ ] `jig next <job>` names the owner, not the work role, until the owner's answer is on the
     job's branch (smoke).
   - [ ] The owner's answer is a line in the bug spec, `Strike <N>: <the owner's words>`,
     committed on the job's branch. Until it is there, the next `jig reviewed` of that part is
     refused, naming the line to add (smoke).
   - [ ] Strikes 1 to 3 before a bug spec work as today (smoke: `sec_next`'s strike cases pass
     unchanged).
2. **A review gets its standard brief, from jig.**
   - [ ] `jig brief review <job>` prints the brief:
     - which review it is (review-work or review-change, from `jig next`);
     - the range, `git diff <base>..<head>`, from the review record and the last handoff;
     - the spec and its `Bug-for:` specs;
     - `AGENTS.md`;
     - the job's worktree, read-only;
     - the safety lines: git only as `git -C <own path>`, and no stash, reset, checkout or merge
       outside a throwaway repo;
     - the throwaway-repo variables;
     - the report's format.
     It prints nothing else (smoke).
   - [ ] The hubnode and review skills say the hubnode sends that brief as printed, adding only the
     `running <model> at <effort>` line from the tiers map. A review's job is to judge the diff
     against the spec with the builder's evidence. It runs the suite only when a finding needs a
     section to show it.
3. **A fix round takes no more optionals than should-fixes.**
   - [ ] The review and hubnode skills say that in the one should-fix round after a review, the
     hubnode takes no more optionals than should-fixes, and none when it takes no should-fix.
     Every finding not taken gets a `deferred.md` row at handoff.
   - [ ] Each round in a handoff note's `## Review` carries a line `taken: <N> should-fix, <M>
     optional; deferred: <K>`. The commit hook refuses a note in which any round has M greater
     than N, naming the round (smoke).
4. **Every part.**
   - [ ] The rulesets (Workflow: strikes), the hubnode, review and work skills, and
     `docs/workflows.md` and `docs/commands.md` describe 1 to 3. Nothing describes the old
     unlimited rounds under a bug spec.
   - [ ] `.jig/decisions.md` Unreleased has Added and Changed lines for 1 to 3.
   - [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass.
     The complete suite runs at the gate only.

## Out of scope
- Weighing a review finding by how often the reviewed code runs. Dropped by the owner: "I dont
  trust the model to know how often something will run … I dont want you making those judgements
  in other repos." Items 1 and 3 bring a runaway to the owner anyway.
- The ref hook (no branch moves backwards without the owner): `hubnode-guardrails` keeps it.

## Touches
- `plugin/templates/jig/jig.py`: `cmd_reviewed` and the strike logic (`blocking_reviews`,
  `bug_spec_for`, around `STRIKES`), `chain_step`/`cmd_next`, a new `cmd_brief`, the note checks
  (`foldin_lines`/the note hook)
- `plugin/templates/jig/rules/rules-workflow.md`, `rules-handoff.md`
- `plugin/templates/jig/templates/handoff.md` (the Review round line)
- `plugin/skills/hubnode/SKILL.md`, the review and work roles' `SKILL.md`
- `tests/smoke.sh`
- `docs/workflows.md`, `docs/commands.md`
- `.jig/decisions.md`

## Alternatives considered
- A second bug investigation at every third strike past the first. Rejected: the owner wants the
  decision, which may be rescoping rather than investigating. [seen: the owner's words above]
- Enforcing the optional cap in `jig reviewed` rather than in the note. Rejected: which findings
  are taken is known only when the fix lands, and the note is where the round is recorded.
  [assumed]

## Decisions
- The owner, 2026-11-25, on strikes (item 1): "Now we're talking - that is solving the problem."
- The owner, 2026-11-25, setting the whole rule (items 1 and 3): "I dont need to review blocking, blocking get fixed as do should-fix, and you can take from zero up to as many optionals as there are should-fix. After a 3rd strike the bug starts. After that, review findings with me." So before a part's bug spec, every blocking and should-fix finding goes to the work session as a fix, with no owner step; after the bug spec, every review's findings, blocking or not, go to the owner before any fix.
- The owner, on the optional cap: "overcorrecting. one round of should-fix with the hubnode
  stays. what we need to cut back on are subsequent rounds without intervention … and the
  hubnodes freedom to take tons of optionals … my idea is no more optionals than there are
  should-fix."
- The owner, on frequency-weighted review (dropped): "I wouldn't take this one … All the others
  combined woud've brought it to my attention anyway."
- Interpreted: the owner's answer under item 1 is a line in the bug spec, reusing the spec's
  record rather than adding a ledger.
- Interpreted: "the rest are group 1" places this spec with the other work on what checks cost
  (group 1 of the hubnode's 2026-11-27 grouping), for the roadmap once scopes hold work.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
