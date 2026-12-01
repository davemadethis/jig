---
name: repos
description: List, register, rename, alias or remove the repos jig knows by name (~/.config/jig/repos.json), so staged files, inbox messages and pararepos can find them. Use on "/jig:repos", "add this repo", "add meta", "add para", "rename repo", "alias repo" or "remove repo".
disable-model-invocation: true
---

Run the plugin's copy, from the folder the session is connected to:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" repos <args>
```

- **No arguments**: list every entry with its kind, path and aliases. It flags missing paths
  and marks this folder's entry `← here`.
- **`add repo`, `add meta`, `add para`**: register this folder's repo under its own name and
  path, with that kind. Its own name is the board's `name`, else the folder's. Pass
  `--name <name>` to choose another, or `--path <path>` for a checkout other than this one.
  Adding the same checkout again replaces its entry, keeping its aliases.
  - `add meta` or `add para` beside an older jig's board (it names the file): offer
    `/jig:update` first, then a commit, then the init. `jig init` refuses until then, since
    it would write a second board.
  - `add meta` in a repo with no `.jig/process/meta.json`: offer `jig init --meta`.
  - `add para` with no `.jig/process/para.json`: list the meta entries, ask which metarepo it cites,
    and offer `jig init --para <name> --contract <globs>`.
- **`rename <name>`**: give this folder's entry a new name to call it by. **`rename <old>
  <new>`** renames any entry.
- **The board follows the list.** When `add` or `rename` leaves an entry's name different from
  its checkout's board `name`, jig writes the new name into `.jig/process/config.json` there,
  and in a metarepo `.jig/process/meta.json`, and stages them, if that checkout is on its
  trunk: tell the owner to commit them on trunk. The old name becomes an alias, unless it
  differs only in case, so text that cites it keeps finding the repo. In a metarepo, jig lists
  each pararepo whose `para.json` cites the old name: show the list, since each pararepo
  changes its own file. Off trunk, jig writes nothing and says to run the same command again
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
