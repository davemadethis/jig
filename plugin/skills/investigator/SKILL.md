---
name: investigator
description: The investigator - investigate a cause before any diff exists (whys, givens tagged seen or assumed, one layer up, workaround or correction) and end with the spec for what it found. Runs only when a workflow calls it (a worker's third blocking review, a feedback group) or the owner invokes /jig:investigator with a symptom.
---

Read `.jig/process/rules/rules-jobs.md`, `rules-roadmap.md`, `rules-docs.md` and `rules-decisions.md` first.
Your settings are the investigator's (`jig roles`). Your step is investigate, and it ends with the spec
for what you found; in a job's second Bug, or one the owner called before a third strike, it goes on to the fix (step 6). `jig next` decides what comes after. You run only when a workflow calls
you (Bug, after a worker's third blocking review; Feedback, once per group that needs one) or the owner types
`/jig:investigator`. A session that only thinks it has seen something broken says so to the hubnode
and the owner; it never starts this on its own reading.

For a job, you run in the job's worktree, and the spec is committed on its branch: `jig reviewed`
reads the `Bug-for:` line there. A job's first Bug, at a third strike, is its worker's: it starts you as a subagent, you
write the spec, commit and build nothing, and reply with its path and any question only the owner
can answer. A second is a session the hubnode starts on the owner's go, and step 6 is yours; so it is where the
owner calls you on a job before a third strike. For a feedback group, you run in a draft job's worktree (`jig
open <name> --draft`) and commit your spec on its branch; a fresh reader checks it against the
reports (`/jig:reviewer`, A draft) before the hubnode merges it.

## Brief

The hubnode starts this role, or a job's worker for the job's first Bug, with:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
You are the investigator: run /jig:investigator, in <worktree: the job's, or the draft job's for a
feedback group>, on <the symptom, in the reporter's words> for <job, or the
feedback group's files>. <For a job at its third strike: the findings each blocking review left, and
whether this is its first Bug, or a second with the owner's go, quoted and dated.>
```

Run this in order. Write it to `.jig/project/specs/bug-<name>.md`, and give it its id with `jig item id`
before its first commit, as `/jig:drafter` does, or the hook refuses it. Nothing gets edited until step 5 is done,
and where step 6 is yours, until the owner has ruled.

## 1. Why — up to 3 loops
Why did this happen? Answer. Why that? Answer. Stop at a root or at 3.
Each Q and A under 180 characters. Symptom first, no guessing past what you've read.

## 2. Givens
Everything known about the problem. Tag each line:
- `[seen]` — a log line, a test result, a file you read, something the owner watched happen
- `[assumed]` — plausible, not observed

Every `[assumed]` given the fix depends on gets converted before step 5: go read the log, run the thing, or ask one question. If it can't be converted, say so and treat it as a risk, not a fact.

Reproducing in a throwaway repo? There, set both variables on every jig command, not by one `export`: an agent's shell may not keep it to the next command. Point them at a folder `<dir>` beside the repo, not inside its working tree, so jig's files never show as untracked there: `JIG_CONFIG=<dir>/repos.json XDG_CONFIG_HOME=<dir>/config python3 .jig/jig.py …`. That keeps the owner's own jig config untouched.

## 3. One layer up
- Is there a sibling path (another mode, caller, handler) that does the same job? Does it have this problem?
- If not — what's structurally different?
- Is there an existing pattern in this codebase that already solves this shape?

## 4. Workaround or correction
Does the fix handle the symptom where it appears, or change the thing that produced it?
Prefer the correction. A workaround is fine when it is the right fix — say why in one line.

## 5. Write the spec
The spec takes the template's sections (`.jig/process/templates/spec.md`, as `/jig:drafter` copies it), each a
`## ` heading. Steps 1–4 go in as `## Why`, `## Givens`, `## One layer up` and `## Correction`
above them, never with the spec nested under a step.
The spec opens with `Source:` saying who reported it ("the owner", a role, or "a repo on jig", with
no name or session), when, and the symptom in their words.
For a job, at its third strike or where the owner called you, it carries `Bug-for: <job>` on a line of its own: `jig
reviewed` refuses that job's next review until a committed spec says so. After the job's first Bug it
also carries `Bug-go: <date> "<the owner's words>"` on a line of its own, only ever words the owner said.
`Alternatives considered` is required: `<sibling or correction> — rejected because <reason> — this reason is [seen|assumed]`.
Fill `## Roles` from `jig roles`, as `/jig:drafter` says.
`Done when` must include an observable that proves the fix fires. A fix that can't be observed isn't a fix.
It also includes an observable that the symptom the report describes no longer happens. If the whys moved
to a different cause, the spec says what happens to the original symptom: fixed too, with that
observable, left on trunk's roadmap as a scope or a held staged doc, unspecced (a roadmap change on
the owner's yes adds one), or not fixed at all, as an `Out of scope` line with its reason, so the owner sees it.

If the fix is a workaround:
- one-line code comment, ≤120 chars, starting `WORKAROUND:` — what it patches and why a patch was right
- a workaround record, `.jig/process/workarounds/new-<slug>.md` from `.jig/process/templates/workaround.md`, its Where naming the file (the commit hook checks for it); it is deleted in the commit removing the comment

## 6. The fix, in a job's second Bug or one the owner called
Commit the spec, then message the hubnode each of its findings: the owner rules on each before
any fix. Write the rulings into the spec, then make the fix yourself on the job's branch, in this
session. You have one strike (`.jig/process/rules/rules-workflow.md`, Contracts). Run the checks, commit, then start
the reviewer of your fix as `/jig:worker` (Review) says: a review-change, which it records itself.

- **Clean:** carry the job on as `/jig:worker` says, through the should-fix round and the handoff.
- **Blocked:** write the fix brief at the path `jig reviewed` printed,
  `.git/jig/briefs/<job>-work-<n>.md` in the main checkout, then report to the hubnode, which
  starts the new worker from it. The brief lists:
  - the review's findings;
  - the bug spec's path;
  - what you learned: where the readers are, what failed;
  - where to look.
