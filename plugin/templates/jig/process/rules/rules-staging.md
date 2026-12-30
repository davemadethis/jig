# Staging rules

## Staging

`.jig/project/staging/` is where a chat drops a file meant for a repo: a spec, a doc, decision records, a
user story, a feature request, a roadmap change. It is also how one repo asks another for a change:
the file is staged there, and that repo's owner answers it. A staged doc is untracked until a
roadmap entry holds it (`rules-roadmap.md`, Entries); held, it is committed where it stands, and either way nothing in it is decided — read it
for context, never cite it — but for the owner's own words, quoted as `The owner, <date>: "<words>"`:
as in an inbox message (`rules-inbox.md`, Inbox), those are the owner's ruling, and the rest is context from the
stager.
A staged doc that is not in your worktree is in the trunk checkout's `.jig/project/staging/`:
ask the hubnode for it, and never write it again from a description.
A question goes to the owner only when the owner's own words leave it open. A word a
fixed rule requires (merge, push, publish, release, a yes to a `roles` or config change)
is given only by the owner's reply in the hubnode's conversation, or, for merge, by a live grant's
holder (`rules-workflow.md`, Grant). No recorded text gives it, an
inbox message's quote included, however plainly it quotes him. Each file's header names its `id`, `target` (a repo name, or `this`), `kind`, `change`
(`new` or `update`), `destination` inside the target, and `source`. A destination is a bare
path, with no space and no `:`, `,` or `;`: a spec, doc or decisions file whose destination
carries anything else (`.jig/product/decisions/, on branch x`, `see docs/x.md`) is refused, never
guessed at. A decisions file holds records, each `# ?. <title>` first as the template has it, and
its destination is `.jig/product/decisions/`: each lands there, an open or proposed one as an idea
in `.jig/product/ideas/`, numbered on trunk and as `new-<slug>.md` in a job (below, at `resolve` of
a decisions file). The `target` is the repo that owns the subject, as
a claim's home is chosen (`rules-docs.md`, A docs-only repo), never the repo the chat happens to run in.

