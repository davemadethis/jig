"""This machine's list of repos: names, aliases and folders."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from jig.base.paths import CONFIG
from jig.base.git import die, git
from jig.base.files import read_text, shell_word, write_text
from jig.board.board import Board, config_of, missing_keys
from jig.registry.names import REPO_TOKEN, name_in, token_names


def repos_file() -> Path:
    """The owner's list of where their repos live. A path is one machine's layout, so it lives
    here, never in a repo. The pre-commit, commit-msg and pre-push hooks read it, for the names a
    commit or push may not hold."""
    if os.environ.get("JIG_CONFIG"):
        return Path(os.environ["JIG_CONFIG"]).expanduser()
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "jig" / "repos.json"


def path_map() -> list[tuple[str, str]]:
    """`JIG_PATHS` as (stored prefix, its folder on this host): a host that mounts the owner's
    folders away from their own paths says where, `<stored>=<here>`, pairs separated by `;`."""
    pairs = []
    for pair in filter(str.strip, os.environ.get("JIG_PATHS", "").split(";")):
        stored, eq, here = (x.strip() for x in pair.partition("="))
        if not (stored and eq and here):
            die(f"JIG_PATHS: {pair.strip()!r} isn't `<stored folder>=<its folder here>`", 2)
        pairs.append((Path(stored).as_posix(), Path(here).expanduser().as_posix()))
    return pairs


def swap_prefix(path: str, pairs: list[tuple[str, str]]) -> str | None:
    """PATH with its longest prefix in PAIRS, by whole folder names, swapped; None when none fits."""
    fits = [(a, b) for a, b in pairs if path == a or path.startswith(a.rstrip("/") + "/")]
    if not fits:
        return None
    a, b = max(fits, key=lambda p: len(p[0]))
    return (Path(b) / path[len(a):].lstrip("/")).as_posix()


def host_path(stored: str) -> Path:
    """Where this host keeps a path the repos list stores: the path itself when it is here, else
    where JIG_PATHS puts it. Every stored path is read through this, and what it finds is never
    saved: the list holds the owner's own paths, whichever host reads it."""
    p = Path(stored).expanduser()
    if os.path.exists(p):
        return p
    to = swap_prefix(p.as_posix(), path_map())
    return Path(to) if to else p


def stored_path(here: Path) -> str:
    """The form the list stores a folder of this host in: host_path the other way."""
    pairs = path_map()
    back = [(h, s) for s, h in pairs] + [(Path(h).resolve().as_posix(), s) for s, h in pairs]
    return swap_prefix(here.as_posix(), back) or here.as_posix()


def checkout_of(e: dict) -> Path:
    """An entry's checkout, where this host keeps it."""
    return host_path(e["path"])


def is_checkout(e: dict, folder: Path) -> bool:
    """Whether FOLDER, resolved, is an entry's checkout. resolve() keeps the case that was typed, so
    on a disk that ignores case only the disk can say that two spellings are one folder."""
    here = checkout_of(e)
    return here.resolve() == folder or (
        os.path.exists(here) and os.path.exists(folder) and os.path.samefile(here, folder))


def shown_path(stored: str) -> str:
    """A stored path as jig prints it: with where it was found here, when that is somewhere else."""
    here = host_path(stored)
    if not os.path.exists(here):
        return f"{stored}   (unreadable here)"
    return stored if here == Path(stored).expanduser() else f"{stored}   (here: {here.as_posix()})"


def unreadable(stored: str) -> str:
    here = host_path(stored)
    return (f"{stored} can't be read here" + (f" (looked in {here.as_posix()})" if here != Path(stored).expanduser() else "")
            + ": where this host keeps the owner's folders somewhere else, name both folders in JIG_PATHS "
              "(`<stored folder>=<its folder here>`, pairs separated by `;`)")


def print_path_map() -> None:
    """The mappings in force, printed so a session can tell this copy of jig reads JIG_PATHS."""
    for stored, here in path_map():
        print(f"JIG_PATHS: {stored} is read at {here}")


