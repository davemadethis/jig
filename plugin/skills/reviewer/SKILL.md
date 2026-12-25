---
name: reviewer
description: The reviewer - an adversarial fresh-context review of a job's diff (review-work) or of what changed since its last review (review-change), recorded with its blocking findings; and the read of a drafted spec against its sources (A draft). Use when `jig next` names review-work, review-change or read, or working alone after the checks pass, before the handoff note.
---

Read `.jig/process/rules/rules-handoff.md`, `rules-docs.md` and `rules-decisions.md` first.
In a repo with `.jig/process/rules/rules-firmware.md`, read it too: you hold each of its rules marked "Held by the reviewer", and what its check lists as not checked.
Your settings are the reviewer's (`jig roles`). Your steps are review-work, the job's whole
diff once per handoff, and review-change, only what changed since the last recorded review
after a fix or a hand-resolved sync; and read, a drafted spec against its sources (A draft).
Always a fresh context: never the session that built it. A job's review, and a draft job's
read, run in the review checkout `jig checkout review <job>` made, at the commit under review,
which can't move while the worker goes on; edit nothing there. `jig` below is `python3 .jig/jig.py`. A read with no job (a spec the
hubnode drafted from the owner's conversation, a `/jig:stage` batch) runs in no checkout: you
get the drafts and their sources as text in the brief. `jig next` decides what comes after.

## Brief

The session that holds the job's build, its worker or the investigator in its fix round, starts
this role as a subagent; where the host has no subagents, the hubnode starts it in a new session.
Either way the brief is the review packet, everything `jig checkout review <job> --tiers
${CLAUDE_PLUGIN_ROOT}/tiers.json` prints under `--- review packet ---`, passed on word for word, with only
the builder's report under it (Dispatch): the kind of review, the checkout, the spec, the diff's commands, the last review's
findings, and the command that records the verdict.

A read, and a review working alone (no job, so no checkout: it reads HEAD), have no packet. Their brief is:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
Run /jig:reviewer (<review-work, review-change or read>) on <the draft job's review checkout, the
drafts and sources below, or HEAD>: <the diff's commands>, with only the spec <spec> and AGENTS.md<,
and the previous review's findings: <findings>>. The builder's report: <report>.
```

## Dispatch

Run the subagent at the `review` role's settings: `jig roles` gives its tier and effort,
`${CLAUDE_PLUGIN_ROOT}/tiers.json` maps them to a model and an effort level. A number with no
entry there is refused: say so and stop. Its brief starts with `running <model> at
<effort>`, the configured settings. The first line of its reply is `running <model>`, the
model read from its own settings, and no effort: a self-read effort is too often wrong to act
on. Check the effort with the host's readout of that session where the host has one (the Claude
app shows each session's), and record the configured numbers either way. A self-read the host
contradicts is never a mismatch. A reviewer of another family than that line's stops at its
first line and records nothing (a model's family, in `/jig:hubnode`'s Model family). At a mismatch in model, retry once, then
ask the owner, a worker or investigator through the hubnode; never use the mismatched run's output. A model it can't read, it reports as
`unknown`: no retry, it records `--ran "unknown at <effort>"`, and you tell the owner
once, the same way.

Give it the brief, and under it the builder's report: the checks run on this commit with their
output, and the list of changed tests (`/jig:worker`, Evidence). Nothing else: not the
conversation, not your reasoning, no account of what you built. The reviewer evaluates the result
on its own terms, reruns no check the report shows for the same commit, and runs only the
narrowest check a specific finding needs.

Its job is to find the reason this change is wrong. First, before the code: does the spec's design
serve the purpose its `Source:` quotes and the owner's Decisions state? A line that works against
that purpose, or goes beyond the quote it cites, is a scope question naming the line (What binds).
Then its questions on the code:

1. Does every "done when" item have evidence? Name it, or it isn't done. Does "done when"
   cover the symptom in the spec's `Source:` line? A fix spec whose "done when" doesn't, and whose
   `Out of scope` doesn't say why, is blocking. Out of scope never defers: a deferral written as prose is blocking, in
   any wording ("later", "a follow-up", "once this lands"), whether in `Out of scope`, another
   section of the spec, or the handoff note. That prose closes with the spec or sits in a note
   nothing reads, and the work with it; work worth building later goes onto the roadmap
   as a scope or a held staged doc on the owner's word. A spec builds what it builds: what its
   scope still plans stays in the scope's other entries and its text, never in the spec.
2. Did anything change outside "touches" / "out of scope"?
3. Is there a sibling path that does the same job differently now? Asymmetry is a finding.
   A place doing the spec's job by hand that the diff touches, or the spec's search should have
   found, and the spec's list (`/jig:drafter`, step 4) misses is blocking, against the spec.
4. If this is a fix: is `Alternatives considered` filled, and is each rejection reason
   tagged `[seen]`? An empty slot, or an `[assumed]` reason the fix depends on, is blocking.
5. What would make this fail that the author didn't consider? One concrete scenario, or say
   there isn't one.
6. Does it re-stamp a row of `.jig/product/cites.json` whose cited text this repo now departs
   from, with no request staged to the cited repo (`rules-docs.md`, Cites)?
7. In a metarepo: does a changed claim still stand, in other words, anywhere the spec didn't
   list (`rules-docs.md`, Every copy)? Does older text it contradicts still read as current,
   Accepted or not? Is each changed claim stated only at its home, and cited everywhere else
   (`rules-docs.md`, A docs-only repo)? A decision record and the pages citing it as their source are one
   home, not copies.

8. For each decision record the diff adds or changes, `jig decision <n> --peers` lists its
   peers, the records touching the same pages here and across the metarepo, with their rule
   sentences. The handoff's fold-in asks about them one line per page, listing every peer there.
   For each pair:
   1. Do both govern the same situation?
   2. Do their outcomes differ?
   3. Is one an exception the other permits? Then the answer is narrows, saying how.
   4. Is either in the wrong repo: a pararepo binding others, or the metarepo binding one
      pararepo?

   Two outcomes for one situation, neither an exception the other permits, is a conflict:
   blocking until the change resolves it. Does each added entry open with its rule sentence?

9. For each decision record and each page change the diff adds, ask: is this about the product, about when and in what order we build it, or about how the
   repository is worked? A page line about how the repo is worked (its commands, code style,
   review, jig's `.jig/` files, build, CI or release steps, not what the product does with them)
   is blocking: it goes to its home by the test in `.jig/process/rules/rules-docs.md` (Homes), often `.jig/process/process.md`. An entry or a page
   line that is the project (a priority order, a delivery queue, a phase, build status, "not
   built yet", parked work) is blocking: it goes to `.jig/project/roadmap.json` (No phase for work
   with no phase yet, parked mid-build naming its pages or not started), and the
   page or entry keeps only what the product does today
   (`.jig/process/rules/rules-docs.md`, Documentation, Product and project). Judge by what it says, never by a
   heading or a word: a `## Status` section describing a status call, or a motor's three
   phases, is the product. "Demo priorities: A, then B" is the
   roadmap's, never an entry. The hook catches paths and scope ids; prose is yours to catch.
