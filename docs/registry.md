# Registry

The registry is this machine's list of your repos, by name. It lets a session find another repo, and it
lives outside every repo, because where a folder sits is one machine's business. The file's shape and
how a name is looked up are in [Interoperability](interoperability.md#registry), since every flavor of
jig shares them.

## Entries

`save_repos` writes the list for every jig command, and keeps every key it doesn't know. Where no shell can run jig, a designer's session adds its pointer by hand. An entry may also hold where its
[designer](designers.md)'s folder is.

`repo_matches` is the one lookup of a typed name. The name a repo's config gives it finds nothing by
itself: `add` and `rename` bring the two in line, and keep the old one as an alias; another flavor's config they
leave as it is, and its name becomes the alias. Two entries may
not have names that differ only in case, since a [token](#tokens) is made from the name with its case
dropped.

`jig repos` reads what each listed repo [declares](interoperability.md#declaration), and prints its
flavor. `dotfolder` finds the folder that says it, whichever flavor's it is, and writes nothing there.

What a repo says to its family and to the privacy search is read from its commits, whatever is checked out:

- **Names.** The search refuses every name that a config on any branch gives, for each repo outside this
  family. Inside it, only another family's name is refused.
- **Family.** The trunk's config says it. The trunk may be the origin's default branch, the branch a
  checked-out config names, or `main` (else `master`). One whose config names another branch that is here
  leaves it to that one, and one the origin's default contains is out of date, as is a `master` that
  `main` contains.
- **More than one left, or none.** The repo is in the family when every config left names the same head and family. Two flavors' configs on one
  branch, or a trunk that isn't here, change nothing by themselves. Where they differ, the repo is in no
  family, and `jig repos` says why. Where none is left, a trunk that is here with
  no config puts the repo in no family: set jig up there. Otherwise, as when two branches each name the
  other, every branch's config is held to the same test.

A repo whose config can't be read or lacks a required key, or that has two flavors' dotfolders, is marked in the list
with what to do by hand. `jig repos add` refuses it. A repo with no config is listed and added all the
same. One marked repo stops nothing in the others.

## Folders kept somewhere else

`JIG_PATHS`, an environment variable, tells every command where this host keeps the folders the repos list names, for a session that sees them mounted somewhere else (a cloud session linked to your computer, a container): `<your path>=<its folder here>`, pairs separated by `;`, beside `JIG_CONFIG`, which names the list itself. A path that is here is used as it is. A path given as a mount that a pair covers is saved in the list as your own. `repos`, `designer` and `sketcher` print each pair in force, and the last two refuse to make a folder in place of one of yours that can't be found.

`stored_path` turns a folder as it is here into the form the list stores, and `host_path` reads it back.

## Tokens

A [token](glossary.md#token) stands for a repo's name in text that people outside its family may read:
`repo-` and eight characters. `repo_token` makes it from the name and a key kept beside the list, so
only a machine holding the key can tell which repo it is. Copy the key to your other machines and
every one makes the same tokens. [Privacy](privacy.md#identity) writes the key.
