---
id: 01MA26XHW580XG3RMR4066R23N
target: jig
kind: feature-request
change: new
destination: .jig/project/specs/walkthrough.md
source: the owner, jig hubnode session, 2026-12-15
---
# walkthrough: `/jig:walkthrough` turns a list of steps into one step at a time, with two buttons

Source: the owner, 2026-12-15: "/jig:stage a feature request to make a /jig:walkthrough command that I can call when a session asks me to do a bunch of steps and I want to turn that into a turn based walkthrough with 2 buttons: one that confirms the step and calls the next, and one that denies it and waits for me to say what happened"
Source: the owner, 2026-12-25, on the hubnode's answers to the four questions the request left open (Decisions): "perfect, write it and move it into this next wave"

## Intent
When a session hands the owner several steps to do, `/jig:walkthrough` shows them one at a time. Each step has two buttons: one says it is done and brings the next step, the other says it didn't work and waits for the owner to say what happened.

## Done when
- [ ] `plugin/skills/walkthrough/SKILL.md` exists, is a skill and nothing else (no line in `jig.py`), and says it runs only when the owner calls it.
- [ ] It takes the steps from the session's last message that lists steps for the owner, and runs in that session. With no such message, it says so and asks for the steps.
- [ ] Each turn shows one step and nothing of the later ones: its number and the total ("Step 2 of 5"), what to do, and how the owner can tell it worked where the list says so. A shell command is in a code block of its own.
- [ ] Each step has two buttons, "Done, next step" and "It didn't work", and the session waits for the answer.
- [ ] On "Done, next step", the next step is shown in the same turn.
- [ ] On "It didn't work", the session asks what happened and waits. From the owner's answer it revises the steps that are left, says in one line what changed, and goes on from the first of them: the same step again, a changed one or a new one.
- [ ] After the last step it ends with a short summary: the steps done, any that failed and what replaced them, and anything still open. The owner can stop early in their own words and gets the same summary.
- [ ] Where the host has no buttons, the step ends with one line naming the two answers in text, and either is read the same way.
- [ ] The skill says that "Done, next step" means the step is done and is never the owner's word for a merge, push, release, publish or config change.
- [ ] `/jig:help` names it, `docs/commands.md` has its line and its inventory row, and `CHANGELOG.md` has its line under Unreleased.
- [ ] A smoke section `walkthrough` checks the skill's two button labels, its text form and its owner-only-by-call line; `help` still passes.
- [ ] The handoff note shows one run written out in the text form: three steps, the second denied, the rest revised, the summary.
- [ ] `marketing/FEATURES.md` has its row (sent to the hubnode, who adds it).

## Out of scope
- Doing the steps for the owner: they are the owner's, and the session that listed them decided so.
- Saving a walkthrough as a page or a file: written guides have a home already (`rules-docs.md`).
- Starting one unasked: the owner asked for a command they call.

## Touches
- `plugin/skills/walkthrough/SKILL.md` (new)
- `plugin/skills/help/SKILL.md`
- `docs/commands.md`
- `tests/smoke.sh`
- `CHANGELOG.md`

## Alternatives considered
- A new `jig` command that stores the list and its place in it: rejected because nothing outlives the conversation, and the steps need a model to revise them. Reason is [seen]: `docs/commands.md` says a command needs no judgment and a skill does.
- All the steps on one card, ticked off: rejected because the owner asked for "turn based". Reason is [seen].

## Decisions
The hubnode's answers to the request's open questions, which the owner approved on 2026-12-25:
- The steps come from the session's last message, and the walkthrough runs in that same session.
- After a deny, the owner says what happened and the session revises the steps that are left.
- It ends with a short summary.
- Where buttons can't be drawn, the owner answers in text.

Filled in by the hubnode:
- Interpreted: where the host has a question tool whose buttons answer at once, use it, so one press "calls the next", in the owner's words. A drawn card is the second choice: its button only fills the reply box, and the owner has to press Enter. Text is the third.
- Interpreted: the model may load it, as with `/jig:decide`, but only on the owner's call. It changes nothing in a repo, so it isn't one of the user-only skills the smoke pins.
- Interpreted: the button labels are as written above. They say what each press means without the step beside them.
- Interpreted: the skill stays under 60 lines. It needs no card template of its own.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