Every staged file and spec is an **item**, with one id from the moment it is written to its end.
The header is `.jig/process/templates/spec.md`'s, shared by every item: `id`, `kind`, `target`, `change`,
`destination`, `source`, and `after`, `split-from` and `joined-from` when used. A field is one
`key: value` line, split at its first colon, the value read as written, quotes included. A list is one line,
`a, b`; `jig staging check`, `resolve` and the hook refuse a value not on one line (a block list, an open
bracket, a key given twice), naming its key. A staged item needs the
header and any body; a spec needs every section. An id is a ULID, 26 letters and digits, made where
the item is written with no coordination: it names no repo (its `source` says where it came from, its
folder where it landed) and is never renumbered. jig writes one into each item it writes; `jig item id
<file>…` gives one to an item written by hand, in any checkout on any branch. A file staged from a chat
that can't run jig has none until `jig roadmap hold` gives it one as it tracks it, or `jig staging
resolve` as it lands it. An item's folder is
its state, so no header says `staged:` or `status:`, and the hook refuses either. On any branch the hook
also refuses a tracked item with no id (naming `jig item id`), a new item with the id form before ULIDs
(a repo name, a dash and a number, still read for items that have one), two items with one id, and an item whose id
changes, but from that old form to a ULID. An item keeps
its id through a rename, every edit and the move into `.jig/project/specs/`; a split or join writes new ones
(`rules-roadmap.md`, Items).

A staged doc `x.md` may carry its attachments (screenshots, a report) in a folder `x/` beside it,
as a page holding other files sits in a folder named for it. The folder is no item, and nothing
in it is read as one: it goes where its doc goes, in the same commit. `jig roadmap hold` tracks it
with the doc and `unhold` lets it go; `resolve` moves it beside where the doc lands, a spec's into
`.jig/project/specs/x/` and a new page's into a folder named for the page, each link in the doc into it
made to point there; `drop` and a forward take it too. A resolve that lands no doc (an update, a
carried file, decision records, a roadmap change) is refused while the folder is there:
move what the work needs beside the page or spec that carries it, and delete the folder. A spec is
a file directly in the specs folder, so a `.md` among a spec's attachments is none. A folder in
staging with no doc of its name is listed by `jig staging`, and the hook refuses each tracked file
in one, naming its path.

`jig staging resolve <file>` lands it. A story, request, report or new spec becomes its spec: the
same file moves into `.jig/project/specs/` (its stem's name, or a spec's destination there), keeping its id,
with every section of the spec template it lacks added, and its `## Roles` filled, for the drafter to
fill the rest. A request or spec update (`change: update`, its destination an existing spec) is carried:
the spec it names takes it in, naming its id in its `Source:` line, and `resolve` then removes it,
carried: it reads as that spec does, done once the spec's note lands. So is a
story, request or report a spec already names that way (one spec for several inputs), and a merge
keeps each such line on the note that completes the spec, where `resolve` finds it. A doc,
decision records or a roadmap change ends there: a new doc or new records are written, an
update waits until the work is done, and what it writes carries no id. A file for another repo moves
into that repo's staging, found through `jig repos`; a held one leaves this trunk by one commit,
`forward <file> to <repo> (<id>)`, which ends nothing: the roadmap keeps holding its id, read there. `jig staging drop <file>` deletes it and records
nothing: it was never committed. A held file leaves by one trunk commit and its entry is never
rewritten: `resolve` moves it into the specs folder with `git mv`, the same item, or removes it with
`git rm` where it ends, the commit's message naming `(<id>)`; `drop <file> --reason "<the owner's
words>"` removes the file, its entry and each wait on it, the reason and the id in the commit's
message. In a pararepo, held means held in its metarepo's roadmap, where a dropped item's
entry reads cancelled until the owner takes it out. Holding a staged doc is a roadmap change: on the owner's yes, in the trunk checkout. Those
are a staged file's only exits: a merge or a close deletes nothing in staging. A decisions file is
never resolved by matching its records against the folder: one a merged job's spec named stays,
`noted` with that spec, and the hubnode reads that job and the records, then drops it when the job
wrote its records, resolves it when it didn't, and judges with the owner when only some are there.
Any other named file `resolve` would write is noted the same way. `resolve` of a
decisions file writes its records under their own checks. On trunk it numbers them, and the
ideas it holds, as `jig merge` would, in the file's order, rewriting each citation of a
placeholder among them, and stages them with the README (a held file's commit takes them): trunk
holds numbers only. In a job's worktree it writes `new-<slug>.md` for the job's merge to number. A
metarepo's trunk takes records only by a merge, so there it refuses, naming a job. `jig rig --close` resolves only what rig
marks built; a file resolve refuses there is left, named.

A spec that brings something in from another repo carries `moved-from: <repo>`, the sender's name
alone, or its token where the sender is outside this repo's family (Moving between repos). Only a
new spec with an `id` may carry it, and it keeps the line in `.jig/project/specs/`. `jig staging
check` refuses the file while the sender holds no item, committed or not, whose `after:` names it as
`<its target>:<its id>`; with the sender not on this machine it warns and passes.

A batch whose files depend on each other says so in each file's optional `after:` header: the
staged file names it waits for (`a` reads as `a.md`). The same line may name what the work waits on in the
plan, a roadmap ref, an item's id or another repo's item, `<repo>:<item id>` (`rules-roadmap.md`, Dependencies): `resolve` lands the file all the same, and
`jig open` refuses its spec until each is done. A name that is a phase's is the phase: write `alpha.md` for a
file so named. A `resolve` that renames the file, a split and a join rewrite its name in each `after:`; a rename by
hand doesn't. A spec taking the file in is what the wait names next, and, until it is built or a job other than a draft has it, waits on what the file did. A job's worktree changes no name:
`resolve` there refuses a rename and a carried file, naming the way on. An entry that holds a space and names no phase or ref is refused,
and on trunk so is a new name with no `.md` that no item or staged file has: write one that is gone as `a.md`. `jig staging` lists files so each comes after
those it names (name order otherwise), and fails on a cycle, naming its members and the files that
wait on it. A waited-for file is gone once no trunk item or folder has it and no open job has added it. `resolve`
refuses a file while one it waits for is still staged, naming the cycle if there is one.
`jig staging check <file>…` checks a batch's headers before it is staged, from outside any repo,
and fails on an unknown kind, a missing key, a destination outside the target (absolute, or
climbing out with `..`, as `resolve` judges it), a target `jig repos` doesn't list (case ignored, as
`resolve` matches it), an `after` naming no file in the batch or the target's staging, or a cycle.
A spec resolved new, whose `## Roles` is empty or missing, gets
`jig roles`' lines, as `/jig:drafter` writes them; while `jig roles` refuses, so does `resolve`. `jig repos`, `repos add`
and `repos rename` warn when two names are equal once case and punctuation are dropped, printing
both paths, and `check` warns on a target that has such a twin: a file staged for one lands in the
other. The warning doesn't fail anything, since both may be meant.
`check` also warns on each record of a `decisions` file whose status says `in force`, naming its
title and date: `resolve` writes it as decided, so the owner confirms it was, else it is staged as
an idea, `proposed`. It doesn't fail the check, since a record decided in the chat is right as written.
`jig rig` (`rules-workflow.md`, Workflow) lists every staged file with its header, and leaves whether it is ready to
become a spec or open on the owner's answers to the model that reads it. A staged file whose
id a waiting spec or an open job's spec names is taken: it waits on that spec or job and is
never offered again. In the jig repo, a feedback report is `/jig:fix`'s, which rig starts.

