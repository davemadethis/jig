---
name: stage
description: Stage a chat-born file (spec, doc, decisions, user story, feature request, roadmap change) for a jig repo, or resolve what sits in .jig/project/staging/ - land each in its target or drop it with a reason. Use when a chat produced something meant for a repo, at session start when files are staged, or on "resolve staging".
---

A staged file is a Markdown file in `.jig/project/staging/` with this header, an item's
(`.jig/process/rules/rules-staging.md`, Staging): the same file becomes its spec, keeping its id. Nothing in it is
decided until it is resolved: read it for context, never cite it as decided. The owner's quoted
words (Whose words) are the exception: they are the owner's ruling, as in an inbox message
(`.jig/process/rules/rules-inbox.md`, Inbox), and settle what they say, within the limits `/jig:decide`
(Is it open?) sets; the rest is context from the stager.

```yaml
---
id: <the target's name>-?<this file's name, less .md>
target: <repo name from `jig repos`, or "this">
kind: spec | doc | decisions | user-story | feature-request | feedback | roadmap
change: new | update
destination: <inside the target: a path if known, else a filename, else a description>
source: <the owner, or the role / date: no person's name or session id; a repo outside the target's family by its token>
after: <optional: staged file names this one waits for, comma-separated>
moved-from: <only on a new spec bringing something in from another repo: that repo's name, or its token outside the family>
---
```

Its folder says it is staged, so no line does. Where jig runs, `jig item id <file>` writes its
`id`, a ULID, first; a file staged from a chat that can't run jig has no `id` line, and `jig roadmap
hold` or `jig staging resolve` gives it one. An id once written is kept as it is.

A `feedback` file, written by `/jig:feedback`, also carries `from:` (the reporting repo) and
`jig_version:`, or another flavor's `<flavor>_version:`. When the repo it is for isn't registered it waits in the `feedback/` folder beside your
repos list (`jig repos` prints where), which `jig staging` lists too.

## Staging a file

A sketcher may stage its own ready sketch on the owner's word, by everything below, the Second
reader included, and updates its record in the same turn (`/jig:sketcher`, Staging).

**Target, kind, status.** The target is the repo that owns the subject: the one that builds it,
or in a set, the metarepo only for what belongs to no single product: the split, a rule binding
several products with no artifact, the roadmap, a settlement between products (`.jig/process/rules/rules-docs.md`,
A docs-only repo). A contract with an artifact goes to the repo holding its files and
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

**A repo on another flavor.** Look at the top of this repo for the one of `.jig`, `.cjig` and `.fjig` that
holds `process/config.json`. Two or more: stop, naming them. With `.cjig` or `.fjig`, `jig` here is that
folder's launcher (`python3 .cjig/cjig.py`, `python3 .fjig/fjig.py`), and each `.jig/` path here is read in
that folder. Its refusals stand. Where it has no such command, say so and go on with what it does have.

The file goes into the target's `.jig/project/staging/`, found with `jig repos`, which reads
`~/.config/jig/` and prints each repo's flavor: a repo on another flavor has its staging folder under `.cjig/` or `.fjig/`. Send it with
`python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" stage <file> --to <repo>`, which finds that folder, goes through that repo's launcher and
refuses a repo with none. Draft it first and write it there only after the Second reader (A batch): one
file is a batch of one. Request access to each folder you need with the host's folder-access tool (in
the Claude desktop app, `request_directory`): `~/.config/jig/` first if you can't read it, then
`<repo>/.jig/`, or the whole repo where it runs another flavor (the staging folder alone is not enough:
`stage --to` also reads the repo's config and roadmap, and another flavor's launcher from git); and to read its metarepo's `.jig/product/decisions/`
(`jig repos` names the head). If the host has no such tool, ask the owner to add the folder to
the session. Never stop at "no access": the folder is the owner's to grant. If the repo has no
staging folder yet, say so and suggest its flavor's update in that repo; don't create the folder. Say `new` or `update`, and make `destination` as precise as you can,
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
  describes it, a decision before the request that needs it. A metarepo's decision is staged there
  first, given its id there (`jig item id`), and named `<metarepo>:<id>`. `jig staging` lists the batch in that order, and `resolve` refuses a file while
  one it waits for is still staged. Leave `after:` out when the files are independent, and never
  make two files wait on each other.
- **Second reader.** Before you write anything into the target's `.jig/project/staging/`, have every
  draft of the batch read as
  `${CLAUDE_PLUGIN_ROOT}/templates/jig/process/rules/rules-staging.md` (The second reader) says, and
  show the owner what it found. That copy is there in a chat with no repo open. Its tier and effort
  are mapped by `${CLAUDE_PLUGIN_ROOT}/tiers.json`; hand the worker that section with the drafts and the decisions folders' paths.
  Only then write the files into staging, with `stage --to` and in `after:` order, none while a clash waits.
- **A move from another repo.** Two specs, by the same page's Moving between repos: the one staged
  here carries `moved-from:`, and the sender's waits on it. Both are drafted in the sender's staging
  folder before the read, as that page says; nothing goes to the receiver's until after it.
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
`unreviewed` was staged with no reader, against a record that wasn't verbatim, or with the decisions unread: say so when
you ask the second. Not this repo's: change `target` with
the owner, and `resolve` forwards it. Not settled: back to `Proposed` or `Open`, with the owner,
before `resolve`. The owner says; don't judge alone. A note in the file that asks what the
owner's quoted words state is answered by them, and one that asks a fact about the repo is
settled by reading the repo: neither goes to the owner (`/jig:decide`, Is it open?).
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
  resolve again. A record replacing another is `new` too: `git rm` the one its `## Replaces`
  names, `resolve`, then commit both as `resolve <file>: <what> (<id>)`; in a job, put `Id: <id>`
  under its note's `Spec:` line instead. Either ends the item and what waits on it. A held file's own
  commit is refused over the README and leaves all of it staged: make that commit yourself. A
  metarepo lands it in a job, and only one that isn't held: `jig roadmap unhold` it first. A record is the change's own record: no changelog line is owed for it.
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
