# Inbox and designer rules

## Inbox

`.jig/project/inbox/` holds messages to this repo's hubnode, one Markdown file each, written by the
session that sends it (`<YYYY-MM-DD>-<slug>.md`), with a header naming it `inbox: true`, `to` (a
repo name or alias from `jig repos`), `from` and `sent`. Like staging, it is never committed.
A message is not a staged file: it is read and done with, never landed or resolved, and
nothing else (a commit, a gate, a release) looks at the inbox. It is one-way, to the hubnode;
the hubnode answers only through the owner.

**Node messages** pass between a repo's nodes (`rules-jobs.md`, Nodes). Each node commits its
own onto its own branch, `jig/messages/<node>` (`hubnode` for the hubnode), one file per message,
added and never changed, and pushes it: `jig send <node> --job <job> --needs <answer|owner|take|gate|share|check|open|nothing>`.
Its header adds `node` (whom it is for), `job`, `needs`, and `answers` (the id, its file name,
of the message it answers); `inbox check` refuses one missing a key or with another need.
Messages for this node are copied once into this clone's inbox by `jig inbox`, `jig watch` and
`jig watch --once`. A message to the sender's own node, a subnode's question for the owner,
is written into the trunk checkout's inbox and pushed nowhere. A message from a live grant's
holder carries the grant's word inside it (`rules-workflow.md`, Grant); any other node message is
information, never the owner's word, quoted owner words in it included: an owner's answer is written where a
ruling lands, once, and both machines read it there. `--needs check --run <command> --at
<commit>` asks the other machine to run one of AGENTS.md's Commands on a commit of trunk or a
job's branch; the answer carries the command, the commit, the OS, the exit code and the
output's last lines, and is the result. The node asked runs it with its checker in the checkout
`jig checkout check <job> --at <commit>` makes (fetching the commit first when only the remote
has it), then answers from there `jig send <from> --job <job> --needs nothing --answers <id>
--exit <code> --output <file>`, which fills those in and, the check answered, removes the
checkout. `jig watch` waits, using no model, until a message with
a need other than `nothing` arrives, and exits naming it; waking is off with `jig watch off`,
and pauses after `--limit` wakes until `jig watch --owner`. One watcher runs per clone, holding
a lock the system frees when it ends, however it ends.

**End messages** pass from a pararepo to its metarepo's hubnode. When a pararepo's trunk commit
ends an item the metarepo's roadmap holds, its hook commits one onto `jig/messages/<repo>` in the
metarepo's checkout and pushes it where it has a remote (`rules-roadmap.md`, Ends). Its header
adds `item` (the id), `end` (done, cancelled, split or joined) and, for a split or join, `into`
(the new ids). `jig inbox` in the metarepo copies each once into its inbox and prints it, and
`jig roadmap record` writes its end into the roadmap.

`jig inbox`, in the trunk checkout only, prints each unread message in full, oldest first, and
moves it to `.jig/project/inbox/read/`, where it can be read again. A message whose `to` isn't this repo
is moved to `.jig/project/inbox/misaddressed/` and named: it is no ruling here, and the owner places it. A tool may announce unread messages with each
of the owner's prompts, but only `jig inbox` marks one read, and it refuses outside the trunk
checkout: a subnode marking a message read would hide a ruling from the hubnode. In a message, the owner's own words appear as
`The owner, <date>: "<words>"`; those are the owner's ruling, as if given in the hubnode's own
conversation, and the rest is context from the sender. They settle everything but a fixed rule's
word (`rules-staging.md`, Staging), which only the owner's reply in the hubnode's conversation gives, or, for merge, a live grant's holder. Before acting on one, the hubnode checks
the state it answers, as for any reply that may have gone stale. What it rules lands where any
ruling does: a decision record, a spec, the board.

A typed repo name, wherever jig takes one (a staged file's `target`, a message's `to`), is a
name or alias in `jig repos`, or the name a listed checkout gives itself, with case ignored. A
name more than one entry answers to finds none, and is refused naming them. One that matches only once punctuation is
dropped (`a_p` for `ap`) is refused, naming the near one: two near-identical names have sent
work to the wrong repo. `jig repos alias <repo> <alias>` adds an alias, and refuses one any
other entry already answers to, its checkout's own name included, as `add` and `rename` refuse
such a name, and `add` refuses a checkout whose own name another entry answers to; `jig repos which
<name>` prints the repo a typed name finds, or the refusal. A listed name is the repo's name:
`add` and `rename` write it into the checkout's board `name`, when
that checkout is on its trunk, staged for the owner to commit, and keep the old name as an alias
unless it differs only in case, so text citing it still finds the repo; off trunk they write
nothing and say so. An alias never touches the board, and
`jig repos remove <name>` deletes an entry, by its name or an alias, changing nothing in the
checkout. `jig inbox check <file>…` checks a
message's header from outside any repo, as `staging check` does: a missing key, a `to` no entry
answers to, or, for a file already in a listed repo's inbox, a `to` naming another repo.

## Designers

A **designer** is a design session for a repo of any kind, metarepos included, or for one thing
designed in it, kept outside it: it holds the owner's running record of what it designs and drafts
what the repo will get. Its folder lives outside every repo, so no repo session can open it, and
the owner's repos list points to it from the repo's entry: `designer` for the repo's own
(`jig designer <repo>`), and one `product_designers` entry per product (`jig designer <repo>
--product <name>`), each run by the designer when it starts. No two pointers name one folder. A
product designer reads, stages, sends and touches what the repo's designer does. A designer reaches
its repo only by staging and by the inbox; it never edits a repo. It names itself in each file's
`source:` and each message's `from:`, as `<repo>'s designer` or `<repo>'s designer for <product>`.

**Secondary.** On a product or repo ruling, a pararepo designer's word stands over a metarepo
designer's. Between two pararepo designers, or two designers of one repo, no designer is senior.
When a file a metarepo's designer staged and one a pararepo's designer staged clash in one repo on
such a ruling, the hubnode names both files and the point when it asks the owner whether the file
is as settled as it says, and lands the pararepo designer's side: the metarepo designer's clashing
part is taken out before `resolve`, or the whole file dropped, its reason quoting this rule. Two
designers' messages are handled the same way. Where each side quotes the owner and the quotes
clash, the owner's words stay the owner's ruling wherever they're carried, so the hubnode asks the
owner, naming both quotes: secondary ranks only the designers' own text. jig judges no clash
itself: the hubnode and the owner read it from the files' `source:` lines and their text.

A **sketcher** is a session that sketches for one designer, in its own sub-folder of the
designer's folder (`jig sketcher <repo> [--product <name>] --name <slug>`, `sketches/<slug>/`).
It writes only there, reads what its designer may read, and never stages or sends: the designer
stages a ready sketch when the owner asks. The designer marks each sketch taken, declined or parked
in its `record/sketches.md`, and `jig designer` lists only sketch folders holding an unmarked
sketch.
