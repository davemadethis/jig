"""Which repos are one family, read from each config's `head`."""
from __future__ import annotations

import functools
import json
import re
import subprocess
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import CONFIG, ROADMAP, RULES_DIR
from jig.base.files import read_text
from jig.base.git import git, main_root, texts_at
from jig.board.board import (
    Board, FLAVORS, MOVED_EXPORT_KEYS, REMOVED_FAMILY_KEYS, VISIBILITIES, config_at, config_of, docs_only, dotfolder, trunk_of, trunk_show,
    visibility_step)
from jig.registry.names import name_in
from jig.registry.registry import load_repos, repo_path
from jig.family.names import entry_of, my_entry


def family_loc(name: str) -> Path | None:
    """A family repo's checkout to read, or None: not listed, or not there."""
    loc = repo_path(name)
    return loc if loc is not None and loc.is_dir() else None


def has_commit(loc: Path, ref: str) -> bool:
    return bool(git("rev-parse", "-q", "--verify", f"{ref}^{{commit}}", cwd=str(loc)))


def newest_copy(loc: Path, branch: str) -> str:
    """The one copy of BRANCH to read in the checkout at LOC: the origin's when the checkout has no
    local one, or when its local one is behind the origin's, which the last fetch brought. The other
    is out of date, and speaks for nothing."""
    up = f"refs/remotes/origin/{branch}"
    if has_commit(loc, up) and (not has_commit(loc, f"refs/heads/{branch}") or subprocess.run(
            ["git", "merge-base", "--is-ancestor", f"refs/heads/{branch}", up], cwd=loc, capture_output=True).returncode == 0):
        return up
    return branch


@functools.cache
def repo_trunk(loc: Path) -> str:
    """Any registered repo's trunk as its checkout at LOC knows it, at its newest copy. The branch is
    the one its config names, whichever flavor's, else its origin's default branch, else a local
    `main`, else `master`, and only when it has neither, the branch it has checked out: a feature
    branch checked out there is never read as its trunk."""
    origin = git("symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", cwd=str(loc))
    t = (Board.trunk_name(loc) if any(dotfolder(loc))
         else origin.removeprefix("origin/") if origin
         else next((b for b in ("main", "master") if has_commit(loc, f"refs/heads/{b}")), None)
         or git("symbolic-ref", "--short", "-q", "HEAD", cwd=str(loc)) or "main")
    return newest_copy(loc, t)


@functools.cache
def trunk_configs(loc: Path) -> list[dict]:
    """Every config the trunk of the repo checked out at LOC may hold. A checkout can be on a branch
    with another flavor's config, which names another trunk, so what it has out only adds a place to
    look: jig's own config is always read where the checkout's `.jig` says, else on `main`, else on
    the origin's trunk, else on `master`, each at its newest copy. A config missed here is a family name the privacy search lets through."""
    paths = {f: f".{f}/process/config.json" for f in FLAVORS}
    here = {f: trunk_of(config_of(read_text(loc / p, errors="replace")))
            for f, p in paths.items() if (loc / p).is_file()}
    found: list[tuple[str, str]] = []
    def read(rev: str, flavors: list) -> None:
        texts = texts_at(rev, [paths[f] for f in flavors], loc)
        found.extend((f, t) for f in flavors if (t := texts[paths[f]]) and (f, t) not in found)
    for rev in dict.fromkeys(here.values()):
        read(newest_copy(loc, rev), [f for f in FLAVORS if here.get(f, rev) == rev])
    if "jig" not in here:
        # A flavor found on the trunk it names may have an old copy here. The first branch with a config
        # speaks alone: a repo that has one on `main` may keep an older branch, and the origin may still
        # call that one its default.
        had = {f for f, _ in found} - {"jig"}
        origin = git("symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", cwd=str(loc)).removeprefix("origin/")
        for rev in dict.fromkeys(newest_copy(loc, b) for b in ("main", origin or "main", "master")):
            read(rev, [f for f in FLAVORS if f not in had])
            if any(texts_at(rev, list(paths.values()), loc).values()):
                break
    if not found:
        read(repo_trunk(loc), list(FLAVORS))
    return [config_of(t) for _, t in found]


