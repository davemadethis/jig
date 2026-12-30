---
name: walkthrough
description: Turn the steps a session just handed the owner into a walkthrough - one step at a time, with two buttons, "Done, next step" and "It didn't work" - and revise the steps left when one fails. Use only when the owner calls /jig:walkthrough; never start one unasked.
disable-model-invocation: true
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
   question holds the whole step (its number and the total, what to do, how to tell it worked),
   since the host may cover the message above it.
2. **A drawn card.** Its buttons only fill the reply box, with the step's number and the label,
   so the card says to press Enter.
3. **Text.** The step ends with one line: `Reply "Done, next step" or "It didn't work".`

The owner's own words are read the same way ("done", "that failed"). A question about the step is
neither answer: reply to it, then offer the same step again. If the owner closes the buttons or the
reply is unclear, ask which answer it is, and stay on the step.

## The answers

- **Done, next step:** show the next step in the same turn. It means this step is done and
  nothing more: it is never the owner's word for a merge, push, release, publish, drop or config
  change.
- **It didn't work:** ask what happened, in plain text with no buttons, and wait for the owner's
  own words. If the reply already says, don't ask again. From the answer, revise the steps that are
  left, say in one line what changed, and go on from the first of them: the same step again, a
  changed one or a new one. It takes the failed step's number, and the total is counted again.

## The end

After the last step, or when the owner stops early in their own words, end with a short summary:

- the steps done;
- any that failed, and what replaced each;
- anything still open, the steps not reached included.
