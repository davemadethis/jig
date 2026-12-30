# Export

A repo can keep its working material private and still publish. The
private repo is the source of truth and each of its publics is generated from it.
`visibility: private` in `.jig/process/config.json`, with an entry in
`.jig/product/exports.json`, makes a repo export. Each entry names a target and selects what goes to it, by
[system](glossary.md#system) or by path; every other tracked file is listed private, and the
commit hook refuses a file in neither or in both. An entry may name a `root`
folder, which becomes the target's top level and leaves everything outside it private, so one private repo
can publish several products, each from its own folder. `.jig/` is always private. Its pushes go only to
remotes nobody else can read.

A target can also be a private repo that exists to receive the export. The export leaves its `.jig/` and its
own agent instructions alone, and replaces every other tracked file. The export's commit skips the
hooks jig installed there. That repo's other hooks run, and a refusal from one stops the export.
A line added by hand to a hook file jig installed is skipped with that file: a check of the repo's own goes in
`<hook>.local` beside it, which runs. Hooks kept among the repo's files (`core.hooksPath` on a folder of the checkout)
would go with those files, so the export refuses there until they move to `.git/hooks`.

## Writing a release to a target

Each release, the publisher runs `python3 .jig/jig.py export <export> <tag>` for each entry. The export takes the
selected files, cuts each span from &lt;!-- private --&gt; to its close from markdown, and writes a public's own
agent instructions. It refuses text that matches one of the entry's `forbid_patterns`, and never prints it. It scans the result for what every commit is searched for, asked from the target's side
(its family plain, every other repo its token), and for private keys, and refuses on any find, or on a private mark it can't cut.
Then it builds and tests the result on its own, with the entry's `standalone_check` command.
Only then does it commit it to the target's checkout as one commit, tagged with the release. A target whose
files the release left unchanged gets no commit and no tag. It never
pushes: you read the diff the publisher reports, and the push waits for your word.
`python3 .jig/jig.py export --check` confirms each target's tag is the export, file for file, or that the release left it unchanged.
`jig gate` runs the same `standalone_check` on a job's files, when what it would export has changed since the last pass.

## What comes back

What strangers send back, issues and pull requests, you read on the public remote: no session
reads them. A change worth making becomes a job in the private repo. The rules are
`.jig/process/rules/rules-export.md`, and the terms `.jig/process/rules/rules-repos.md`.

## Commands

- `python3 .jig/jig.py export [<export>] [<tag>]` [exports](export.md) a release tag (default the newest) to a target (named only when the repo has several exports): the selected files, private spans cut, scanned and built on their own, committed and tagged in the target's checkout under your GitHub name and no-reply address, never pushed. A target whose files the release left unchanged gets no commit and no tag. `export --check [<export>] [<tag>]` exits 0 only when each target's checkout at the tag is that export, file for file, or the release left it unchanged; to check several at once, name the tag. `--json` prints each export's result, its files searched too, and never the text of a find. In a private repo that exports, `release` stops after the tag and names the export.
