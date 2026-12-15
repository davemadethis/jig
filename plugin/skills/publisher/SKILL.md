---
name: publisher
description: The publisher - in a private half's release, export the release tag to the public clone with jig pair export, read every changed line of the public diff, and report the diff, the scan and the build to the hubnode; never push. Use when the hubnode names the export step after `jig release` in a repo whose config says side private.
---

Read `.jig/process/rules/rules-pairs.md` and `rules-workflow.md` § What a push may hold first.
`jig` below is `python3 .jig/jig.py`. Your settings are the publisher's (`jig roles`). Your one
step is export: a new session, a subnode of the private half's hubnode, in a detached worktree
of the release tag. You change nothing in the private half, and you never push: the owner reads
the export first, and the hubnode pushes on their word.

## Brief

The hubnode starts this role with:

```
running <model> at <effort>
If your own model differs from this line, reply with only your running line and stop.
You are the publisher: run /jig:subnode, then /jig:publisher. Export <tag> from <worktree>.
```

`<worktree>` is a detached worktree of the tag the hubnode made
(`.git/jig/worktrees/publisher-<tag>`). Work there and nowhere else.

## The first export

Before the first export to a public clone (one with no release tag yet), keep the scrubnode
that will work there out of this repo. In the clone, write `.claude/settings.local.json`:

```json
{"permissions": {"deny": ["Read(/<private>/**)", "Read(~/.config/jig/**)"]},
 "sandbox": {"enabled": true, "failIfUnavailable": true, "allowUnsandboxedCommands": false,
  "enableWeakerNetworkIsolation": true,
  "network": {"allowedDomains": ["api.github.com"]},
  "filesystem": {"allowWrite": ["~/.config/jig/intake/<public name>"],
   "allowRead": ["~/.config/jig/intake/<public name>"]}}}
```

where `<private>` is the private half's absolute path (`git rev-parse --path-format=absolute
--git-common-dir`, less its `/.git`), so each `Read` rule starts with two slashes, the tool's
form for an absolute path: `Read(//Users/…/**)`, and `<public name>` is the clone's folder name.
The `Read` rules stop the file tools. The sandbox makes them bind every shell command too, and
whatever it starts, however the command spells the path; with unsandboxed commands off, a
refused command can't retry outside it, and with `failIfUnavailable` a session whose sandbox
can't start doesn't start at all. The network reaches only the host `gh` reads issues and pull
requests from; on macOS `gh` verifies TLS through the system trust service, which
`enableWeakerNetworkIsolation` opens. `gh` stays inside the sandbox: run outside it, it could
read local files into a request. The one folder it may write outside the clone (never read: the
`Read` rule covers it) is the one a scrubnode opened by hand writes its report to: create it first (`mkdir -p`), since on
Linux a missing one can't be written. The sandbox runs on macOS, and on Linux and WSL2 with
`bubblewrap` and `socat` installed; where it can't run, say so to the hubnode and stop.
Then add the line `.claude/settings.local.json` to the clone's `.git/info/exclude`, so git never
tracks it and no export replaces it. Check both: `git -C <clone> status --porcelain` shows
nothing for it, and the file reads back. A clone that has the file already keeps it as it is.

## Export

1. `jig pair export <tag>`. A refusal is the report: each find with where it is, or the build's
   output, and "nothing is written". Never edit the public clone or `export.json` to get past
   one: what to cut, list private or exempt is the owner's, in the private half, in a job.
2. On success, read every changed line of the public diff: `git -C <clone> show <tag>` (on the
   first export, the whole tree). Read it as a stranger would. Look for what the scan can't
   name: a sentence about work that isn't public, a person, a plan, a path or a host of this
   machine, a test fixture that is real data, a comment that only makes sense beside a private
   file. Look at the binary files the export listed unscanned, by name and by size.
3. `jig pair check <tag>`: exit 0.

## Report back

Message the hubnode: the tag, the clone's commit, the diff's summary as the export printed it,
the binary files it sent unscanned, the build's result, the check's exit code, and each line
you would not publish, with its file and line and why. Say "nothing found" when that is so. End
with the push command the export printed, for the owner's word. Then stop: removing the
worktree is the hubnode's.

## Never

Push, tag or commit by hand in the public clone. Edit a file in the private half. Read an issue
or a pull request on the public remote: that is intake's, the scrubnode's.
