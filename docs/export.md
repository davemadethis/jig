# Export

A repo can keep its working material private and still publish. The
private repo is the source of truth and each of its publics is generated from it:
`visibility: private` in `.jig/process/config.json`, with its publics listed in
`publics`, makes a repo export. Its
`.jig/process/export.json` lists every tracked file as public or private, once per public, and the
commit hook refuses a file in neither list or in both. A public's classification may name a `root`
folder, which becomes the public's top level and leaves everything outside it private, so one private repo
can publish several products, each from its own folder. `.jig/` is always private. Its pushes go only to
remotes nobody else can read.

## Writing a release to a public

Each release, the publisher runs `python3 .jig/jig.py export <public> <tag>` for each public. The export takes the
public files, cuts each span from &lt;!-- private --&gt; to its close from markdown, and writes the public's own
agent instructions. It scans the result for what every commit is searched for, asked from the public's side
(its family plain, every other repo its token), and for private keys, and refuses on any find, or on a private mark it can't cut.
Then it builds and tests the result on its own, with the `check` command `export.json` names.
Only then does it commit it to the public clone as one commit, tagged with the release. A public whose
files the release left unchanged gets no commit and no tag. It never
pushes: you read the diff the publisher reports, and the push waits for your word.
`python3 .jig/jig.py export --check` confirms each public's tag is the export, file for file, or that the release left it unchanged.

## What comes back

What strangers send back, issues and pull requests, you read on the public remote: no session
reads them. A change worth making becomes a job in the private repo. The rules are
`.jig/process/rules/rules-export.md`, and the terms `.jig/process/rules/rules-repos.md`.

## Commands

- `python3 .jig/jig.py export [<public>] [<tag>]` [exports](export.md) a release tag (default the newest) to a public (needed only when the repo exports to several): the public files, private spans cut, scanned and built on their own, committed and tagged in the public's clone under your GitHub name and no-reply address, never pushed. A public whose files the release left unchanged gets no commit and no tag. `export --check [<public>] [<tag>]` exits 0 only when each public's clone at the tag is that export, file for file, or the release left it unchanged; to check several at once, name the tag. In a private repo that exports, `release` stops after the tag and names the export.