def load_repos() -> dict:
    """{name: {"path": ..., ...}}. What a repo is, its own config says. An entry that is a bare
    path is the first format. Every other key an entry holds (its `aliases`, its `designer` and
    `product_designers` folders) is kept, so a save never drops what another command wrote."""
    f = repos_file()
    try:
        raw = json.loads(read_text(f)) if f.exists() else {}
    except ValueError:
        die(f"{f} is not valid JSON", 2)
    if not isinstance(raw, dict):
        die(f"{f} should map names to repos", 2)
    out = {}
    for n, e in raw.items():
        e = dict(e) if isinstance(e, dict) else {"path": e}
        # The designer's folder was written under its old name; read it as `designer`, which
        # the next save writes, so a folder set before the rename keeps working.
        if "rigger" in e:
            e.setdefault("designer", e.pop("rigger"))
        if isinstance(e.get("path"), str):
            out[n] = e
    return out


def repo_names(e: dict) -> set[str]:
    """What an entry answers to besides its listed name: the aliases the owner gave it. A
    hand-written string is one alias, not its letters."""
    al = e.get("aliases", [])
    return {a for a in ([al] if isinstance(al, str) else al) if isinstance(a, str) and a}


def name_key(n: str) -> str:
    """A name as a person reads it: `NorthStar`, `north-star` and `north_star` are one."""
    return re.sub(r"[\W_]", "", n.casefold())


def near_miss(name: str) -> str | None:
    """The listed name or alias a typed name only matches once punctuation is dropped: never
    taken for it, since two near-identical names have sent work to the wrong repo, but named
    in the refusal."""
    if not name or repo_matches(name):
        return None
    for n, e in sorted(load_repos().items()):
        for label in sorted({n} | repo_names(e)):
            if name_key(label) == name_key(name):
                return label
    return None


def unknown_repo(name: str) -> str:
    many = repo_matches(name) if name else []
    if len(many) > 1:
        repos = load_repos()
        # A checkout's own name is committed in it: renaming the entry can't change that.
        own = [n for n in many if name_in(name, repo_identity(checkout_of(repos[n])))]
        configs = ", ".join(f"{repos[n]['path']}/{CONFIG}" for n in own)
        fix = (f"change `name` in one checkout's config ({configs}), or remove one entry "
               f"(`jig repos remove <entry>`)" if own else
               "rename one entry (`jig repos rename`) or drop its alias (`jig repos alias --remove`)")
        return f"{name!r} names more than one repo ({', '.join(many)}): {fix}"
    near = near_miss(name)
    return (f"{name!r} isn't in {repos_file().as_posix()}" + (f": did you mean {near}? A name that matches "
            "only without its punctuation is refused" if near else " (`jig repos` lists them)"))


def save_repos(repos: dict) -> None:
    repos_file().parent.mkdir(parents=True, exist_ok=True)
    write_text(repos_file(), json.dumps(repos, indent=2) + "\n")


def repo_identity(path: Path) -> set[str]:
    """The names a checkout answers to by itself: its board's name."""
    names = set()
    f = path / CONFIG
    try:
        return {json.loads(read_text(f)).get("name", "")} - {""} if f.exists() else set()
    except ValueError:
        return set()


FLAVORS = ("jig", "cjig", "fjig")


def dotfolder(loc: Path) -> tuple[str, str]:
    """The dotfolder of the repo checked out at LOC, whichever flavor's: the one that holds
    process/config.json. ("", "") when none does, and ("", why) when more than one does."""
    found = [f".{f}" for f in FLAVORS if (loc / f".{f}" / "process" / "config.json").is_file()]
    if len(found) > 1:
        return "", (f"{' and '.join(found)} each hold process/config.json, and a repo runs one flavor: "
                    "remove the folder of each it doesn't run")
    return (found[0] if found else ""), ""