A feature request is `kind: feature-request`: the owner's own words for what the product
should do ("I want it to do xyz"), with no required shape. A story names who wants what and
why; a request only describes. Both resolve into a spec, the same file moved. Because a
request leaves things undefined, its spec quotes it on its `Source:` line
(`Source: <source>: "<request>"`), restates it as the Intent (for an update, adds to the amended spec's Intent rather than
replacing it), and lists under that spec's Decisions each thing it filled in that the request didn't say, starting `Interpreted:`, so the owner can correct the reading before the work starts.

A roadmap change is `kind: roadmap`, `change: update`, `destination: .jig/project/roadmap.json` (any
other change or destination is refused), whose body says what to add, rename, reorder or drop, and why. Like a story,
nothing in it is decided: the hubnode shows the owner the diff, applies it on trunk on a yes
with `jig roadmap draft` and `jig roadmap edit`, and commits with the staged file's id in the message.
`resolve` waits until a trunk commit that changed `.jig/project/roadmap.json` names it; the roadmap
itself carries no provenance. A staged root rules file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), new
or an update, and an update to a page, resolve the same way: the id goes in the message of the
commit that changed the file, on trunk or in a job merged to it, never in the file.

A report on jig itself is `kind: feedback`, staged in the jig repo, whose header also names
`from` (the reporting repo) and `jig_version`, both required; one on another flavor's tool is staged
in the repo that owns it, with that flavor's `<flavor>_version`. When that repo isn't in `jig repos`
or has no staging folder, it waits in `feedback/` beside the repos list; `jig staging` lists that folder too, and
resolves or drops files from it. A report resolves like a story: into a spec, the same file moved.

While anything is staged, a report for this repo in that `feedback/` folder included,
`jig release` refuses; `--force` releases anyway, and the release commit says how many
are staged. Commits, pushes and gates don't look at staging. A file's `source:` and `from:` and its file name reach a commit, so
none names the owner or a session, and each names a repo outside the target's family by its token
and its real role ("the designer of repo-3f9a2c1b"), as `jig repos` prints it (`rules-workflow.md`,
What a push may hold). `jig staging` prints the name beside a token, on this machine only. A chat needs access to `~/.config/jig/` (where
`jig repos` keeps paths), then to one repo's `.jig/project/staging/`, and, for every batch, to read the
target's `.jig/product/decisions/` and its metarepo's; a sweep that skips what the target
already has also reads its `.jig/project/specs/` and `.jig/project/roadmap.json`.

## The second reader

Whoever writes a spec, a staged file or a move doesn't judge it alone: a second reader does, a fresh
worker that has not seen the author's reasoning. It runs at tier 2, effort 2, or in a repo at its reviewer's settings (`jig roles`),
and it reports and edits nothing.

