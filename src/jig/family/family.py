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
from jig.base.git import cwd_env, git, main_root, objects_at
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


def contains(loc: Path, new: str, old: str) -> bool:
    """Whether the ref NEW holds every commit of OLD, in the checkout at LOC."""
    return subprocess.run(["git", "merge-base", "--is-ancestor", old, new], cwd=loc, env=cwd_env(loc),
                          capture_output=True).returncode == 0


def newest_copy(loc: Path, branch: str) -> str:
    """The one copy of BRANCH to read in the checkout at LOC: the origin's when the checkout has no
    local one, or when its local one is behind the origin's, which the last fetch brought. The other
    is out of date, and speaks for nothing."""
    up, here, at = f"refs/remotes/origin/{branch}", f"refs/heads/{branch}", branch_configs(loc)
    return up if up in at and (here not in at or contains(loc, up, here)) else here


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
    return newest_copy(loc, t).removeprefix("refs/heads/")


@functools.cache
def branch_configs(loc: Path) -> dict[str, list[dict]]:
    """{ref: each flavor's config there} for every branch of the repo checked out at LOC and every
    copy its origin has, whatever is checked out."""
    refs = [r for r in git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes/origin", cwd=str(loc)).splitlines()
            if r != "refs/remotes/origin/HEAD"]
    ids = objects_at([f"{r}:.{f}/process/config.json" for r in refs for f in FLAVORS], loc)
    text = functools.cache(lambda i: config_of(git("cat-file", "blob", i, cwd=str(loc))))
    return {r: [text(ids[n][0]) for f in FLAVORS if (n := f"{r}:.{f}/process/config.json") in ids] for r in refs}


def every_config(loc: Path) -> list[dict]:
    """Every config on any branch of the repo at LOC. The privacy search refuses each name one gives:
    one left out is a name it lets through."""
    return [c for confs in branch_configs(loc).values() for c in confs]


@functools.cache
def trunk_said(loc: Path) -> tuple[dict, str]:
    """What the repo checked out at LOC says of itself on its trunk, whichever flavor it runs, or {}
    and why its family can't be told. The trunk may be its origin's default branch, `main` (`master`
    where no `main` has a config), or the one a config it has checked out names. A branch whose config
    names another that is here leaves it to that one. A branch the origin's default contains is out of
    date, and so is a `master` that `main` contains: a rename leaves one. Every config left must name
    one head and one family, since nothing says which of them is the trunk's; a second flavor's, or a
    trunk that isn't here, changes nothing by itself. Where no branch is left, a trunk that is here with
    no config puts the repo in no family; else (two that each name the other) every branch's config is
    held to that same test."""
    at, ref = branch_configs(loc), functools.cache(lambda b: newest_copy(loc, b))
    origin = git("symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", cwd=str(loc)).removeprefix("origin/")
    out = [trunk_of(config_of(read_text(p, errors="replace"))) for f in FLAVORS if (p := loc / f".{f}/process/config.json").is_file()]
    names = list(dict.fromkeys([origin, *out, next((b for b in ("main", "master") if at.get(ref(b))), "main")]))
    for b in names:     # grows as a branch's config names another
        names += [t for t in map(trunk_of, at.get(ref(b), [])) if t not in names]
    said = {b: confs for b in names if (confs := at.get(ref(b))) and not all(t != b and ref(t) in at for t in map(trunk_of, confs))}
    old = lambda b: any(k in said and k != b and contains(loc, ref(k), ref(b)) for k in (origin, *(["main"] if b == "master" else [])))
    live = {b: confs for b, confs in said.items() if not old(b)}
    says = lambda confs: {(entry_of(k.head) or k.head, k.family.casefold()) for k in map(links_of, confs)}
    lost, heard = not live, set()
    if lost and any(at.values()) and (bare := next((b for b in names if at.get(ref(b)) == []), "")):
        return {}, f"no jig on its trunk, {bare}: set it up there"
    for r in dict.fromkeys([*map(ref, names), *at]) if lost else ():     # one branch for each answer: a repo can have a hundred
        if says(at.get(r, [])) - heard:
            heard |= says(at[r])
            live[r.removeprefix("refs/heads/").removeprefix("refs/remotes/")] = at[r]
    left = [c for confs in live.values() for c in confs]
    if len(says(left)) > 1:
        return {}, (f"{' and '.join(live)} don't name the same family, and none can be told to be its trunk: there, "
                    "commit a config on the trunk whose `trunk` names that branch" if lost and len(live) > 1 else
                    f"{' and '.join(live)} don't name the same family, and nothing says which is its trunk: there, run "
                    "`git remote set-head origin -a`, or delete the branch that is out of date" if len(live) > 1 else
                    f"the two flavors' configs on {next(iter(live))} don't name the same family: remove the folder of the one it doesn't run")
    return (left or [{}])[0], ""


def trunk_config(loc: Path) -> dict:
    return trunk_said(loc)[0]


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
    """The name of every family a listed repo names on any branch: a name this leaves out is one the
    privacy search lets through."""
    return {f for n in load_repos() if (loc := family_loc(n)) for c in every_config(loc) if (f := links_of(c).family)}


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