def declared(loc: Path) -> tuple[dict, list[str]]:
    """What the repo at LOC says of itself in its dotfolder's config, and what is wrong with it: two
    dotfolders, a file that can't be read, or a required key missing or wrong. ({}, []) for a repo with no config."""
    folder, why = dotfolder(loc)
    if not folder:
        return {}, [why] if why else []
    path = f"{folder}/process/config.json"
    conf = config_of(read_text(loc / path, errors="replace"))
    return conf, [f"{path}: {step}" for step in missing_keys(conf, folder[1:]).values()]


def repo_entry(name: str) -> dict | None:
    """The one entry a typed name finds, or None."""
    found = repo_matches(name)
    return load_repos()[found[0]] if len(found) == 1 else None


def repo_path(name: str) -> Path | None:
    """Where this host keeps a repo, by the name you gave it or the name it gives itself, so an alias
    never breaks a lookup that uses the real one (a pararepo naming its metarepo)."""
    e = repo_entry(name)
    return checkout_of(e) if e else None


def repo_matches(name: str) -> list[str]:
    """The entries a typed name finds: by its listed name, an alias, or the name the checkout
    gives itself. One rule for every place a repo is typed (a staged target, an inbox
    message's `to`, a designer). A human types it, so case is ignored throughout: `App` finds
    `app`, and a `Frontend` one entry calls itself and a `frontend` another lists are one name.
    More than one entry is no answer: the lookup never picks by order or by case. A token
    finds the repo it is made from."""
    repos = load_repos()
    if REPO_TOKEN.fullmatch((name or "").strip()):
        found = token_names().get(name.strip())
        return [found] if found else []
    return [n for n, e in repos.items()
            if name_in(name, {n} | repo_names(e) | repo_identity(checkout_of(e)))]


def labels(repos: dict) -> list[tuple[str, str]]:
    """(label, entry name) for every name and alias in the list."""
    return sorted({(lb, n) for n, e in repos.items() for lb in {n} | repo_names(e)})


def near_duplicates(repos: dict) -> list[tuple[str, str]]:
    """Pairs of names a person reads as one (`NorthStar`, `north-star`), aliases included,
    from two entries: a file staged for one can land in the other."""
    ls = labels(repos)
    return [(a, b) for i, (a, x) in enumerate(ls) for b, y in ls[i + 1:]
            if x != y and name_key(a) == name_key(b)]


def warn_near_duplicates(repos: dict, only: str | None = None) -> None:
    owner = dict(labels(repos))
    for a, b in near_duplicates(repos):
        if only and only not in (a, b, owner[a], owner[b]):
            continue
        print(f"warning: {a} and {b} differ only in case or punctuation, and are two repos:\n"
              f"  {a:<24} {repos[owner[a]]['path']}\n  {b:<24} {repos[owner[b]]['path']}\n"
              f"  rename one (`jig repos rename {shell_word(owner[b])} <new>`) if both are meant")


def board_follows(repos: dict, name: str) -> None:
    """A repo's listed name is its name, so the name it gives itself follows: the board's `name`.
    It is edited on trunk only and its commit is the owner's, so this writes and stages it on
    trunk and leaves it alone elsewhere. A name given up becomes an alias, so text that still
    cites it (a pararepo's config `head`, a staged target) keeps finding the repo; one that differs only in case needs none, since every
    lookup ignores case."""
    path = checkout_of(repos[name])
    if not (path / CONFIG).exists() or not git("rev-parse", "--git-dir", cwd=str(path)):
        return
    data = {}
    for rel in (CONFIG,):
        try:
            if (path / rel).exists():
                data[rel] = json.loads(read_text(path / rel))
        except ValueError:
            return
    stale = [rel for rel, d in data.items() if d.get("name", "") != name]
    if not stale:
        return
    old = {rel: data[rel].get("name", "") for rel in stale}
    trunk = Board.trunk_name(path)
    said = "; ".join(f"{path / rel} still says {old[rel]}" for rel in stale)
    if git("branch", "--show-current", cwd=str(path)) != trunk:
        print(f"  {said}: run this again with that checkout on {trunk} to bring it in line")
        return
    # Staging the whole file would carry the owner's unstaged edits into the name's commit.
    edited = git("diff", "--name-only", "--", *stale, cwd=str(path)).split()
    if edited:
        print(f"  refused: {', '.join(edited)} in {path} has unstaged changes; {said}: commit or "
              f"discard them, then run this again")
        return
    for rel in stale:
        data[rel]["name"] = name
        write_text(path / rel, json.dumps(data[rel], indent=2) + "\n")
        git("add", "--", rel, check=True, cwd=str(path))
        print(f"{path / rel}: name {old[rel] or '(none)'} → {name}. Staged, nothing committed: "
              f"commit it on {trunk}.")
    aliases = {a for a in repo_names(repos[name]) | set(old.values())
               if a and a.casefold() != name.casefold()}
    if aliases != repo_names(repos[name]):
        repos[name]["aliases"] = sorted(aliases)
        save_repos(repos)


