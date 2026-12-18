---
name: stage
description: Stage a chat-born file (spec, doc, decisions, user story, feature request, roadmap change) for a jig repo, or resolve what sits in .jig/project/staging/ - land each in its target or drop it with a reason. Use when a chat produced something meant for a repo, at session start when files are staged, or on "resolve staging".
---

A staged file is a Markdown file in `.jig/project/staging/` with this header, an item's
(`.jig/process/rules/rules-staging.md`, Staging): the same file becomes its spec, keeping its id. Nothing in it is
decided until it is resolved: read it for context, never cite it as decided. The owner's quoted
words (Whose words) are the exception: they are the owner's ruling, as in an inbox message
(`.jig/process/rules/rules-inbox.md`, Inbox), and settle what they say, within the limits `/jig:decision-cards`
(Is it open?) sets; the rest is context from the stager.

```yaml
---
id: <the target's name>-?<this file's name, less .md>
target: <repo name from `jig repos`, or "this">
kind: spec | doc | decisions | user-story | feature-request | feedback | roadmap | pin-bump
change: new | update
destination: <inside the target: a path if known, else a filename, else a description>
source: <the owner, or the role / date: no person's name or session id; a repo outside the target's family by its token>
after: <optional: staged file names this one waits for, comma-separated>
---
```

Its folder says it is staged, so no line does. Where jig runs, `jig item id <file>` writes its
`id`, a ULID, first; a file staged from a chat that can't run jig has no `id` line, and `jig roadmap
hold` or `jig staging resolve` gives it one. An id once written is kept as it is.

A `feedback` file, written by `/jig:feedback`, also carries `from:` (the reporting repo) and
`jig_version:`. When the jig repo isn't registered it waits in the `feedback/` folder beside your
repos list (`jig repos` prints where), which `jig staging` lists too.

## Staging a file

**Target, kind, status.** The target is the repo that owns the subject: the one that builds it,
or in a set, the metarepo only for what belongs to no single product: the split, a rule binding
several products with no artifact, the roadmap, a settlement between products (`.jig/process/rules/rules-metarepo.md`,
What the metarepo holds). A contract with an artifact goes to the repo holding its files and
tests, and a decision, term or page about one product to the repo that builds it. Never the repo just because the chat runs there: when the owner isn't
this repo, ask the owner one question naming the candidate. Pick the kind by what the content is,
not by what's nearest: a spec is a task the target will build; a doc is a page in the target's
shape; a decision record says `in force` only for what the owner decided in this chat, else it is
an idea, `proposed` or `open`. Material that is none of these is no file for the nearest kind:
ask the owner where it lives.

**Whose words.** Where the owner asked for something, the file quotes the owner exactly, with
the date: `The owner, <YYYY-MM-DD>: "<exact words>"`. Everything else is plain information,
with no headings about whose words they are. Resolving, the hubnode sorts what is settled from
what is open, as below; only the quoted words are the owner's.

The file goes into the target's `.jig/project/staging/`, found with `jig repos`, which reads
`~/.config/jig/`. Draft it first and write it there only after the Second reader (A batch): one
file is a batch of one. Request access to each folder you need with the host's folder-access tool (in
the Claude desktop app, `request_directory`): `~/.config/jig/` first if you can't read it, then
exactly `<repo>/.jig/project/staging/`. If the host has no such tool, ask the owner to add the folder to
the session. Never stop at "no access": the folder is the owner's to grant. If the repo has no
`.jig/project/staging/` yet, there is nothing to grant: say so and suggest `/jig:update` in that repo;
don't create the folder. Say `new` or `update`, and make `destination` as precise as you can,
never an absolute path.

**Attachments.** A file the staged doc relies on (a screenshot, a report, a log) goes in a folder
named for it beside it: `x/` for `x.md`, linked from the doc as `x/<file>`. It travels with the
doc and is never an item of its own (`.jig/process/rules/rules-staging.md`, Staging).

A user story names who wants what and why. A feature request just describes what the thing
should do, in the owner's words ("I want it to do xyz"): free prose, no template, no Done-when.
Pick whichever fits what was said. For a request, `change: update` means it changes a feature a
spec already describes; name that spec in `destination`, and `resolve` waits until that spec
names the request's id.

### A batch

- **Order.** When a file needs another landed first, put that file's name in its `after:`
  header: a roadmap change before a spec that takes its scopes, a spec before the doc that
  describes it. `jig staging` lists the batch in that order, and `resolve` refuses a file while
  one it waits for is still staged. Leave `after:` out when the files are independent, and never
  make two files wait on each other.
- **Second reader.** Before you write anything into the target's `.jig/project/staging/`, start a fresh
  worker that has not seen your reasoning, at tier 2, effort 2, as `${CLAUDE_PLUGIN_ROOT}/tiers.json`
  maps them. Hand it every draft of the batch and a record of the conversation: the owner's
  messages verbatim and in order, with your own proposals between them, marked as yours. The
  record is not a summary of what was agreed. Tell the worker it cannot see the target repo, so
  it judges no code fact, and that it reports and edits nothing. It answers five questions for
  each file:
  1. What did the chat raise that the files leave out: a question the owner held, a point left
     open?
  2. What do the files call agreed, accepted or the owner's that the owner did not say,
     including a quote that is not verbatim?
  3. What do the files add that the chat does not support, unmarked?
  4. What could a cold reader in the target not act on?
  5. Where do the files contradict themselves or each other?

  Fix what it reports, then show the owner its findings and what you changed. Nothing you filled
  in stands unmarked: mark it in place or as an `Interpreted:` line, never under a heading about
  whose words it is (Whose words). Only then write the files into staging.

  With no reader (the host can start no worker, or the worker errors, times out or returns no
  report), write each file with its `source:` ending `; unreviewed` and say in the reply that the
  batch is staged unreviewed. A session that compacts after handing over the drafts, before the
  findings are fixed and shown, has no reader either: its drafts may be on disk, but what the
  worker found is not in front of it. So too if you can't give the owner's messages verbatim (after
  compaction, say): hand the worker what you have, say so, and write every file with
  `; unreviewed`, since a reader working from a paraphrase can't catch a misquote copied into
  both. A summary is not this record, and neither is a designer's `record/`. A file's `source:` is
  final once written: a spec, page or commit made from it carries that line exactly as its
  mark, so never add or remove `; unreviewed` afterwards.
- **Check before you say it's staged.** Run the plugin's copy on every file of the batch at once:
  `python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" staging check <file>…`. It runs outside
  any repo and names each bad header: an unknown kind, a missing key, a destination outside the
  target, a target `jig repos` doesn't list, an `after` naming no file in the batch, a cycle. Fix
  each, run it again, and say the batch is staged only once it passes. A warning that the target
  has a near-identical name beside it doesn't fail the check: confirm with the owner that the
  target is the repo they mean. Nor does a warning on each decision record in force: confirm with
  the owner that they decided it; one they didn't becomes an idea, `proposed`.