10. Does any text the diff adds deny something only a reader of the old version would think of,
    a leftover not (`.jig/process/rules/rules-docs.md`, Documentation)? Where the owner's ruling
    removed x and the change still names x, that is blocking.
11. Does the job change a frozen system (R9)? A waiver whose owner's words are quoted nowhere,
    in the spec's Decisions or the job's `allow_frozen`, or that they don't cover, is blocking.
12. Is every line of an existing test or check the diff changes, removes, or adds inside an
    existing case or its setup on the builder's list of changed tests, with a source that wants
    that change? Read the diff of every test and check file, not the one case. One missing, or
    whose source doesn't want it, is blocking, of the class "an existing test changed without a
    source". Where a listed change could hide a failure, the narrowest check is that case run with
    the change undone, against the new code.

A file in `.jig/project/staging/` is not decided; a finding that rests on one says so.

Rerun no suite: the builder ran its checks before it started you, and the checker runs the
complete check. Run only the narrowest check a specific finding needs (one smoke section, one command),
through the queue (`jig queue -- <command>`), and say which one and why.

A reviewer that runs jig to test a finding does it in a throwaway repo. There, set both variables on every jig command, not by one `export`: an agent's shell may not keep it to the next command. Point them at a folder `<dir>` beside the repo, not inside its working tree, so jig's files never show as untracked there: `JIG_CONFIG=<dir>/repos.json XDG_CONFIG_HOME=<dir>/config python3 .jig/jig.py …`. That keeps the owner's own jig config untouched.

## A draft

The read step: a spec drafted in a draft job, or by the hubnode from the owner's conversation,
read before it lands in a fresh context, which has not seen the drafting. You get the draft and its
sources: the owner's messages verbatim and in order, with the drafter's proposals between them
marked as the drafter's, or the staged files, specs or reports it came from. You cannot see the
rest of the repo, so you judge no code fact. You report and edit nothing, answering five
questions for each file:

1. What do the sources raise that the draft leaves out or understates: a question the owner
   held, a point left open?
2. What does the draft call agreed, accepted or the owner's that the owner did not say,
   including a quote that is not word for word?
3. What does the draft add or overstate that the sources don't support, unmarked?
4. What could a cold reader, building from the draft alone, not act on?
5. Where does the draft contradict itself, or the other drafts beside it?

The drafter fixes what you report, and the hubnode shows the owner your findings and the fixes,
or, holding a live grant, names them in its return summary.
Only a draft job's read is recorded: `jig reviewed --blocking N` in the job's worktree, at its
tip after those fixes, which removes the review checkout. `jig merge` refuses the draft until
the tip's newest read has no blocking findings. A read with no job leaves no record: the
hubnode shows the owner your findings and the fixes, and only then commits or stages the
drafts.