**What it is handed.** Every draft at once, and its sources: the staged files, specs or reports it
came from, or a record of the conversation, the owner's messages verbatim and in order, with the
author's proposals between them, marked as the author's. The record is not a summary of what was
agreed: a summary is not this record, and neither is a designer's `record/` or a sketcher's
`record.md`. With them goes the decisions folder of the repo each draft is for,
`.jig/product/decisions/`, and its metarepo's for a pararepo; a repo without one has no decisions.
It sees nothing else of the repo, so it judges no code fact.

**What it answers**, for each file:

1. What do the sources raise that the draft leaves out or understates: a question the owner
   held, a point left open?
2. What does the draft call agreed, accepted or the owner's that the owner did not say,
   including a quote that is not word for word?
3. What does the draft add or overstate that the sources don't support, unmarked?
4. What could a cold reader, building from the draft alone, not act on?
5. Where does the draft contradict itself, or the other drafts beside it?
6. Where does the draft go against a decision in force? Read the folder's `README.md`, whose titles
   state the decisions, then each record that could bear on the draft. A clash is two outcomes for
   one situation, neither an exception the other permits, that nothing below settles: give the
   record, its rule sentence and the draft's words.

The author fixes what it reports, then shows the owner its findings and what changed. Nothing the
author filled in stands unmarked: it is marked in place or as an `Interpreted:` line.

**A clash with a decision** is the owner's to settle, shown both, the newer first: the draft
changes, or the decision does. A changed decision is a `decisions` file staged with the draft: a
new record, the old one's number under `## Replaces` and the owner's reason under `## Context`. The
draft's `after:` names that file, or `<metarepo>:<the file's id>` where the record is the
metarepo's, which it is staged in. A spec in its own repo needs no file for that repo's record: its
Decisions name the record it replaces and quote the reason, and its job writes the new one. Until
one of these is done the draft isn't staged, and a draft job's read counts the clash as blocking.

**With no reader** (the host can start no worker, or the worker errors, times out or returns no
report), a staged file's `source:` ends `; unreviewed`, and the reply says the batch is staged
unreviewed. A session that compacts after handing over the drafts, before the findings are fixed and
shown, has no reader either: what the worker found is not in front of it. So too when it can't give
the owner's messages verbatim, or a decisions folder can't be read: it hands the worker what it has,
says so, and marks every file `; unreviewed`, since a reader working from a paraphrase can't catch a
misquote copied into both. A
file's `source:` is final once written: a spec, page or commit made from it carries that line exactly
as its mark, so `; unreviewed` is never added or removed afterwards.

## Moving between repos

Anything moves between any two repos, in one family or none, by two specs and hand steps, on the
owner's yes: a record, a page, a section or code. A roadmap joins its family's by
its own hand steps (`rules-roadmap.md`, A roadmap moves by hand).

1. **Two specs.** The receiver's says what lands there and where, carries `moved-from: <sender>`, and
   names the receiver as its `target`, the moved text in its attachments folder where it helps. The
   sender's says what is deleted there, and its header has `after: <receiver>:<the receiver's spec's
   id>`. Draft both in the sender's `.jig/project/staging/`, where `jig item id` gives each its id.
   Once the second reader has read both, run `jig staging check` on the receiver's, and `jig staging
   resolve` there sends it to the receiver's staging.
2. **The receiver lands it** in a job of its own, as any staged spec. A decision record or an idea
   lands as `new-<slug>.md`, its Touches `none — moved from <sender>`, and a record's Replaces is
   `nothing`: its chain stays with the sender. If the receiver's owner turns the file down, the
   sender's spec is deleted; if only part of it lands, the sender's spec is cut to that part before
   the owner takes the wait off.
3. **The sender deletes it.** The wait is the confirmation: `jig open` refuses the sender's spec until
   the receiver's is done. A record or an idea leaves with its move line (`rules-decisions.md`, Moves).
4. **References.** Search both repos, a plain search, for the moved thing's id, its path and its name.
   Each hit is rewritten by hand, in a job of the repo it is in, or listed in that repo's spec as left
   alone. Each `cites.json` row that named it is changed to its new place and re-stamped.
5. **The second reader again**, before the sender's deletion is committed: handed both specs and each
   repo's diff, it answers whether anything that moved is now in both repos, in neither, or still named
   by its old place.
