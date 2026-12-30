---
name: repos
description: List, register, rename, alias or remove the repos jig knows by name (~/.config/jig/repos.json), so staged files, inbox messages and pararepos can find them. Use on "/jig:repos", "add this repo", "rename repo", "alias repo" or "remove repo".
disable-model-invocation: true
---

Run the plugin's copy, from the folder the session is connected to:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" repos <args>
```

- **No arguments**: list every entry with what it is (meta, para or ortho), its flavor, its path and aliases, a
  line per family (its name, head and members), and a line per designer:
  `designer: <folder>` for the repo's own, `designer for <product>: <folder>` for each product
  designer. It flags missing paths and marks this folder's entry `← here`.
- **`add [<path>]`**: register this folder's repo, or the checkout at `<path>`, under its own
  name and path. Its own name is the board's `name`, else the folder's. Pass `--name <name>` to
  choose another; `add <name> <path>` names a checkout outright. What a repo is, is never given: the
  list reads it from each checkout's config, `process/config.json` in its `.jig`, `.cjig` or `.fjig`, and `add` refuses one that lacks a required key, naming the hand step. Adding the same checkout again replaces its entry, keeping its aliases.
  - To put a registered repo in a family, or make it one's head, its keys are written by hand in
    its config, on its trunk (`.jig/process/rules/rules-repos.md`, The config keys): offer the edit.
- **`rename <name>`**: give this folder's entry a new name to call it by. **`rename <old>
  <new>`** renames any entry.
- **The board follows the list.** When `add` or `rename` leaves an entry's name different from
  its checkout's board `name`, jig writes the new name into `.jig/process/config.json` there
  and stages it, if that checkout is on its trunk: tell the owner to commit it on trunk. The old
  name becomes an alias, unless it differs only in case, so text that cites it, a family member's
  config `head` included, keeps finding
  the repo. Off trunk, jig writes nothing and says to run the same command again
  on trunk.
- **`remove <name>`**: delete an entry, by its name or an alias. Nothing in the checkout
  changes. Use it for a stale entry, such as a moved folder's, that blocks a re-add.

- **`alias <repo> <alias>`**: a shorthand for an entry, kept beside its name (a rename
  replaces the name). `--remove` drops one. An alias equal to any other entry's name or alias is
  refused. A typed repo name, anywhere jig takes one (a staged target, `/jig:relay`, an inbox
  message's `to`), matches a name or alias with case ignored; one that matches only once its
  punctuation is dropped is refused, naming the near one.

The list, `add`, `rename` and `alias` warn when two names are equal once case and punctuation are dropped
(`NorthStar`, `north-star`), printing both paths. Show the warning: ask whether both are meant,
and offer a `rename` so the two read apart.

Report the entry as it now stands. If the repo has no `.jig/project/staging/`, say so: `/jig:update`
adds it.
