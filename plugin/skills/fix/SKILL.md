---
name: fix
description: In the jig repo, start the Feedback workflow on the reports other repos staged - group them by root cause, sort each group (an obvious flaw goes straight into a spec, the rest to the investigator against jig's own code), and turn each into a spec, a drop with its reason shown, or a note of what's missing. Use on "fix the feedback", or when jig staging lists feedback.
---

An entry point: the hubnode runs it to start Feedback, by hand or from `/jig:rig`, which in the
jig repo starts it on each staged report no fix is already working on. The order of its steps is `jig flows`'
(Feedback), not this page's; what each step needs from the reports is below. The grouping and
the sort are the drafter's, each investigated group's investigation and its spec the
investigator's, and the jobs that follow are Job's. The roles' settings are `jig roles`'s; the
hubnode starts each from its skill's brief, with the reports' paths. The grouping and each
group's investigation build nothing, so each runs in a draft job (`jig open <name> --draft`):
its session commits on the job's branch, a fresh reader checks what it wrote against the
reports (`/jig:reviewer`, A draft), and `jig merge` lands it on the owner's word or a live grant's.

Run this in the jig repo only: its `.jig/jig.py`, rulesets and skills are the code under
investigation. Elsewhere, stop and say where to run it. If `jig staging` refuses
`kind: feedback`, this repo's installed `.jig/` predates it: run `/jig:update` first.

- **Grouping** (the drafter's group step, `/jig:drafter` Merge). `python3 .jig/jig.py staging` lists what's
  staged, and the `feedback/` folder beside your repos list too. Read every file whose kind
  is `feedback` and whose `target:` is jig. Another tool's report stays where
  it waits, neither grouped nor dropped. Group those that look like one root cause; a report with two unrelated
  issues joins two groups.
- **Sorting** (the drafter, once, right after grouping). Each group is one of four:
  - **obvious flaw**: jig doesn't do what its own rules, docs, skills or a command's help say
    it does. You reproduced it here, or read its cause in the code at trunk, tagged `[seen]`,
    and one fix plainly follows from what jig promises. Nothing jig promises changes.
  - **needs an investigator**: anything else. The cause isn't seen, more than one fix is
    plausible, the fix would change what a rule promises, or the report asks for behaviour jig
    never promised. Not sure a group is obvious? It needs an investigator.
  - **already fixed**: a commit on trunk removed the cause. Name the commit.
  - **too specific**: by General?, below.

  Where each goes:
  - an obvious flaw goes into a spec no job has opened yet, when its Touches already cover the
    fix: add the report's `Source:` line (as below) and a Done when item. Otherwise it goes into
    the round's one fix spec, `.jig/project/specs/fix-<date>.md`, or `fix-<date>-2.md` and up when a spec
    already has that name, with one Done when item and one `Source:` line per flaw. An open job's spec takes nothing: it changes only by its own amendment. Once the
    spec is merged, `jig item join` each report into it, as for a correction below.
  - a group that needs an investigator goes to Investigating.
  - already fixed and too specific are dropped, as in Deciding.
- **Investigating** (the investigator, `/jig:investigator`, one per group that needs one) against jig's own code
  (`plugin/`). The reporters' givens are inputs: tag one `[seen]` only once you've reproduced it here, else `[assumed]`.
  Note each report's `jig_version`: the bug may be in an older copy than this one.
- **General?** (the drafter, sorting, and the investigator, before its spec) Picture another repo using the same feature the way its rulesets describe
  it, run by people and agents making ordinary mistakes. It could be a regular repo, a
  pararepo or a metarepo, whichever applies. Is solving this problem likely to lead to a
  general improvement for that repo, too? If so, it's worth keeping; if not, it might be
  overfit to one example. The solution is definitely not worth implementing if the problem
  only appears for a repo that wants more than the rulesets promise (like a stricter
  guarantee, or a policy or tool of its own) or if someone would have to be working
  against jig on purpose to trigger it. If the fix is too specific, then: drop it, say what
  jig does promise, and suggest how the reporting repo can meet its stricter need itself.
- **Deciding** by General?, then by `/jig:investigator`'s fourth step:
  - **too specific** (General?): `jig staging drop <file>`, saying General?'s reason and
    suggestion.
  - **a correction**: the investigator's own spec is the group's spec (there is no second one):
    write it in the specs folder. It carries the line `Source: <source>: <symptom>`
    for every report in the group, the symptom copied from the report in its words, with
    "a repo on jig" for the reporting repo's name and "a session" for a session's. The report's
    `from:` is for the answer to it and goes into no spec or commit. Once every group's spec is
    written and merged, for each group, `jig item join <each report's id> --into <its spec>` in
    the trunk checkout, which names every report's id on the spec's `joined-from:` line and ends the
    reports, the roadmap's entries and waits following.
  - **a workaround for one repo** (`/jig:investigator` step 4): `jig staging drop <file>`, saying why and what that repo
    should do instead.
  - **already fixed**: `jig staging drop <file>`, naming the commit that fixed it.
  - **can't reproduce**: leave it staged, and say what's missing to reproduce it. Store that
    as its end: `jig rig --store-put <path>` with `{"call": "concluded", "about": "<what's
    missing>"}`, so `/jig:rig` stops listing it as running and puts it to the owner.
- **Showing** each decision as you make it: the group, the reports in it, its sort or decision
  and its one-line reason. Don't wait for the owner between reports. A drop records nothing, so its
  reason lives only in what you show: the owner overrules it from there. An obvious flaw the
  owner doubts goes to an investigator.

Every drop gives its reason as you make it. Nothing here edits the reporting repo: it gets
the fix through `/jig:update`.
