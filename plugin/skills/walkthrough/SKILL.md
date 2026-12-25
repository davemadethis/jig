---
name: walkthrough
description: Turn the steps a session just handed the owner into a walkthrough - one step at a time, with two buttons, "Done, next step" and "It didn't work" - and revise the steps left when one fails. Use only when the owner calls /jig:walkthrough or asks for one in plain words; never start one unasked.
---

The steps are the owner's to do. This skill shows them one at a time, waits after each, and
changes nothing itself. It runs only when the owner calls it: a session that lists steps never
starts one on its own.

## The steps

Take them from this session's last message that lists steps for the owner, and run here, in the
same session. With no such message, say so and ask for the steps.

## One step a turn

Show one step and nothing of the later ones:

- its number and the total: "Step 2 of 5";
- what to do, with a shell command in a code block of its own;
- how the owner can tell it worked, where the list says so. Never make up a sign it doesn't give.

Then offer two buttons, **Done, next step** and **It didn't work**, and wait for the answer. Use
the first of these the host has:

1. **A question tool whose buttons answer at once**, so one press brings the next step. The
   question says the step's number and what to do, since the host may cover the message above it.
2. **A drawn card.** Its buttons only fill the reply box, with the step's number and the label,
   so the card says to press Enter.
3. **Text.** The step ends with one line: `Reply "Done, next step" or "It didn't work".`

The owner's own words are read the same way ("done", "that failed"). A closed question or an
unclear reply is neither answer: ask which it is, and stay on the step.

## The answers

- **Done, next step:** show the next step in the same turn. It means this step is done and
  nothing more: it is never the owner's word for a merge, push, release, publish or config change.
- **It didn't work:** ask what happened, and wait. If the reply already says, don't ask again. From
  the owner's answer, revise the steps that are left, say in one line what changed, and go on from
  the first of them: the same step again, a changed one or a new one. It takes the failed step's
  number, and the total is counted again.

## The end

After the last step, or when the owner stops early in their own words, end with a short summary:

- the steps done;
- any that failed, and what replaced each;
- anything still open, the steps not reached included.