def trunk_config(loc: Path) -> dict:
    """What the repo checked out at LOC says of itself on its trunk, whichever flavor it runs; {} for
    one with no config there, or with more than one, which is then in no family. Beside a `.jig` in the
    checkout, only a config on the trunk that `.jig` names speaks for the repo."""
    found = trunk_configs(loc)
    if len(found) != 1 or not (loc / CONFIG).is_file():
        return found[0] if len(found) == 1 else {}
    there = texts_at(newest_copy(loc, Board.trunk_name(loc)), [f".{f}/process/config.json" for f in FLAVORS], loc)
    return found[0] if found[0] in map(config_of, there.values()) else {}


@functools.cache
def listed_config(name: str) -> dict | None:
    """The trunk config of the repo a family key names, None when it isn't on this machine."""
    loc = family_loc(name)
    return None if loc is None else trunk_config(loc)


def kind_of(conf: dict) -> str:
    """meta, para or ortho, read off a config and its head's (rules-repos.md). A head not on this
    machine reads as docs-only: a member taken for a pararepo is given no roadmap of its own."""
    if docs_only(conf):
        return "meta"
    head = links_of(conf).head
    if not head:
        return "ortho"
    theirs = listed_config(head)
    return "para" if theirs is None or docs_only(theirs) else "ortho"


class Links(NamedTuple):
    """A config's keys on other repos (rules-repos.md), each as jig reads it: a value outside its
    shape is read as unset, and family_problems refuses it."""
    head: str | None
    family: str
    visibility: str | None


def links_of(conf: dict) -> Links:
    """The one reader of a config's family keys: every other site asks it."""
    conf = conf if isinstance(conf, dict) else {}
    one = lambda v: v.strip() if isinstance(v, str) else ""
    vis = conf.get("visibility") if conf.get("visibility") in VISIBILITIES else None
    return Links(one(conf.get("head")) or None, one(conf.get("family")), vis)


class Target(NamedTuple):
    """An entry of the export list: its name, the `jig repos` name of the repo it writes, and who may read that."""
    name: str
    target: str
    visibility: str


def export_targets(raw: str) -> list[Target]:
    """The entries of an export list's text, for whoever asks only which repos they write: one that
    can't be read is left out, and jig export and the commit hook say why."""
    try:
        d = json.loads(raw) if raw and raw.strip() else {}
    except ValueError:
        return []
    entries = d.get("exports") if isinstance(d, dict) else None
    rows = [(n, *map(e.get, Target._fields[1:])) for n, e in entries.items() if isinstance(e, dict)
            ] if isinstance(entries, dict) else []
    return [Target(*row) for row in rows if all(isinstance(x, str) for x in row)]


def unrenamed(raw: str | None) -> bool:
    """Whether the roadmap text RAW still lists a scope's entries as `holds`, which no reader takes:
    each staged doc it lists reads as held by nothing."""
    return bool(re.search(r'"holds"\s*:', raw or ""))


def unrenamed_head(root: Path, conf: dict) -> str:
    """The head whose trunk roadmap is still `unrenamed`, for a member at ROOT with no roadmap of its
    own, else "". Found by CONF's `head` alone: until the head's config says `docs_only`, its
    member reads as an orthorepo."""
    head = links_of(conf).head
    loc = family_loc(head) if head and not trunk_show(root, ROADMAP) else None
    return head if loc is not None and unrenamed(trunk_show(loc, ROADMAP)) else ""


