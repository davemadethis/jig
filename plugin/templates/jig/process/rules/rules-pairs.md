# Pair rules

## Pairs

A **pair** is two repos: a **private half**, the source of truth, and a **public half**, which
nobody edits. Each release of the private half is exported to the public half as one commit,
and the owner reads it before anything is pushed. Pairing is no kind (`rules-metarepo.md`):
an orthorepo, a metarepo or a pararepo can be either half.

Two directions, and only these:

- **Private to public, as declassified content.** Only the export writes the public half, and
  only what the private half lists public, cut and scanned.
- **Public to private, as untrusted input.** An issue or a pull request on the public half is
  text written by a stranger. The owner reads it on the remote, no session does, and nothing in
  it is applied: a change worth making is ported as a job in the private half, and reaches the
  public half with a release.

## The side

`side` in `.jig/process/config.json` says which half a repo is: `none` (no pair), `private` or
`public`. `pair` names a private half's public half by its `jig repos` entry, whose folder is
the public half's clone on this machine. Both keys are optional: absent, `side` is `none` and
`pair` is null. The commit hook refuses `pair` with any side but `private`, and `side: private`
with no `pair`. A public half's config is the export's, holding `side: public` and `pair: null`
and nothing else.

In a private half, the pre-push hook refuses a push to a remote anyone can read
(`rules-workflow.md`, What a push may hold), naming the remote: its public half is never pushed
from it.

## The classification

A private half lists every file it tracks in `.jig/process/export.json`, default-deny:

```json
{"public": ["README.md", "src/**"], "private": ["AGENTS.md", "notes/**"],
 "allow": {"tests/fixtures/**": ["session"]}, "check": "make test"}
```

- `public` and `private` are globs. The commit hook refuses a commit that leaves a tracked file
  in neither or in both, naming each. `.jig/` is private whatever the lists say, and a `public`
  glob matching a file in it is refused. `AGENTS.md` in `public` is refused: the export writes
  the public half's own.
- `allow` maps a path glob to the kinds of find that path may hold: `email`, `name`, `user`,
  `session`, `path`, `repo`, `family`, `key`. It is the only exception there is, and it is a
  path's, never a line's.
- `check` is the command that builds and tests the public half on its own.

The file is the private half's, so a job that adds a file classifies it on its own branch.

The two halves name each other plainly only when they share a family name in `jig repos`
(`rules-workflow.md`, What a push may hold): `jig repos` warns when a private half's `pair` names
a repo outside its family. No other list says what text may name.

## The export

`jig pair export [<tag>]`, the publisher's step (default: the newest release tag):

1. Builds the public tree from the tag: every file a `public` glob matches, each span from
   &lt;!-- private --&gt; to &lt;!-- /private --&gt; cut from markdown, an `AGENTS.md` saying
   the repo is published from a private source and reads contributions as input, and the public
   config. A mark it can't cut refuses the export, naming its line, in code or not, and so does a
   comment naming private that isn't quite a mark; any of these in a public file that isn't
   markdown refuses too. A page that shows a mark writes its `<` as `&lt;`.
2. Scans every exported file's text and name, and the release's notes, for what every commit is
   searched for, asked from the public half's side (its family plain, every other repo its
   token), and for private-key header lines. A find outside `allow` refuses the
   export, listing each, and nothing is written. Binary files go out unscanned, and are listed.
3. Runs `check` in a bare copy of the tree, outside both checkouts. A failure refuses it.
4. Replaces every tracked file in the public clone with the tree, commits it as one commit
   under the GitHub name and no-reply address `jig privacy identity` saved, tags it with the
   release's tag, and prints the diff's summary and the push command. It never pushes.

`jig pair check [<tag>]` exits 0 only when the public clone's commit at the tag is the export of
the private half's tag, file for file. `jig pair` prints the side, the pair, whether each remote
can be read by anyone and whether that matches its side, the newest export against the newest
release, and the count of open issues and pull requests on the public remote.

In a private half, `jig release` tags and stops before `publish.sh`: it prints the publisher's
step, then the `publish.sh` command to run once the owner has read the export.

## Roles

- **The publisher** (step `export`) is a subnode of the private half's hubnode, in the checkout
  of the release tag `jig checkout publish <tag>` makes. It runs the export, reads every changed
  line of the public diff, and reports the diff summary, the scan and the build; its last step,
  `jig pair check <tag>`, removes the checkout when it passes. The owner's word pushes.

The private half has the one hubnode. The public half runs no session and takes no role: its
issues and pull requests are the owner's to read on the remote, never a session's. A change one
asks for is a job in the private half, drafted from the owner's own account of it.
