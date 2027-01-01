# Staging

[Staging](glossary.md#staging) is where work from outside waits for a repo: from another chat, or from
another repo. Nothing in it is decided. A session in the repo lands each file or drops it, on your
word.

## What waits there

A spec, a doc, a user story, a feature request or a roadmap change written in some other chat
goes into the repo's staging folder. It waits there until a session in
the repo lands it or drops it. A feature request comes back as a spec that lists everything it
had to fill in, so you can correct the reading before anything's built.

`python3 .jig/jig.py staging` lists what's waiting.

## Asking another repo for a change

No repo writes another's text. It stages a file there, and that repo's owner answers it. A repo working ahead of a text it cites re-stamps the row and stages
its request: the staged request is the only record of the difference.

## Moving between repos

Anything moves between two repos, in one family or none, by two specs, on your yes. The receiver's
says what lands there and names the sender in `moved-from:`. The sender's says what is deleted, and
waits on the receiver's. `jig staging check` refuses the first while the sender holds no such spec,
and `jig open` refuses the second until the first is done. References are found by a search of both
repos and rewritten by hand, and a second reader checks both ends before the deletion is committed.
A roadmap has its own hand steps (`rules-roadmap.md`, A roadmap moves by hand).

## Commands

- `python3 .jig/jig.py staging` lists staged files. `resolve` lands one and `drop` deletes one. A file the roadmap holds, in a [pararepo](glossary.md#pararepo) its metarepo's, leaves in one trunk commit naming its id, and its entry stays: `resolve` moves it into the specs folder as the same item, or ends it where it lands, and `drop` needs `--reason "<your words>"`, which the commit carries, and takes the entry out; in a pararepo it stays in the metarepo's roadmap, read as cancelled, until you take it out there. A file for another repo moves into that repo's staging, a held one by its own commit. A staged doc's folder of attachments (`x/` beside `x.md`) goes with it: beside the landed spec or page, its links rewritten, or gone with a drop; `staging` lists a folder with no doc of its name.
- `python3 .jig/jig.py stage <file> --to <repo>` copies a file written anywhere, with its folder of attachments, into that repo's staging folder, and sets the copy's `target` and, where it has none, its id. It runs from the plugin's copy outside any repo too. A repo on another flavor of jig takes the file in through its own launcher, whose refusal stands; where its trunk has no launcher the file is written there directly. The destination is rewritten under that repo's own folder. Before anything is written, a header that `staging check` would refuse is refused. So is a file for a repo whose config says `public` that holds what its readers may not see, named by line and kind, never by the text. `staging resolve` sends a file to another repo the same way.
- `python3 .jig/jig.py item id <file>…` gives each [item](glossary.md#item) with no id a ULID, in any checkout on any branch, and prints each item's id. `item show <id>…` prints each item's name and id, the repo whose trunk has the item, its file, state and every scope or No phase list holding it. `item split <id> --into <file>…` and `item join <id>… --into <file>` replace items with new ones naming where they came from (`split-from:`, `joined-from:`), the roadmap's entries and waits following, in one commit on trunk. In a pararepo whose metarepo's roadmap holds the old id, it prints the change to stage there.
