# Export rules

## Publics

A **private repo** that exports is the source of truth of one or more **publics**, which nobody
edits, or of private repos that receive it. Each release is exported to a target as one commit, and
the owner reads it before anything is pushed. Any private repo can export, whatever its family.

Between it and a public there are two directions, and only these:

- **Private to public, as declassified content.** Only the export writes a public, and only
  what the private repo selects for it, cut and scanned.
- **Public to private, as untrusted input.** An issue or a pull request on a public is text
  written by a stranger. The owner reads it on the remote, no session does, and nothing in it is
  applied: a change worth making is ported as a job in the private repo, and reaches the public
  with a release.

A repo exports when its config says `visibility: private` and `.jig/product/exports.json` holds an
entry. Each entry names its target by its `jig repos` entry, whose folder is the target's checkout
on this machine. In such a repo the pre-push hook refuses a push to a remote anyone can read
(`rules-workflow.md`, What a push may hold), naming the remote: its publics are never pushed from it.

## The export list

`.jig/product/exports.json` holds one entry per target, default-deny:

```json
{"exports": {"site": {"target": "widget-site", "visibility": "public", "systems": ["engine"],
  "paths": ["README.md"], "private": ["AGENTS.md", "notes/**"], "standalone_check": "make test",
  "allow": {"tests/fixtures/**": ["session"]}, "forbid_patterns": ["ACME-[0-9]+"]}}}
```

- `target` is the receiving repo, one entry each. `visibility`, `public` or `private`, is the
  target's own, as its trunk's config says it; a target with no config is public. The export
  refuses a difference, and so does the hook where the target is on this machine.
- `paths` are globs of what goes out, and `systems` adds each named system's `code` and `page`
  globs. `private` globs stay in. The hook refuses a tracked file in neither or in both, for any
  entry, naming each. `.jig/` is private whatever the lists say. A glob selecting a file in it is
  refused, and so is one selecting `AGENTS.md`: the target's is never this repo's.
- `allow` maps a path glob to the kinds of find that path may hold: `email`, `name`, `user`,
  `session`, `path`, `repo`, `family`, `key`. It is a path's, never a line's.
- `forbid_patterns` are regular expressions that nothing going out may match. `allow` exempts none.
- `standalone_check` is the command that builds and tests the export on its own.
- `root`, optional, is a folder of this repo that becomes the target's top level, so one repo
  can export several products: with `"root": "widget"`, `widget/README.md` is the target's
  `README.md`. Every file outside it is private for that entry with no line listing it, and a glob
  selecting one is refused. Every glob still names a file by its path in this repo. A `root` holding
  no tracked file is refused, and no two entries' roots may be the same folder or one inside the other.

A job that adds a file selects it or keeps it in, on its own branch. A public is in no family, so
this repo's name in a file it gets is a find like any other repo's: write what the public calls itself.

**A private target** is a repo that exists to receive the export. Its `.jig/` and `AGENTS.md` are
its own, and the export never writes, replaces or removes either; it replaces every other tracked file.
Its commit skips jig's own hooks there; every other hook runs, and one's refusal stops the export.

## The export

`jig export [<export>] [<tag>]`, the publisher's step (the export, by its name or its target's, is needed only when there are
several; the tag defaults to the newest release tag):

1. Builds the target's tree from the tag: every selected file, at its path below `root` when there
   is one, each span from &lt;!-- private --&gt; to &lt;!-- /private --&gt; cut from markdown, and
   for a public an `AGENTS.md` saying the repo is published from a private source and reads
   contributions as input. A mark it can't cut refuses the export, naming its line, in code or not,
   and so does a comment naming private that isn't quite a mark; any of these in a selected file that
   isn't markdown refuses too. A page that shows a mark writes its `<` as `&lt;`.
2. Refuses a match of a forbidden pattern, naming the file, the line and the pattern's place in the
   list, never the text. Then it scans every file's text and name, and the release's notes, for what
   every commit is searched for, asked from the target's side (its family plain, every other repo
   its token), and for private-key header lines. A find outside `allow` refuses, listing each.
   Binary files go out unscanned, and are listed.
3. Runs `standalone_check` in a bare copy of the tree, outside both checkouts. A failure refuses it.
4. Replaces the tracked files in the target's checkout with the tree, commits it as one commit
   under the GitHub name and no-reply address `jig privacy identity` saved, tags it with the
   release's tag, and prints the diff's summary and the push command. It never pushes.

A refused export writes nothing. A release that leaves a target's tree as its last export wrote it
gives it no commit and no tag, and the export says so and exits 0. Every target it does write
takes the release's tag, and a `publish.sh` that acts on a public skips one without it.

`jig export --check [<export>] [<tag>]` exits 0 only when each target's checkout at the tag is the
export of this repo's tag, file for file, or has no such tag because its last export before it
already is; with several exports and none named it needs the tag. `--json` prints each entry's
result, with the search's finds by file, line and kind.

`jig gate` runs each entry's `standalone_check`, through `jig queue`, unless it has passed on the same files.

In a repo that exports, `jig release` tags and stops before `publish.sh`: it prints the publisher's
step for each entry, then the `publish.sh` command to run once the owner has read the exports.

## Roles

- **The publisher** (step `export`) is a subnode of the private repo's hubnode, in the checkout
  of the release tag `jig checkout publish <tag>` makes. It runs the export, reads every changed
  line of the target's diff, and reports the diff summary, the scan and the build; its last step,
  `jig export --check <export> <tag>`, removes the checkout when it passes. The owner's word pushes.

The private repo has the one hubnode. A public runs no session and takes no role: its issues and
pull requests are the owner's to read on the remote, never a session's. A change one asks for is
a job in the private repo, drafted from the owner's own account of it.
