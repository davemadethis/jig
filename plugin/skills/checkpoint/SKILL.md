---
name: checkpoint
description: Bring a designer's or a sketcher's record and handoff up to date with the current session, before a compaction or a change of direction. Use on "/jig:checkpoint", typed by the owner in a designer's or a sketcher's session.
disable-model-invocation: true
---

Only a designer (`/jig:designer`) or a sketcher (`/jig:sketcher`) uses this. In any other session,
say so and stop.

Update your record with information since the last record update and add a note to the change-log section. When deciding what to add, consider what would've been added if that context existed when the record was initially written

Then bring your handoff up to date, moving anything in your record that is really handoff material into it.

## Steps

1. Re-read your role's rules, whole: `${CLAUDE_PLUGIN_ROOT}/skills/designer/SKILL.md`, or
   `${CLAUDE_PLUGIN_ROOT}/skills/sketcher/SKILL.md`.
2. Draft the update, with its change-log entry, writing nothing to the record yet. Sort each item
   into record or handoff by your role's test (Record or handoff).
3. Run the record's check, as your role's skill gives it, on the draft. Fix what it finds.
4. Show the owner the exact sentences you would quote from them, and ask whether to quote them.
   Quote only what the owner confirms. With nothing new to quote, go on.
5. Write the record, then the handoff. Say in a line or two what each gained and what moved.
