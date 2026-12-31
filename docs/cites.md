# Cites

A repo that builds on another's text has to know when that text changes. A cite names the text and keeps
its hash as last read, so a change shows up as something to read, not as a surprise. The file's shape
and a row's states are in [Interoperability](interoperability.md#cites), since every flavor shares them.

## Citations

A repo cites another's page as `<repo>/<path> § <heading>`, or a decision by its record's
path, `<repo>/.jig/product/decisions/0012-<slug>.md`. Each claim has one home and is stated
only there. Everywhere else cites it. A question the pararepos have to wait on is an
idea in the metarepo's `.jig/product/ideas/`, cited by its path before it's answered; once it's
decided, the record that replaces it is what to cite.

The text a repo relies on is listed in its `.jig/product/cites.json`, one row per cited file or
section, each stamped with the text as it was last read. `cites_stamp` writes the stamp, the hash of that text and the commit it was read at. `python3 .jig/jig.py cites` names each row
whose text changed or is missing, and a release refuses until each is walked. Text a build needs at
a release is a row holding that tag. `.jig/process/rules/rules-docs.md` (Cites) has the whole of it.

Which repo a claim lives in is in [Family](family.md#what-a-metarepo-holds).

## Links

Cites are one of the things that tie repos together; waits and moves are the others. `jig links` reads
them all as it runs. Each repo on another flavor of jig takes a few seconds to answer, so `jig rig` and
`jig status`, which open with the count, ask only those that something read here ties to this repo.

## Commands

- `python3 .jig/jig.py cites` lists the rows of `.jig/product/cites.json` whose cited text changed, is missing, sits behind a newer tag of the cited repo, or is in a repo not on this machine. `cites stamp <cite>` re-stamps a row once someone has read the change (`--hold <tag>` moves a held row), and `cites path <cite>` prints where a held row's file is at its tag, filled under `.git/jig/` and never committed.
- `python3 .jig/jig.py links` lists what ties this repo to others and isn't settled: cited text either side hasn't re-read, waits on another repo's item with both states and the scopes waited on, rings of waits, waits on nothing, moves left half done, one item in two repos, a roadmap entry in none, and repos not on this machine. `--all` lists the same for every repo tied to this one, directly or through another. It refuses nothing.