- **Roles.** Leave a spec's `## Roles` empty: you can't run `jig roles` against the
  target's config, and `resolve` fills it.
- **A sweep** that skips work the target already has must read its `.jig/project/specs/`,
  `.jig/project/roadmap.json` and `.jig/product/decisions/`: this runs in a chat with no jig to ask, so the
  roadmap file is read as it is, where a repo session asks `jig roadmap --json`. Request read
  access to each; if you can't get it,
  say the skip step wasn't done, so the resolving session checks for duplicates.

## Resolving

`python3 .jig/jig.py staging` lists what's there, each file after the ones its `after:`
names: resolve them in that order. A file whose `after` names one no longer staged is free to
resolve: that file was resolved, dropped or forwarded. A cycle is listed as one: show the
owner, and fix one header's `after:` with them. A new spec whose `## Roles` (or an older `## Workflow`) is
empty or missing resolves with `jig roles`' lines in it, or is refused while
`jig roles` refuses. Before a file's route, read it and ask the owner two questions: does this
repo own the subject, and is it as settled as it says? A file whose `source:` ends
`unreviewed` was staged with no reader, or against a record that wasn't verbatim: say so when
you ask the second. Not this repo's: change `target` with
the owner, and `resolve` forwards it. Not settled: back to `Proposed` or `Open`, with the owner,
before `resolve`. The owner says; don't judge alone. A note in the file that asks what the
owner's quoted words state is answered by them, and one that asks a fact about the repo is
settled by reading the repo: neither goes to the owner (`/jig:decision-cards`, Is it open?).
A designer names itself in `source:` (`<repo>'s designer`, `<repo>'s designer for <product>`),
its repo by its token where the target is outside its family (`the designer of repo-3f9a2c1b`).
When a file a metarepo's designer staged and one a pararepo's designer staged clash on a product
or repo ruling, name both files and the point when you ask the second question: the pararepo
designer's side lands, and the metarepo designer's clashing part comes out before `resolve`, or
the whole file is dropped, its reason quoting the rule (`rules-inbox.md`, Designers). Where each
side quotes the owner and the quotes clash, ask the owner, naming both quotes.
For each file, with the owner:

