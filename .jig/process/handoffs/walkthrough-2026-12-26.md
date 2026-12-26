# Handoff: walkthrough

Commit: b65c4252b2210a2c1a352f0385ecb42b359fa680
Date: 2026-12-26
Spec: .jig/project/specs/walkthrough.md
Id: 01MA26XHW580XG3RMR4066R23N
Replaces: .jig/process/handoffs/walkthrough-2026-12-25.md
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`/jig:walkthrough`: a skill of 52 lines that shows the owner the steps a session just listed, one
at a time, each with "Done, next step" and "It didn't work", and ends with a short summary. It
prefers a question tool whose buttons answer at once, then a drawn card, then one line of text.
No line of `jig.py` changed.

## Done-when evidence
- The skill exists, is a skill only, and runs on the owner's call: `plugin/skills/walkthrough/SKILL.md`, its description and lead; `git diff --stat main...b65c4252` names no `jig.py`.
- Where the steps come from, and none found: The steps.
- One step a turn, its number and total, the command block, the sign it worked: One step a turn.
- Two buttons, and the wait: One step a turn.
- "Done, next step" shows the next in the same turn, and is never the owner's word for a merge, push, release, publish or config change: The answers.
- "It didn't work" asks, waits, revises, says what changed: The answers.
- The summary, and stopping early: The end.
- The text form: One step a turn, item 3.
- Help, docs and changelog: `/jig:help` part 2, `docs/commands.md` (Day to day, and the inventory row), `CHANGELOG.md` under Unreleased.
- The `marketing/FEATURES.md` row: the hubnode says it is in.
- Test sections run, all on the synced commit: `walkthrough`, `help`, `slash_names`, `wave`, `entries`, `repo_waits`, `update`, `folders`, `feedback`, `hardware`.
- Not run, because trunk no longer has them, though the systems map still lists them for the commands docs: `update_per_file`, `init_old_board`, `tests/redocument-fixture.sh`.

```
$ python3 .jig/jig.py queue -- .jig/process/scripts/check.sh      (at b65c4252; the plugin validator is in it; it prints nothing when it passes)
check rc 0
$ python3 .jig/jig.py queue -- bash tests/smoke.sh walkthrough help slash_names wave entries repo_waits      (94 PASS, 0 FAIL; this job's lines)
PASS  help: /jig:help names every skill the plugin ships, and none that doesn't exist
PASS  help: the person-only list is the skills the specs name
PASS  help: an agent may start it (no disable-model-invocation), and it names the commands it reads with
PASS  help: a help that drops a typed skill fails the check, naming it
PASS  help: a help naming a skill that doesn't exist (an old role skill) fails the check, naming it
PASS  walkthrough: the skill names its two buttons
PASS  walkthrough: with no buttons, a step ends with one line naming both answers
PASS  walkthrough: it runs only when the owner calls it
PASS  isolation: no section wrote jig's user files outside its own folder
smoke A rc 0
$ python3 .jig/jig.py queue -- bash tests/smoke.sh update folders feedback hardware      (83 PASS, 0 FAIL)
smoke B rc 0
```

One run in the text form. The worker wrote it out by following the skill, as an example; it is not
a transcript of a session with the owner. The session had listed three steps: install the command-line
tool, sign in, turn on two-factor sign-in.

```
Owner:   /jig:walkthrough

Session: Step 1 of 3
         Install the command-line tool:
             brew install widget-cli
         It worked if `widget --version` prints a version.
         Reply "Done, next step" or "It didn't work".

Owner:   Done, next step

Session: Step 2 of 3
         Sign in:
             widget login
         It worked if it prints "signed in".
         Reply "Done, next step" or "It didn't work".

Owner:   It didn't work

Session: What happened?

Owner:   it says my account needs two-factor sign-in turned on first

Session: Changed: two-factor sign-in now comes before signing in.
         Step 2 of 3
         Turn on two-factor sign-in on the account's Security page.
         It worked if the page shows it as on.
         Reply "Done, next step" or "It didn't work".

Owner:   done

Session: Step 3 of 3
         Sign in again:
             widget login
         It worked if it prints "signed in".
         Reply "Done, next step" or "It didn't work".

Owner:   Done, next step

Session: That was the last step.
         Done: the tool is installed, two-factor sign-in is on, you are signed in.
         Failed: signing in the first time; replaced by turning on two-factor first, then
         signing in again.
         Still open: nothing.
```

## Review
Round 1, review-work main...0510c20a: 0 blocking; taken: 1 should-fix, 2 optional; deferred: 0.
- Should-fix: the question tool's text left out how to tell the step worked. It now holds the whole step.
- Optional: a question about the step was treated as an unclear reply. It is now answered, and the same step offered again.
- Optional: "ask what happened" didn't say to ask in plain text. It does now.
- Scope question: the description also allowed a plain-words request, and the body didn't. Cut from the description, as the spec's Decisions say "only on the owner's call".

Round 2, review-change 0510c20a..26dbbfb4: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0.

Round 3, review-change of the hand-resolved sync b65c4252: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0.
The conflicts were in `docs/commands.md`, `plugin/skills/help/SKILL.md` and `tests/smoke.sh`: each is trunk's text plus this job's one entry.

## Fold-in
- [x] docs/commands.md — updated: the skill's line under Day to day and its inventory row   (2 files)

## Shared files changed
- `plugin/skills/help/SKILL.md`: one entry in part 2, which must name every skill.
- `tests/smoke.sh`: the new section `walkthrough` and its name in `UNITS`; no existing case changed.
- `CHANGELOG.md`: one line under Unreleased, Added.
- `docs/commands.md` (common): the line and the row above.

## Test by hand
In a session that has just listed several steps for you, type `/jig:walkthrough`. Watch that one
step shows with two buttons, that "Done, next step" brings the next at once, and that "It didn't
work" asks what happened and changes the steps left. No live session has tried it yet, so the
buttons themselves are untested.

## Left
Nothing on this job.
