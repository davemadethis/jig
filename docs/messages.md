# Messages

Sessions can't always reach each other, and one that waits in silence stops the work. A message is a
small file in the repo, so it arrives even when the host can't carry it. The files go in the trunk
checkout's [inbox](glossary.md#inbox).

## Sending

`jig send` writes a message to the hubnode of the sender's own repo. `cmd_send` decides its header, its name and
where it goes, and a name already taken gets the next free one, so no message replaces another.

A message to another repo's hubnode is written by the session that sends it, once you approve its
text in `/jig:send`. `jig inbox check <file>` then checks its header and that it sits in the inbox of the repo it names.
`.jig/process/rules/rules-inbox.md` defines the header.

## Waiting for one

Where the host can't carry a subnode's message to the hubnode's session, a subnode's question
for you goes through the repo: `jig send hubnode --needs owner` writes it into the trunk
checkout's [inbox](glossary.md#inbox). There the hubnode's skill keeps `jig watch` running in the
background. It uses no model: it waits until a message that needs something arrives, then
exits, and the session acts on it and starts the watcher again. After five wakes with no word
from you it pauses until you speak.

## Commands

- `jig send hubnode --job <job> --needs <need> <text>` writes a subnode's message for the hubnode into the trunk checkout's inbox; `jig watch` waits for a message that needs something, using no model. `jig watch off` and `on` turn waking off and on in a clone.
- `python3 .jig/jig.py inbox` prints the hubnode's unread messages and marks them read. `inbox check <file>…` checks messages' headers and changes nothing.

## Invariants

- `promises.md` I6