def keys_commit(root: Path, conf: dict) -> str:
    """Which commit takes the removed keys out of the config CONF of the repo at ROOT while the
    roadmap it plans from is `unrenamed`, since the hook refuses the config alone; "" when it isn't."""
    if unrenamed(trunk_show(root, ROADMAP)):
        return (f"in one commit with the rename of each `holds` to `entries` in {ROADMAP} "
                "(in a family's head, once each pararepo has committed its update)")
    head = unrenamed_head(root, conf)
    return f"in a commit after {head}'s that renames each `holds` to `entries` in its roadmap" if head else ""


def unmoved_family(conf: dict) -> str:
    """Why nothing else may be committed here, and nothing may leave, while CONF holds a key of
    REMOVED_FAMILY_KEYS, else ""."""
    held = [k for k in REMOVED_FAMILY_KEYS if k in conf]
    if not held:
        return ""
    return (f"{CONFIG} on trunk still holds {', '.join(f'`{k}`' for k in held)}, so jig can't tell what this repo may "
            f"hold or what may leave it ({RULES_DIR}/rules-repos.md). By hand first, {keys_commit(main_root(), conf) or 'in a commit of its own'}: "
            + "; ".join(f"`{k}`: {REMOVED_FAMILY_KEYS[k]}" for k in held))


def shut_in(conf: dict) -> str:
    """Why nothing may leave this repo, by a push, a release or an export, while its trunk's CONF
    holds a key that said where it could go, else ""."""
    held = [(k, why) for k, why in MOVED_EXPORT_KEYS.items() if conf.get(k)]
    return unmoved_family(conf) or "; ".join(f"{CONFIG} on trunk still holds `{k}`: {why}" for k, why in held)


def family_problems(conf: dict) -> list[str]:
    """Why a config's family keys can't be committed (rules-repos.md): judged from the config, and
    from its head's where that is on this machine."""
    out = visibility_step(conf)
    head, family, vis = (conf.get(k) for k in ("head", "family", "visibility"))
    named = lambda v: isinstance(v, str) and bool(v.strip())
    if conf.get("docs_only", True) is not True:
        out.append("`docs_only` must be true, or left out")
    if head is not None and not named(head):
        out.append("`head` must be the head's name in `jig repos`, or left out")
    if family is not None and not named(family):
        out.append("`family` must be the family's name, or left out")
    if vis is not None and vis not in VISIBILITIES:
        out.append(f"`visibility` must be public or private, not {json.dumps(vis)}")
    if head and family:
        out.append("`head` and `family` are both set: only a family's head names the family, and a head has no head")
    if named(head) and name_in(head, {conf.get("name") or ""}):
        out.append("`head` names this repo: a family's head has none, so leave the key out")
    elif named(head) and (theirs := links_of(listed_config(head) or {}).head):
        out.append(f"`head` is {head}, which names a head of its own, {theirs}: a head has no head, so name that one")
    if head and docs_only(conf):
        out.append("`head` and `docs_only` are both set: a docs-only repo is its family's head")
    return [f"{CONFIG}: {x}" for x in out]


class FamilyRecord(NamedTuple):
    """A repo's family (family_record): this repo's name, the family's name, the head's name (""
    outside a family), the checkout of each repo here (the head first), the members' names, and
    whether the head isn't on this machine."""
    me: str
    name: str = ""
    head: str = ""
    repos: dict[str, Path] = {}
    members: tuple[str, ...] = ()
    headless: bool = False

    def loc_of(self, name: str) -> Path | None:
        """The checkout of the family's repo NAME names, by its listed name or any name `jig
        repos` gives its folder; None for one the record doesn't hold."""
        if name in self.repos:
            return self.repos[name]
        p = repo_path(name)
        return next((r for r in self.repos.values() if p is not None and r.resolve() == p.resolve()), None)


def head_key(conf: dict, own: str) -> str:
    """What names a repo's family on this machine: its head's `jig repos` name, or the name its
    config gives a head not listed here; its OWN where it has no head."""
    head = links_of(conf).head
    return own if not head else entry_of(head) or head


@functools.cache
def family_heads() -> dict[str, str]:
    """{`jig repos` name: its family's head_key}, by each listed repo's trunk config: the one place
    that says which repos are a family."""
    return {n: head_key(listed_config(n) or {}, n) for n in load_repos()}


