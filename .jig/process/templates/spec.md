# <task name>

Source: <"the owner", or the role that reported it, and the date, never a person's name or a session; for a bug, the symptom in their words>
<!-- A line of its own here, `Scope: <phase>/<scope>`, naming the scope that holds this spec
     (`No phase` for No phase's list). No holder: no line. The line and the scope's `holds`
     say one thing: `jig roadmap hold` holds it, and the hook refuses one its scope doesn't hold. A spec builds
     what it builds: the scope's other entries, and its text, stay where they are. -->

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