def refuse_taken(repos: dict, label: str, mine: str) -> None:
    """One name names one repo: a name or alias any entry but `mine` answers to, case ignored,
    is refused, or a lookup of it would find two."""
    for lb, n in labels(repos):
        if n != mine and lb.casefold() == label.casefold():
            die(f"{label} already names {n}" + (f" (its alias {lb})" if lb != n else "")
                + f", {repos[n]['path']}", 2)
    # A checkout answers to its own board or metarepo name too, so a label equal to one would
    # route there as well.
    for n, e in repos.items():
        if n != mine and name_in(label, repo_identity(checkout_of(e))):
            die(f"{label} is the name {n}'s checkout gives itself, {e['path']}", 2)


def refuse_own_names(repos: dict, path: Path, mine: str) -> None:
    """The names a checkout gives itself are committed in it, so no listed name, alias or
    other checkout's own name may equal one: a lookup would then find two repos."""
    for own in sorted(repo_identity(path)):
        for n, e in repos.items():
            if n != mine and name_in(own, {n} | repo_names(e) | repo_identity(checkout_of(e))):
                die(f"{path} calls itself {own}, which already names {n}, {e['path']}: change "
                    f"`name` in one checkout's {CONFIG}, or `jig repos remove {shell_word(n)}`", 2)


def repos_which(name: str | None) -> int:
    """The one lookup a skill runs for a typed repo name: the path as the list stores it, which
    is what a host's folder grant takes, or the refusal."""
    if not name:
        die("usage: jig repos which <name>", 2)
    e = repo_entry(name)
    if e is None:
        print(f"refused: {unknown_repo(name)}")
        return 1
    print(Path(e["path"]))
    return 0


def repos_alias(repos: dict, args) -> int:
    """`repos alias <repo> <alias>`: a shorthand beside the listed name, which a rename would
    replace. One alias names one repo, so one equal to any other name or alias is refused."""
    target, alias = args.kind, args.path
    if not target or not alias:
        die("usage: jig repos alias <repo> <alias> [--remove]", 2)
    name = next((n for n, e in repos.items() if name_in(target, {n} | repo_names(e))), None)
    if name is None:
        die(f"no repo named {unknown_repo(target)}", 2)
    have = sorted(repo_names(repos[name]))
    if args.remove:
        if alias not in have:
            die(f"{name} has no alias {alias}" + (f" (it has {', '.join(have)})" if have else ""), 2)
        have.remove(alias)
        print(f"{name}: alias {alias} removed")
    else:
        refuse_taken(repos, alias, name)
        refuse_own_names(repos, checkout_of(repos[name]), name)
        if alias.casefold() in {lb.casefold() for lb in {name} | repo_names(repos[name])}:
            die(f"{alias} already names {name}", 2)
        have.append(alias)
        print(f"{name}: alias {alias}")
    if have:
        repos[name]["aliases"] = sorted(have)
    else:
        repos[name].pop("aliases", None)
    save_repos(repos)
    warn_near_duplicates(repos, name)
    return 0