- **spec, new**: `jig staging resolve <file>` moves it into the specs folder, keeping its id, and
  adds the sections it lacks; fill them with `/jig:drafter`.
- **doc, new**: `jig staging resolve <file>` writes it.
- **spec, update**: amend the spec it names with the owner, naming the staged file's id on its
  `Source:` line, then `resolve`.
- **doc, update**: find the page — the path, else search for the filename, else ask from the
  description. Merge the content in with the owner and commit the edit with the staged file's id
  in the message (on trunk, or in a job merged to trunk), then `resolve` finds that commit. A
  root rules file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), new or an update, is committed the
  same way: no id goes in any file.
- **decisions**: `destination: .jig/product/decisions/`; any other is refused. The body is records,
  each `# ?. <title>` first with the template's fields and sections (`.jig/process/templates/decision.md`,
  an idea's `.jig/process/templates/idea.md`; `.jig/process/rules/rules-decisions.md`). `resolve` writes each as
  `new-<slug>.md`, an open or proposed one in `.jig/product/ideas/`. Lines before the first record (doc
  edits listed with them) are refused: apply those with the owner, delete them from the staged file,
  resolve again. An `update` is new records, each one replacing what it changes (its `## Replaces`
  names it, and the old one is deleted, git keeping it), never an edit; write them, then `resolve`
  confirms them by title. A record is the change's own record, so M3 needs no line for it.
- **roadmap**: `destination: .jig/project/roadmap.json`, `change: update`; the body says what to add,
  rename, reorder or drop (a phase, a scope, an exit box) and why. It is the owner's decision,
  made on trunk: the hubnode applies it and commits with the file's id in the message (its
  skill, "A roadmap change"), then `resolve` finds that commit. Any other
  destination is refused.
- **user-story**: `resolve` moves it into the specs folder as its spec, keeping its id; run
  `/jig:drafter` on that spec to fill its sections. A story that extends a spec is staged as
  `change: update` naming it: amend that spec, naming the story's id on its `Source:` line, then
  `resolve`.
- **feature-request**: the same, `/jig:drafter` filling the moved spec. The spec quotes the
  request in the owner's words on its `Source:` line, `Source: <source>: "<request>"` (as
  `/jig:fix` does a report's symptom); restates it as the Intent (if that won't fit in a
  sentence, ask the owner one question first; for an update, add to the amended spec's Intent,
  don't replace it); and lists under that spec's Decisions each thing it filled in that the request didn't say, starting `Interpreted:`.
  Show the spec to the owner before it opens as a job.
- **pin-bump**: written by a metarepo's release, never by a chat. `destination:
  .jig/process/config.json`, `change: update`. It lands as a job: run `/jig:drafter` from it, naming its
  id, for the rewrites it lists and the pin commit, whose body is the request. `resolve` refuses until trunk's config pins its release or a later one; once the job has merged and
  the pin holds it, `jig rig --close` resolves it. A later release of the metarepo rewrites it in place, covering the gap from the pin, when something in that gap breaks what this repo cites; when nothing does, it leaves the file as it is.
- **feedback**: work through it with `/jig:fix` in the jig repo. Elsewhere, `resolve` forwards it
  there.
- **another repo's**: `resolve` forwards it into that repo's `.jig/project/staging/`; it is resolved
  in a session there.
- **not wanted**: show it, ask, then `jig staging drop <file>`. Nothing records it: it was
  never committed.
- **held by the roadmap** (`jig roadmap` lists it under a scope or No phase): it is tracked, so it
  leaves by one trunk commit, in the trunk checkout, and its entry never changes: `resolve` moves
  it into the specs folder or ends it there; `drop` takes `--reason "<the owner's words>"`, which the commit carries. Holding or
  letting go of a staged doc (`jig roadmap hold`, `unhold`) is a roadmap change: only on the
  owner's yes.

Resolve one file per step and show the result before the next.
