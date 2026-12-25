---
id: 01MA26XHW580XG3RMR4066R23N
target: jig
kind: feature-request
change: new
destination: .jig/project/specs/walkthrough.md
source: the owner, jig hubnode session, 2026-12-15
---
# walkthrough

The owner, 2026-12-15: "/jig:stage a feature request to make a /jig:walkthrough command that I can call when a session asks me to do a bunch of steps and I want to turn that into a turn based walkthrough with 2 buttons: one that confirms the step and calls the next, and one that denies it and waits for me to say what happened"

The request names no roadmap scope.

The hubnode notes, for whoever drafts it:
- No spec covers this today. The nearest are `cross-system-guides` (held in No phase, which gives written walkthrough pages a home: documentation, not a command) and `/jig:help` (lists commands, steps through nothing).
- The staged report `feedback-2026-12-14-no-home-for-owner-notes.md` is about a list of steps only the owner can take, which landed as an untracked file at a repo's root because jig has no place for notes to the owner. The owner did not tie the two; the hubnode does.

Open, for the owner when it is drafted:
- Where the steps come from: the asking session's last message, something pasted, or a file.
- Whether the walkthrough runs in the session that asked or in another one.
- What happens after the deny button once the owner says what happened: retry the step, revise the list, hand back to the session, or stop.
- What happens at the end of the list.
- How the two buttons are drawn, and the form where the host can't draw buttons.

## Intent
One or two sentences. What should be true when this is done that isn't true now.

## Done when
- [ ] observable check 1 (a test, a command output, a thing on screen)
- [ ] observable check 2

## Out of scope
<!-- Work nothing will do, or work another named spec, job or repo does, each with why. Out of
     scope never defers: this section closes with the spec. Work worth building later goes
     onto the roadmap as a scope or a held staged doc on the owner's word, and stays there
     until a spec takes its place. -->
- what this task deliberately does not touch

## Touches
<!-- A spec that changes what a record is lists each command that reads or writes it, each with
     a Done when line. -->
- files / modules expected to change

## Alternatives considered
<!-- Required for any fix. Proof you looked one layer up. -->
- <sibling path or correction> — rejected because <reason> — reason is [seen|assumed]

## Decisions
- anything chosen during the work that someone would ask "why?" about later

## Roles
<!-- `python3 .jig/jig.py roles`'s output when this spec was written, as printed. The
     repo's settings, not this task's: never edit a role here. -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
