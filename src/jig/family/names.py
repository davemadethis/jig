"""How one repo names another in text."""
from __future__ import annotations

import functools
import json
import re
from pathlib import Path

from jig.base.paths import CONFIG
from jig.base.git import git, main_root
from jig.base.files import read_text
from jig.registry.names import REPO_TOKEN, name_in, repo_token, token_key, token_names
from jig.registry.registry import checkout_of, load_repos, repo_identity, repo_matches, repo_names
from jig.family.family import family_names_here, same_family


def with_names(text: str) -> str:
    """TEXT with each token's repo, or family, beside it, for this machine's reader only: never written."""
    key = token_key()
    if not key or not REPO_TOKEN.search(text):
        return text
    names = token_names()
    names.update({repo_token(f, key): f"family {f}" for f in family_names_here().values()})
    return REPO_TOKEN.sub(lambda m: f"{m.group()} ({names[m.group()]})" if m.group() in names else m.group(), text)


def my_entry(me: Path | None = None) -> str | None:
    """The `jig repos` name of the repo checked out at ME (this one): by its folder, or by where it
    is fetched from, so a second clone of it is the same repo."""
    me = me or main_root()
    here = remote_address(me)
    # A clone made from this checkout's folder is fetched from it: the same repo too.
    mine = {here, me.resolve().as_posix().casefold()} - {""}
    for n, e in load_repos().items():
        path = checkout_of(e)
        there = remote_address(path)
        if path.resolve() == me.resolve() or there in mine or (
                there and not https_form(there) and Path(there).resolve().as_posix().casefold() in mine):
            return n
    return None


def entry_of(name: str | None) -> str | None:
    found = repo_matches(name) if name else []
    return found[0] if len(found) == 1 else None


def repo_ref(name: str, me: Path | None = None) -> str:
    """How text jig writes in the repo at ME (this one) names repo NAME: as written inside its
    family, its token outside it; with no key yet its name, which the commit hook then refuses
    with the way to make the key. A token is returned as it is."""
    name = (name or "").strip()
    if REPO_TOKEN.fullmatch(name):
        return name
    mine = my_entry(me)
    if mine is not None and same_family(mine, name):
        return name
    return repo_token(entry_of(name) or name) or name


def with_tokens(names: set[str]) -> set[str]:
    """NAMES and, for each a `jig repos` entry answers to, the other way text writes that repo:
    its token beside a name, its name beside a token. So a reader that matches names finds a
    repo whichever way a file wrote it."""
    out = set(names)
    if not token_key():
        return out
    for n in names:
        found = repo_matches(n) if n else []
        if len(found) == 1:
            out |= {found[0], repo_token(found[0]) or ""}
    return out - {""}


def entry_labels(name: str, e: dict) -> set[str]:
    """Every name a listed repo goes by: the listed one, its aliases, its folder, its own."""
    return {n for n in {name, Path(e["path"]).name} | repo_names(e) | repo_identity(checkout_of(e)) if n}


@functools.cache
def remote_address(path: Path) -> str:
    """Where a checkout is fetched from, as anyone would write it; empty when it has no remote."""
    url = git("remote", "get-url", "origin", cwd=str(path)) if (path / ".git").exists() else ""
    return ((https_form(url) or url).removesuffix("/").removesuffix(".git")).casefold()


def https_form(url: str) -> str | None:
    """URL as anyone would fetch it, sign-in left out; None for a folder on this machine."""
    m = re.match(r"(https?|ssh|git)://(?:[^/@]*@)?([^/]+)/(.+)$", url)
    if m:
        scheme = "http" if m.group(1) == "http" else "https"
        host = m.group(2) if m.group(1).startswith("http") else m.group(2).split(":")[0]
        return f"{scheme}://{host}/{m.group(3)}"
    m = re.match(r"(?:[^/@:\\]+@)?([^/:\\]{2,}):(?!//)(.+)$", url)
    return f"https://{m.group(1)}/{m.group(2).lstrip('/')}" if m and not Path(url).exists() else None


def this_repo_names(root: Path) -> set[str]:
    # The name from the trunk checkout's config alone: its jobs.json may be mid-edit, and a
    # handoff reading this must not fail on it.
    try:
        name = json.loads(read_text(main_root() / CONFIG)).get("name")
    except (OSError, ValueError, AttributeError):
        name = None
    names = {"this", name or main_root().name}
    # and any alias you gave this checkout in repos.json
    names |= {lb for n, e in load_repos().items() if checkout_of(e).resolve() == main_root().resolve()
              for lb in {n} | repo_names(e)}
    return with_tokens(names - {""})


def names_this_repo(name: str | None, root: Path) -> bool:
    return name_in(name, this_repo_names(root))


def addressed_here(to: str, root: Path) -> bool:
    """A typed repo name (a message's `to`, a staged file's `target`) finds this repo by the
    lookup `which`, `inbox check` and `staging check` use, or is `this`; a repo missing from the
    list answers to its own names. A name more than one entry answers to finds none."""
    here = main_root().resolve()
    found = repo_matches(to) if to else []
    if found:
        return len(found) == 1 and checkout_of(load_repos()[found[0]]).resolve() == here
    if any(checkout_of(e).resolve() == here for e in load_repos().values()):
        return to == "this"
    return names_this_repo(to, root)
