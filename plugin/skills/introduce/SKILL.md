---
name: introduce
description: Introduce this session to the sessions the owner tags, so they message each other directly - a hubnode and its family's coordinator, or a coordinator and every hubnode of its family - starting that coordinator where none runs, from the coordinator repo's hubnode. Run only when the owner invokes /jig:introduce with one or more tagged sessions.
disable-model-invocation: true
---

`jig` below is `python3 .jig/jig.py`.

An introduction is the owner's pick of who talks to whom: each session the owner tags in this
command is a live session they chose, so nothing searches for one or guesses it. It records who
to talk to, never what was said.

1. Take the sessions the owner tagged in this command. No session tagged: say that an
   introduction needs one, and stop. Never look one up yourself.
2. Message each tagged session, by the host's session messaging: who introduced it (this
   session: its repo, or the coordinator repo and its family, and its role), that the owner
   made the introduction, and that it should wait for this session's messages. The message
   carries what the tagged session writes, since it hasn't loaded this skill: the file
   (`jig repos` prints its path, on the `introductions:` line), and the entry, under its own
   place, `{"<this session's place>": "<this session's id>"}`.
3. Keep each tagged session's id in the introductions file beside the repos list (`jig repos`
   prints where), per machine, never in a repo: session ids are local and private. The file
   is one JSON object keyed by place, a place being the repo's name in `jig repos`,
   `coordinator/<family>`, or `coordinator` for the coordinator repo's hubnode:
   `{"<place>": {"<other side's place>": "<its session id>"}}`. Add each tagged session under
   this session's place. An entry for the same place replaces the one before.
4. Run in a coordinator, one command can tag every hubnode of its family: say which family
   member each tagged session is, from what it answers, and name any member left untagged.
5. Run in the coordinator repo's hubnode with a member's hubnode tagged, this replaces steps 2
   and 3 for that tag: that hubnode is introduced to its family's coordinator (`jig repos` names
   the family), not to you.
   - Reach the tagged session first: where the member has no live hubnode session, say so and
     start nothing.
   - Does the family's coordinator run? Message the session under `coordinator/<family>` in your
     own place's entries: an answer means it runs; a refused message or a gone session means none
     does. With no entry, a family with no `families/<family>/` folder has never had one; where
     the folder exists, ask the owner whether one runs before you start any.
   - None runs: start one in this repo's trunk checkout, briefed to run `/jig:subnode`, then
     `/jig:coordinator` for that family. The owner's command is the word to start it, so offer no
     card. Keep its id under your own place.
   - Send both step 2's message, each carrying the other's place and session id as the entry to
     write.
6. Report each introduction made, by place, never by session id.

An archived or replaced session ends its introductions. The side that finds a message
refused, or the session gone, removes that entry and asks the owner to introduce again; it
never finds a replacement itself.
