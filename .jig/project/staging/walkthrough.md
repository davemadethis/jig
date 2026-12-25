---
id: 01MA26XHW580XG3RMR4066R23N
target: jig
kind: feature-request
change: new
destination: a new command, /jig:walkthrough
source: the owner, jig hubnode session, 2026-12-15
---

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
