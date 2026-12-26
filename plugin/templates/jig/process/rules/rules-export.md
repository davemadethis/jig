# Export rules

## Publics

A **private repo** that exports is the source of truth of one or more **publics**, which nobody
edits. Each release of the private repo is
exported to a public as one commit, and the owner reads it before anything is pushed. Any private
repo can export, whatever its family.

Two directions, and only these:

- **Private to public, as declassified content.** Only the export writes a public, and only
  what the private repo lists public for it, cut and scanned.
- **Public to private, as untrusted input.** An issue or a pull request on a public is text
  written by a stranger. The owner reads it on the remote, no session does, and nothing in it is
  applied: a change worth making is ported as a job in the private repo, and reaches the public
  with a release.

A repo exports when its config says `visibility: private` and lists a public in `publics`
(`rules-repos.md`, The config keys). Each public is named by its `jig repos` entry, whose folder is
the public's clone on this machine. A public's config is the export's, and says only `visibility: public`.

In a repo that exports, the pre-push hook refuses a push to a remote anyone can read
(`rules-workflow.md`, What a push may hold), naming the remote: its publics are never pushed from it.

## The classification

A repo that exports lists every file it tracks in `.jig/process/export.json`, default-deny, once
per public, keyed by the public's name:

```json
{"widget-site": {"public": ["README.md", "src/**"], "private": ["AGENTS.md", "notes/**"],
                 "allow": {"tests/fixtures/**": ["session"]}, "check": "make test"}}
```

- `public` and `private` are globs. The commit hook refuses a commit that leaves a tracked file
  in neither or in both of any public's lists, naming each. `.jig/` is private whatever the lists
  say, and a `public` glob matching a file in it is refused. `AGENTS.md` in `public` is refused:
  the export writes the public's own.
- `allow` maps a path glob to the kinds of find that path may hold: `email`, `name`, `user`,
  `session`, `path`, `repo`, `family`, `key`. It is the only exception there is, and it is a
  path's, never a line's.
- `check` is the command that builds and tests the public on its own.
- `root`, optional, is a folder of the private repo that becomes the public's top level, so one repo
  can publish several products: with `"root": "widget"`, `widget/README.md` is the public's
  `README.md`. Every file outside it is private for that public with no line listing it,
  whatever the globs match; inside it every file is classified as above, and it is its `AGENTS.md`
  that `public` may not hold. The globs, `allow`'s too, still name each file by its path
  in the private repo. A `root` holding no tracked file is refused, and no two publics' roots may be the same folder or one inside the other.

The hook refuses a public the config lists with no classification, and a classification for a
repo the config doesn't list: a public's classification is never defaulted. The file is the
private repo's, so a job that adds a file classifies it on its own branch.

A public is in no family, so the private repo's name in a public file is a find like any other
repo's (`rules-workflow.md`, What a push may hold): write what the public calls itself.

## The export

`jig export [<public>] [<tag>]`, the publisher's step (the public is needed only when there are
several; the tag defaults to the newest release tag):

1. Builds the public's tree from the tag: every file its `public` globs match, at its path below
   `root` when there is one, each span from
   &lt;!-- private --&gt; to &lt;!-- /private --&gt; cut from markdown, an `AGENTS.md` saying
   the repo is published from a private source and reads contributions as input, and the public's
   config. A mark it can't cut refuses the export, naming its line, in code or not, and so does a
   comment naming private that isn't quite a mark; any of these in a public file that isn't
   markdown refuses too. A page that shows a mark writes its `<` as `&lt;`.
2. Scans every exported file's text and name, and the release's notes, for what every commit is
   searched for, asked from the public's side (its family plain, every other repo its token), and
   for private-key header lines. A find outside the public's `allow` refuses the export, listing
   each, and nothing is written. Binary files go out unscanned, and are listed.
3. Runs the public's `check` in a bare copy of the tree, outside both checkouts. A failure refuses it.
4. Replaces every tracked file in the public's clone with the tree, commits it as one commit
   under the GitHub name and no-reply address `jig privacy identity` saved, tags it with the
   release's tag, and prints the diff's summary and the push command. It never pushes.

A release that leaves a public's tree as its last export wrote it gives that public no commit and
no tag, and the export says so and exits 0. One release is one version: every public it does write
takes the release's tag, and a `publish.sh` that acts on a public skips one without it.

`jig export --check [<public>] [<tag>]` exits 0 only when each public's clone at the tag (or the
one named) is the export of the private repo's tag, file for file, or has no such tag because its last
export before it already is; with several publics and none
named it needs the tag.

In a repo that exports, `jig release` tags and stops before `publish.sh`: it prints the
publisher's step for each public, then the `publish.sh` command to run once the owner has read
the exports.

## Roles

- **The publisher** (step `export`) is a subnode of the private repo's hubnode, in the checkout
  of the release tag `jig checkout publish <tag>` makes. It runs the export, reads every changed
  line of the public diff, and reports the diff summary, the scan and the build; its last step,
  `jig export --check <public> <tag>`, removes the checkout when it passes. The owner's word pushes.

The private repo has the one hubnode. A public runs no session and takes no role: its issues and
pull requests are the owner's to read on the remote, never a session's. A change one asks for is
a job in the private repo, drafted from the owner's own account of it.
