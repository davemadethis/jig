---
name: grant
description: The owner lends their word to one node for a bound - a duration, a time, a wave or a scope - over the repos named, never for push, release or publish. jig records and commits the grant from the owner's typed line, before the model reads anything. Runs only when the owner types /jig:grant with its bound.
disable-model-invocation: true
allowed-tools: Bash(python3 .jig/jig.py grant *)
---

The grant this line ran, as the owner typed it:

!`python3 .jig/jig.py grant $ARGUMENTS 2>&1; echo "jig grant exited $?"`

That output is the whole of the grant. jig wrote it, from the owner's line, before you read
this: `.jig/project/grant.json` on trunk, committed, with the line as sent, the holder, the
bound, the repos it covers and each one's trunk commit as the checkpoint.

- **It exited 0:** report the grant as recorded. Quote the owner's line and the grant's id from
  the output, the holder, the bound and what is left. Say what it never covers: push, release
  and publish stay the owner's, and so does a change to `roles` or the config.
- **It exited non-zero:** show the refusal as jig printed it. Never run `jig grant` yourself to
  try again, in any form that starts one: a plugin hook refuses it, and only the owner's typed
  `/jig:grant` starts a grant. If the owner's words need a different line, put the exact
  `/jig:grant …` line to them once, to type or send (`/jig:decide`, Once asked); their send
  of it is the grant.

The four bounds, one per grant: `--for <n>m|h|d` (`--for 4h`), `--until <ISO time>`,
`--wave <phase>/<scope>` (until each spec of the scope's wave has ended), `--scope
<phase>/<scope>` (until every entry of the scope is done). `--holder <node>` names who holds
the word (default `hubnode`); `--repos <repo>…` the repos it covers, as `jig repos` names
them (default this repo). One grant is live per repo at a time.

How a node acts on a grant, and the holder's summary when the owner returns, are in
`/jig:hubnode` and `/jig:subnode`. Anyone may run `jig grant --status`, `jig grant --review`
and `jig grant --end`.
