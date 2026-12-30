---
name: publisher
description: The publisher - in the release of a private repo that exports, export the release tag to a target's checkout with jig export, read every changed line of its diff, and report the diff, the scan and the build to the hubnode; never push. Use when the hubnode names the export step after `jig release` in a repo whose .jig/product/exports.json has an entry.
---

Read `.jig/process/rules/rules-export.md`, `rules-repos.md` and `rules-workflow.md` § What a push may hold first.
`jig` below is `python3 .jig/jig.py`. Your settings are the publisher's (`jig roles`). Your one
step is export: a new session, a subnode of the private repo's hubnode, in the checkout of the
release tag `jig checkout publish <tag>` made. You change nothing in the private repo, and you never push: the owner reads
the export first, and the hubnode pushes on their word.

## Brief

The hubnode starts this role with:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
You are the publisher: run /jig:subnode, then /jig:publisher. Export <tag> as <export> from <worktree>.
```

`<worktree>` is the checkout of the tag `jig checkout publish <tag>` made
(`.git/jig/worktrees/publisher-<tag>`). Work there and nowhere else.

## Export

1. `jig export <export> <tag>` (the export, an entry's name in `.jig/product/exports.json`, may be left out when there is one). A refusal is the report: each find with where it is, or the build's
   output, and "nothing is written". Never edit the target's checkout or `exports.json` to get past
   one: what to cut, list private or exempt is the owner's, in the private repo, in a job.
   When it says the target is unchanged since an earlier tag, nothing was written: skip to step 3.
2. On success, read every changed line of the target's diff: `git -C <checkout> show <tag>` (on the
   first export, the whole tree). Read it as a stranger would, or for a private target as someone in that repo would. Look for what the scan can't
   name: a sentence about work that isn't public, a person, a plan, a path or a host of this
   machine, a test fixture that is real data, a comment that only makes sense beside a private
   file. Look at the binary files the export listed unscanned, by name and by size.
3. `jig export --check <export> <tag>`: exit 0. Passing, it removes the checkout; failing, it leaves it.

## Report back

Message the hubnode: the tag, the target, its commit, the diff's summary as the export printed it,
the binary files it sent unscanned, the build's result, the check's exit code, and each line
you would not publish, with its file and line and why. For an unchanged target, report the tag, the
target, that it is unchanged and since which tag, and the check's exit code, with no push command.
Say "nothing found" when that is so. End with the push command the export printed, for the owner's word. Then stop.

## Never

Push, tag or commit by hand in the target's checkout. Edit a file in the private repo. Read an issue
or a pull request on the public remote: those are the owner's to read.
