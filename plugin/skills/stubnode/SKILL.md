---
name: stubnode
description: Run a stubnode session - the hubnode on a second machine for the roadmap scopes the hubnode handed to this clone. Use at the start of a session in a clone `jig node` names a stubnode, or when the session-start line says so.
---

Run `/jig:hubnode` and do everything it says, for the scopes handed to this clone. It is the
whole of your work: the only difference is that the hubnode delegated the scope. `jig` is
`python3 .jig/jig.py`.

## The delegated limits

- No trunk: you commit nothing on it and push nothing to it.
- No board and no roadmap: the hubnode edits them, and `jig take` fetches what it wrote.
- No reserved numbers, no merge, no release, no tag, no force-push.

A command these limits remove refuses here, naming what replaces it: a `jig send hubnode`
when your scope needs the step done, or "skip it" when the step is the hubnode's own. So a
`/jig:hubnode` step that refuses is sent or skipped as the refusal says.

## Where it differs in practice

- `jig take <job>` before every entry; start a role only on the entry it prints. With
  nothing left, send `gate`.
- Your subnodes' questions come to you. Answer what code, docs and records answer and put the
  rest to the owner, as `/jig:decision-cards` (Is it open?) says; send each answer back with
  `--answers <id>`.
- What the scope needs from the other machine goes by `jig send hubnode --job <job> --needs
  <answer|open|share|check|gate> <text>`, never by pasting. A check the hubnode asks of this
  machine is answered as `/jig:hubnode` (Two machines, A check asked of you) says.
