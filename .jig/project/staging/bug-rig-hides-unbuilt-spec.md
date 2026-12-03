---
staged: true
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-rig-hides-unbuilt-spec.md
source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it
status: staged
---
# bug-rig-hides-unbuilt-spec: an unbuilt spec is still offered after a release

Source: jig's hubnode session on Windows / 2026-12-02 / the owner asked for it (staged as feedback-jig-2026-12-02-rig-hides-unbuilt-released-spec.md): "Rig doesn't list `hubnode-guardrails`. It skips any spec that was in the last release, even an unbuilt one."

## Why
1. Why isn't it listed? `waiting_specs` drops every spec the newest release tag holds.
2. Why drop those? When that was written (v0.14.0), built specs stayed in the tree, some with no note. The tag hid them.
3. Why does that fail now? Since v0.16.0 a merge removes a built spec, so what a release still holds is mostly unbuilt.

## Givens
- [seen] On trunk at e6796fa, `jig rig` doesn't list `hubnode-guardrails`. No job is open, and no handoff note's `Spec:` line names it.
- [seen] v0.17.0, v0.17.1, v0.18.0 and v0.19.0 all hold that spec, at 0.17's path. `exists_at` reads that path too.
- [seen] Throwaway repo, the same spec before and after `git tag v0.1.0`: `jig rig` lists it before and not after.
- [seen] There, a new spec with the same Touches: `jig consolidate` says nothing overlaps, and `jig open` opens it. With the tag test removed, `consolidate` lists the pair and `open` refuses.
- [seen] v0.16.0 to v0.19.0 hold 10 different specs of this repo. At each tag no note named them. Two got a note later, `hubnode-guardrails` is still here, and the other seven were folded into the staged plan or dropped. The log shows none that was built and left with no note.
- [seen] Before that, this repo did have built specs with no note: 17, named by no note. On 2026-11-23 the owner had them checked and deleted ("Remove all 17").
- [seen] A plain spec's deletion commits with no refusal. A held one's is refused until `jig roadmap unhold`, and the hook says so.
- [seen] A finished spec whose note gives only its file name (`Spec: bare.md`) is listed both as ready to start and as finished. The tag hides that today; removing the tag test alone brings it back.
- [seen] The report says holding the spec in a scope wouldn't list it. It would: in a copy of this repo with the spec held in `1.0.0/build`, today's `jig rig` offers it as the next step. A No phase spec is offered too.
- [seen] The rule is written in `rules-jobs.md` (Overlapping specs), and the smoke asserts it (`sec_consolidate`: "a spec the newest release holds … isn't waiting").
- [assumed] How many built specs with no note other repos still hold. Not counted. The fix doesn't depend on it: each is shown once, labelled, and one deletion ends it.

## One layer up
- The roadmap (`entry_states`) asks whether a landed note finishes the spec, and never looks at the tag. So the same spec reads *waiting* there and is missing from `jig rig`.
- `finished_specs` uses the same test, through `note_for`, which takes a path or a bare file name. `waiting_specs` is the only reader that uses the tag, and the only one that takes the full path alone.
- Deleting is already how a built spec leaves: a merge and `jig rig --close` both do it. So an old built spec needs no new mark.

## Correction
A correction: the tag test goes, because being in a release never showed that work was done. A spec waits until a note names it, a job takes it, or it is deleted. A spec the newest release holds says so where it is listed, so an old built one isn't started again by mistake.

## Intent
A spec nobody has built is still offered after a release. One that was built with no note is easy to spot, and deleting it ends the question.

## Done when
- [ ] Smoke: a spec with no note, then a release tag. `jig rig` lists it under Can start now, and `jig rig --json` has it as an item.
- [ ] Smoke: that spec and a new one with the same Touches: `jig consolidate` lists the pair, and `jig open` refuses the new one.
- [ ] Smoke: that spec's line in `jig rig` ends `in v0.1.0, and no handoff note names it: if it was built, delete it`. A spec newer than the release has no such words.
- [ ] Smoke: `group_refusal`'s text names the third answer, deleting a spec that was already built. After that deletion is committed, `jig open` opens the other spec.
- [ ] Smoke: a spec a landed note names, by path or by bare file name, isn't waiting, before and after a release. Nothing is both ready and finished.
- [ ] Smoke: a spec of an open job, a `Bug-for:` spec and a claim's or withdrawn move's spec still aren't listed after a release.
- [ ] The smoke case that asserts the old rule now asserts the new one. Later cases in its section don't count specs left from before the tag.
- [ ] The original symptom is gone: on the jig repo `jig rig` lists `hubnode-guardrails`, unless a job has taken it or it has closed.
- [ ] `rules-jobs.md` (Overlapping specs), `rules-workflow.md` (the ready spec) and the `waiting_specs` docstring say the new rule, with no mention of a release in what makes a spec wait.
- [ ] `plugin/skills/rig/SKILL.md` says the label is shown with the item, and the owner is asked whether it was built before it is opened.
- [ ] `jig rig` makes no more git calls per spec than before.
- [ ] `CHANGELOG.md` has a line under Unreleased, saying the first `jig rig` after the update may list old specs.
- [ ] The check and the touched smoke sections pass.

## Out of scope
- A mark that says "this old spec was built": deleting it already says so, and git keeps the text.
- A step in `jig update` that lists old specs: `jig rig` and `jig open` already name each one, when it matters.
- Holding `hubnode-guardrails` in `1.0.0/build`, or giving it a `Build after` line: this repo's plan, so the owner's word, and not needed for this fix.
- A spec whose only notes are partial and whose job has merged: `jig rig` doesn't list it, before or after this fix. `rules-workflow.md` calls it in flight on purpose, so changing it is the owner's question, not this bug.

## Touches
- `plugin/templates/jig/jig.py`: `waiting_specs`, `group_refusal`, `rig_items` and rig's printed line
- `plugin/templates/jig/process/rules/rules-jobs.md`
- `plugin/templates/jig/process/rules/rules-workflow.md`
- `plugin/skills/rig/SKILL.md`
- `tests/smoke.sh`
- `CHANGELOG.md`

## Alternatives considered
- The report's fix, a "built" mark plus a `jig update` step: rejected because deleting the spec does the same with nothing new to keep — this reason is [seen].
- Remove the tag test and nothing else: rejected because a finished spec named by its bare file name is then both ready and finished, and an old built spec looks like new work — this reason is [seen].
- Keep the tag test and exempt specs the roadmap holds: rejected because a spec no scope holds stays hidden, and `jig open` still misses its overlaps — this reason is [seen].
- List such specs as open questions, outside Can start now: rejected because most are plain unbuilt specs that can start, and `jig open` would need a second list — this reason is [seen] for the count, [assumed] for the second list.

## Decisions
- The owner, 2026-12-03: "delete old built plans in every repo, as they show up".
- The owner, 2026-12-03: "build the two rig fixes as one job, then the update fix as its own".
- A built spec with no note is deleted, as the owner chose for this repo's 17 on 2026-11-23. Whether that is the rule for every repo is the owner's yes when this is proposed.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
