# Update

jig keeps a copy of its checker, rules and templates in every repo, so a repo works without the plugin.
Init puts them there, and update brings them up to the plugin you have installed. Neither converts what is yours: update lists it for you.

## Setting a repo up

`jig init` never overwrites a file of yours: one that is already there stays as it is. The repo's visibility is yours
to say. jig doesn't read it off a remote, because a private repo with no remote yet would look the same
as a public one.

## Bringing it up to date

`jig update` alone is a dry run. It prints the files it would write or remove, the hooks that are behind,
and then a list of what your own files need by hand, a [required key](interoperability.md#declaration) your config lacks included. `--apply` does the first two and commits nothing.
A `check.sh` that holds nothing but jig's own template is one of the files it removes; one with any line of yours stays.
It also carries out your answers to its [findings](pages.md#findings): it drops an approval or a deferral whose finding is gone, and once no job is open it moves each page you approved with `git mv` and points the systems map and the page's other answers at the new path. In a metarepo a job makes those moves, and update lists them.

It refuses a repo written by a newer jig than this one, or by one older than it can read, and `--apply`
refuses while a tracked file has changes. An open job doesn't stop it: the job meets the new jig at its
next commit, since the hooks run trunk's copy.

## Commands

- `python3 .jig/jig.py init --visibility public|private` writes the board (with the visibility the owner names; with no `--visibility` it refuses and writes nothing), the changelog, the glossary (`# Glossary`, `# Basic terms` and the repo's software product) and the roadmap's empty structure, and installs the hooks. A pararepo gets no roadmap: it plans from its metarepo's.
- `python3 .jig/jig.py update` lists jig's own files that differ from the installed plugin's, and what the repo's files need by hand. `--apply` refreshes jig's files and reinstalls the hooks. It converts nothing of yours.