def family_record(loc: Path | None = None, conf: dict | None = None) -> FamilyRecord:
    """The family of the repo checked out at LOC (this one): the head, and each repo on this
    machine whose config names it. Every question about other repos filters it. CONF, where given,
    is this repo's config in place of its trunk's: a commit's, or one not yet committed."""
    loc = loc or main_root()
    conf = trunk_config(loc) if conf is None else conf
    me = my_entry(loc) or conf.get("name") or loc.name
    links, key = links_of(conf), head_key(conf, me)
    others = [n for n, k in family_heads().items() if k == key and n not in (key, me)]
    if not (links.head or links.family or docs_only(conf) or others):
        return FamilyRecord(me, repos={me: loc})
    members = sorted({*others, *([me] if links.head else [])}, key=str.casefold)
    at = family_loc(links.head) if links.head else loc
    here = {} if at is None else {key: at}
    here.update({n: loc if n == me else family_loc(n) for n in members})
    name = links_of(listed_config(links.head) or {}).family if links.head else links.family
    return FamilyRecord(me, name, links.head if at is None else key, here, tuple(members), at is None)


def meta_of(conf: dict) -> dict | None:
    """A metarepo's settings: its name. None in another kind."""
    return {"name": conf.get("name") or ""} if docs_only(conf) else None


def para_of(conf: dict) -> dict | None:
    """A pararepo's settings: its name and its metarepo's. None in another kind."""
    if kind_of(conf) != "para":
        return None
    return {"name": conf.get("name") or "", "metarepo": links_of(conf).head or ""}


def load_meta(trunk: str, cwd: "str | Path | None" = None) -> dict | None:
    """The metarepo settings from TRUNK, like the board: a branch can't switch its own gates off."""
    return meta_of(config_at(trunk, cwd))


def family_names_here() -> set[str]:
    """The name of every family a listed repo's trunk names, each config's where it holds two: a
    name this leaves out is one the privacy search lets through."""
    return {f for n in load_repos() if (loc := family_loc(n)) for c in trunk_configs(loc) if (f := links_of(c).family)}


def same_family(a: str | None, b: str | None) -> bool:
    """The one question every privacy search and writer asks: whether repos A and B, by any name
    or token, are one repo or have one head. A repo with no family has only itself."""
    ea, eb = entry_of(a), entry_of(b)
    if ea is None or eb is None:
        return bool(a and b and name_in(a, {b}))
    return ea == eb or family_heads()[ea] == family_heads()[eb]


def load_para(trunk: str, cwd: "str | Path | None" = None) -> dict | None:
    return para_of(config_at(trunk, cwd))


def meta_checkout(root: Path, para: dict) -> Path | None:
    """The metarepo's checkout, found by name in repos.json, or None when it isn't listed, can't
    be reached (offline, moved)."""
    p = family_loc(para["metarepo"])
    if p is None:
        return None
    # The clone's own top level: a plain folder inside this repo would answer with ours.
    top = git("rev-parse", "--show-toplevel", cwd=str(p))
    return p if top and Path(top).resolve() == p.resolve() else None


def meta_trunk(loc: Path) -> str:
    """The metarepo's trunk as its checkout at LOC knows it (repo_trunk)."""
    return repo_trunk(loc)


def family_line(rec: FamilyRecord) -> str:
    """The line `jig status` and `jig rig` print above the rest, below the links' count: the family's
    name, its head and its members here, or what can't be read without the head; "" outside a family."""
    if not rec.head:
        return ""
    if rec.headless:
        return (f"Family: its head, {rec.head}, isn't on this machine (`jig repos add`), so jig can't read the family's "
                "name, roadmap or schema, and takes this repo for a pararepo")
    return (f"Family {rec.name or f'(no `family` in the config of {rec.head})'}: head {rec.head}, "
            f"members {', '.join(rec.members) or 'none'}")