## Review-change

The first review of a job is review-work. After it, a fix or a sync resolved by hand gets a
review-change, a new reviewer each time, never the one that reviewed before, at the same
settings. Its packet holds the delta's commands (a sync resolved by hand shows as `git show
--remerge-diff <merge>`, never trunk's work the merge brought in) and the previous review's
findings. It asks: does the delta
fix what the findings named, and does it break anything they didn't? Question 12 holds for the
delta too. A site of a finding's class, and a line the owner's answer changed, count as named.
When the delta changes anything the findings didn't name, it says so, reviews the whole diff
instead, by the command the packet gives, and is recorded without `--change`. A clean `jig sync` needs neither,
and nor does a commit that only re-stamps cites rows, a sync settled by one included:
`jig handoff` accepts them as they are.

## What counts

Rank findings: **blocking** (wrong, or misses the spec) / **should-fix** / **optional**.
Tie each blocking finding to what it breaks: a promise in `.jig/product/promises.md` by its id
(a principle by what it rules out), a line of the spec, or, for a defect in what the diff
itself does, the behavior it breaks. A diff that changes a promise without the owner's word on its
card is blocking.

**What binds.** A line binds only as far as an owner's quote or a decision says it. Every finding
names the spec line it rests on and that line's source, or says it rests on none, and calls
something the owner's only by quoting the owner or a decision. A promise, a ruling under a grant,
a ruleset's rule and a question above that says blocking bind too. A finding that would be
blocking or should-fix but rests on any other line (an `[assumed]` or `Interpreted:` line, an Intent or Done when line beyond
its quote), or asks for behavior no line asks for, is a **scope question** for the owner:
listed apart from the blocking findings, never counted in `--blocking`, and offering "amend or drop
the line" beside "keep the line and change the code".
A defect in what the diff itself does (a crash, lost data, a regression) is an ordinary finding,
spec line or none.

**The class.** A blocking finding names its class, the rule it breaks in one line ("a claim stated
outside its home", "an amount written without its one writer"), and a claim's finding its home.
Before reporting, search the whole diff for the class, and the whole repo when the class is the
property the diff exists to hold; list every site, with the search. A count names the command that
gives it: rerun it, never carry a number forward. A fix you offer is a line `Suggested fix:`.

Style is not a finding. Neither is an abstraction that isn't there yet. A finding that touches
the property the diff exists to hold is never optional, whether or not it predates the diff —
"pre-existing" says when a hole appeared, not whether this change must close it.

A reviewer asked for gaps will invent them. Only correctness and spec gaps block; everything
else is a note. Don't add layers, defensive code, or tests for cases that can't happen
because the reviewer suggested them.

## Then

Scope questions go to the owner through the hubnode (`/jig:worker`, Review). Blocking findings go
as a fix (Fix in `jig flows`) to the session `jig next` names; one round of should-fix is enough, and a review with no blocking findings ends the fixing (`.jig/process/rules/rules-workflow.md`,
Workflow, and the hubnode skill say what follows). Every should-fix or optional finding the
fixing session doesn't take gets a row in the job's `.jig/process/deferred/<job>.md` there, for the release's retro. A worker's third
blocking review, counting its first review-work, starts Bug: `jig reviewed` refuses the next
until the investigator's spec for the job, with `Bug-for: <job>`, is committed. After a job's first Bug,
that spec quotes the owner's go too (`.jig/process/rules/rules-workflow.md`, Contracts). Bug runs only then, or when the owner calls it.

## Record it

You record your own review of a job, once, blocking findings or none, in the review checkout, by
the command the packet ends with. It records the commit the checkout holds and removes the
checkout, so nobody else can record, edit or move your verdict. Your findings go in on stdin, ranked, each
with its file and line: the next reviewer's packet prints them.

```sh
python3 .jig/jig.py reviewed --tier N --effort N --ran "<model> at <effort>" --blocking N --findings <<'END'
<your findings>
END
```

Then reply with the same findings. Working alone, the same command records HEAD. A draft's read is
recorded by whoever started it (A draft). `--change` is for a review-change. The tier and effort are the reviewer's configured ones,
from `jig roles`; `--ran` is the model you run on, with the configured effort. `--tiers` has jig warn when that
model is in the worker's `family`, where `tiers.json` names two or more: the review counts all the same. `--blocking` counts the blocking findings you left:
`jig handoff` refuses while the newest review recorded any, and the strikes are counted from
it. `jig gate` warns when the settings fall short of the spec's `## Roles`.

`jig handoff` refuses without a record for that commit, or for one under it that only a
clean sync or the note's bookkeeping follows, and `jig gate` refuses the same. The builder
carries the findings into the note's Review heading.
