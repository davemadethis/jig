"""The config and the open jobs: their fields, reading them from trunk, and saving them."""
from __future__ import annotations

import json
from pathlib import Path

from jig.base.paths import CHANGELOG, CONFIG, DIR, EXPORT, JOBS, OLD_EXPORT
from jig.base.git import die, git, in_index, main_root, read_raw, show_at, worktrees_dir
from jig.base.files import read_text, write_text
from jig.board.map import (
    DOCMAP_KEYS, MAP_UNMOVED, SYSTEMS, SYSTEMS_KEYS, map_unmoved, read_systems_text, save_systems,
    systems_board, with_map)

# A merged job has no state: its entry is gone, deleted in its merge commit.
STATES = ["claimed", "building", "ready", "gated", "parked"]
# The layout this copy of jig writes into the config's "version". A format change bumps it and
# ships a check with hand steps: update converts nothing, and refuses a repo on another stamp.
STAMP = 19
BOARD_DEFAULTS = {
    "version": STAMP,
    "name": "",            # init and update fill it with the folder name; staging's targets match it
    "flavor": "jig",       # which jig the repo runs (docs/interoperability.md, Declaration)
    # Who may read the repo (rules-repos.md): in every config. What ties it to other repos
    # (docs_only, head, family) is written only where it holds.
    "visibility": None,
    "trunk": "main",
    "common": ["AGENTS.md", "docs/**", f"{DIR}/**"],
    "append_files": ["AGENTS.md", "CHANGELOG.md"],
    "reserve": {},         # counter: {"pattern": regex with one group, "files": [globs], "unique": bool}
    "release": {"artifacts": []},   # globs release.sh must produce; `notes`, a path with {version}, when the notes aren't RELEASE_NOTES
    # Whether a board's datasheets are committed ("commit") or gitignored ("ignore"). Left
    # unset, the hardware skill asks once, the next time it writes a page: a public repo may
    # not be allowed to redistribute vendor PDFs, so it's the repo's call.
    "reference_files": "",
}
KIND_NAMES = {"ortho": "an orthorepo", "meta": "a metarepo", "para": "a pararepo"}
VISIBILITIES = ("public", "private")
# The config keys that said a repo's kind and family before docs_only, head and family did, each
# with its hand step. While trunk's config holds one, jig can't tell what the repo may hold or
# what may leave it, so nothing else is committed, pushed, released or exported.
REMOVED_FAMILY_KEYS = {
    "kind": "delete the key, and in a docs-only repo set `docs_only: true`",
    "type": "a family has no type: delete the key",
    "members": "each member names its `head`, and the head sets `family`, the family's name; a repo a "
               f"private one exports to goes in {EXPORT}; then delete the key",
    "meta": "name that repo in `head`, then delete the key",
    "paras": "each of them names this repo in its own `head`; delete the key",
    "pair": f"give the public its entry in {EXPORT} (rules-export.md), then delete the key",
    "side": "say `visibility`, public or private, then delete the key",
}
# The config's old list of export targets. An empty one holds nothing. One naming a repo stops every
# way out until it moves: with no entry in EXPORT, jig wouldn't know this repo must not be pushed
# where anyone can read.
MOVED_EXPORT_KEYS = {"publics": f"the repos this one exports to are the entries of {EXPORT} (rules-export.md, The export "
                                "list): give each there, then delete the key"}
# Board keys a jig feature used that is gone: the commit hook refuses a config holding one, and
# update names it, with the hand step.
GONE_BOARD_KEYS = {"stubnodes": "a hubnode on a second machine is gone (remote control reaches the one hubnode): delete the key",
                   "pin": "a citing repo records the text it holds in its cites list (rules-docs.md, Cites): delete the key",
                   "contract_paths": "a row of the cites list guards the files that follow another repo's text "
                                     "(rules-docs.md, Cites): delete the key",
                   **MOVED_EXPORT_KEYS, **REMOVED_FAMILY_KEYS}
# Board keys jig reads but never writes: absent means jig's defaults, so update adds none of
# them. Each new optional key goes here, or update calls it unknown.
BOARD_OPTIONAL = (
    "docs_only",           # true in a repo that holds docs and no code (rules-repos.md)
    "head",                # the `jig repos` name of the repo that heads this one's family
    "family",              # the family's name, in its head only
    "derived_files",       # globs derive.sh writes; jig merge commits what they match
    "roles",               # overrides ROLES' tiers and efforts, each with a reason
    "findings",            # {"<kind>:<path>": "approved" | "deferred: <where>" | "exception: <reason>"}: the owner's answer to each finding
    "data",                # the repo's database (rules-data.md): DATA_FIELDS
    "firmware",            # true: the repo builds firmware, so it follows rules-firmware.md
    "hazards",             # what the product could harm once relied on: a list from HAZARDS
    "exposure",            # who relies on it today: one of EXPOSURES, raised only at a release
    "hazard_signoffs",     # {hazard: YYYY-MM-DD}: the day the owner signed off each of SIGNED_HAZARDS
    "tuneup_snooze_until", # YYYY-MM-DD: no tune-up advice until after that day
    "held",                # true in a docs repo whose text other repos hold a tag of (rules-docs.md, Cites)
)
# rules-data.md (Hazards and exposure): the two lists the config's values come from, in this order.
HAZARDS = ("private data", "credentials", "money", "legal limits", "a physical device", "an open network port",
           "deleting what cannot be restored")
EXPOSURES = ("the owner", "invited people", "the public")
# The hazards gated by the privacy search when exposure rises. It knows no key or password by its look,
# so credentials wait on the owner's dated word too, as every hazard without a check of its own does.
SEARCHED_HAZARDS = ("private data", "credentials")
SIGNED_HAZARDS = tuple(h for h in HAZARDS if h != "private data")


def save_board(root: Path, data: dict) -> None:
    """Write and stage the board's config and the systems map DATA holds, each in its own file."""
    if map_unmoved(root):
        die(MAP_UNMOVED, 2)
    (root / CONFIG).parent.mkdir(parents=True, exist_ok=True)
    write_text(root / CONFIG, json.dumps(config_only(data), indent=2) + "\n")
    save_systems(root, data)
    git("add", "--", CONFIG, SYSTEMS, check=True)


def config_only(data: dict) -> dict:
    """DATA without the map's keys: what config.json holds."""
    return {k: v for k, v in data.items() if k not in DOCMAP_KEYS and k not in SYSTEMS_KEYS}


class Board:
    """The config and the open jobs, read together: every rule needs both."""
    def __init__(self, root: Path, data: dict, jobs: dict):
        self.root, self.data, self.jobs = root, data, jobs

    @classmethod
    def load(cls, root: Path, *, working_tree: bool = False) -> "Board":
        """Read the board from TRUNK by default, so a branch cannot edit the rules
        it is judged by. working_tree=True is for the hubnode, who writes it."""
        base = main_root()
        if not working_tree:
            trunk = cls.trunk_name(base)
            raw = show_at(trunk, CONFIG)
            if raw:
                return cls(base, with_map(json.loads(raw), show_at(trunk, SYSTEMS)),
                           json.loads(show_at(trunk, JOBS) or "{}"))
        if not (base / CONFIG).exists():
            die(f"no board at {CONFIG}. Run: jig init", 2)
        jobs = (base / JOBS)
        return cls(base, with_map(json.loads(read_text((base / CONFIG))), read_systems_text(base)),
                   json.loads(read_text(jobs)) if jobs.exists() else {})

    @staticmethod
    def trunk_name(root: Path) -> str:
        """The trunk the config of the repo checked out at ROOT names, whichever flavor's it is; the
        first in FLAVORS where the checkout holds two."""
        found = (root / f".{f}" / "process" / "config.json" for f in FLAVORS)
        return next((trunk_of(config_of(read_text(p, errors="replace"))) for p in found if p.is_file()), "main")

    def save(self) -> None:
        """Only the jobs: nothing the hubnode does day to day changes the config."""
        write_text(self.root / JOBS, json.dumps(self.jobs, indent=2) + "\n")

    @property
    def trunk(self) -> str:
        return self.data.get("trunk", "main")

    def open_jobs(self) -> dict:
        return self.jobs        # a merge deletes the entry, so every one is open

    # A job's branch is its name and its worktree is under .git/jig/worktrees/. Only a job
    # adopted on another branch, or checked out elsewhere, stores the value that differs.
    def branch(self, name: str) -> str:
        return (self.jobs.get(name) or {}).get("branch") or name

    def worktree(self, name: str) -> str:
        return (self.jobs.get(name) or {}).get("worktree") or f"{worktrees_dir()}/{self.branch(name)}"

    def job_for_branch(self, branch: str) -> tuple[str, dict] | tuple[None, None]:
        for name, job in self.jobs.items():
            if self.branch(name) == branch:
                return name, job
        return None, None


def gone_key_rules(staged: bool) -> list[str]:
    """The config's keys of features jig no longer has, each with its hand step."""
    try:
        cfg = json.loads(in_index(CONFIG, staged) or "{}")
    except ValueError:
        return []
    return [f"{CONFIG}: `{k}`: {why}" for k, why in GONE_BOARD_KEYS.items() if isinstance(cfg, dict) and k in cfg]


def append_globs(board: "Board") -> list[str]:
    """The board's append files, and the changelog in every repo: any job may add to it, so two
    jobs' lines at one spot are the conflict sync resolves by itself. A record is a file of its
    own, so two jobs' records never meet."""
    return [*board.data.get("append_files", []), CHANGELOG]


def export_unmoved(root: Path) -> str:
    """The hand step for an export list still at OLD_EXPORT, else ""."""
    if not (root / OLD_EXPORT).is_file():
        return ""
    return (f"the export list is {EXPORT}, and nothing reads this file: write each entry there, its key as `target`, "
            "`public` as `paths`, `check` as `standalone_check`, with its `visibility` (rules-export.md, The export "
            "list), and delete this one, in one trunk commit")


def config_of(raw: str) -> dict:
    """A config's text as a dict: {} when there is none or it isn't a JSON object."""
    try:
        conf = json.loads(raw) if raw and raw.strip() else {}
    except ValueError:
        return {}
    return conf if isinstance(conf, dict) else {}


def trunk_of(conf: dict) -> str:
    """The trunk a config names: `main` where it names none, or one that isn't text (missing_keys says so)."""
    t = conf.get("trunk")
    return t if isinstance(t, str) and t else "main"


FLAVORS = ("jig", "cjig", "fjig")


def dotfolder(loc: Path) -> tuple[str, str]:
    """The dotfolder of the repo checked out at LOC, whichever flavor's: the one that holds
    process/config.json. ("", "") when none does, and ("", why) when more than one does."""
    found = [f".{f}" for f in FLAVORS if (loc / f".{f}" / "process" / "config.json").is_file()]
    if len(found) > 1:
        return "", (f"{' and '.join(found)} each hold process/config.json, and a repo runs one flavor: "
                    "remove the folder of each it doesn't run")
    return (found[0] if found else ""), ""


def config_at(rev: str, cwd: "str | Path | None" = None) -> dict:
    return config_of(show_at(rev, CONFIG, cwd))


def config_here(root: Path) -> dict:
    """The config in ROOT's working tree, as it is now."""
    p = (root / CONFIG)
    return config_of(read_text(p, errors="replace") if p.is_file() else "")


def docs_only(conf: dict) -> bool:
    """Whether a repo holds docs and no code, as its config says."""
    return conf.get("docs_only") is True


def missing_keys(conf: dict, flavor: str = "jig") -> dict[str, str]:
    """{key: its hand step} for each of the four keys every flavor's config must hold that CONF lacks
    or gives a value no reader can use. A config that can't be read has the one step for the file."""
    if not conf:
        return {"config": "it can't be read as a JSON object, or it is empty: fix it by hand, in a commit on its trunk"}
    need = {"name": "the repo's name", "flavor": f"`{flavor}`", "version": "the version of its layout",
            "trunk": "the trunk branch's name"}
    wrong = {k: "is missing" for k in need if conf.get(k) in (None, "")}
    wrong.update({k: "isn't text" for k in ("name", "trunk") if k not in wrong and not isinstance(conf[k], str)})
    if "flavor" not in wrong and conf["flavor"] != flavor:
        wrong["flavor"] = "isn't this folder's"
    return {k: f"`{k}` {wrong[k]}: set it to {v}, by hand, in a commit on its trunk"
            for k, v in need.items() if k in wrong}


def visibility_step(conf: dict) -> list[str]:
    """The hand step a config that names no visibility needs: the hook refuses it, and update lists it."""
    return [] if conf.get("visibility") is not None else [
        "`visibility` must be public or private: it has none; set it by hand, the owner's word (rules-repos.md)"]


def is_meta(root: Path) -> bool:
    return docs_only(config_here(root))


def trunk_show(loc: Path, path: str) -> str | None:
    """PATH on the trunk of the repo checked out at LOC, None where it has no such file: the
    one read of another repo's text."""
    return show_at(Board.trunk_name(loc), path, loc) or None


def own_name(root: Path) -> str:
    """The name ROOT's repo goes by in its own records: its board's, else its folder's."""
    for f in (CONFIG,):
        try:
            if (root / f).is_file() and (n := json.loads(read_raw(root / f) or "{}").get("name")):
                return n
        except (ValueError, AttributeError):
            pass
    return root.name


def has_database(conf: dict) -> bool:
    """Whether a repo has a database under the data ruleset: its config sets `data`, and it isn't
    docs-only, since a docs-only head sets `data.schema` for its members alone."""
    return isinstance(conf.get("data"), dict) and not docs_only(conf)


def data_repo(root: Path) -> bool:
    return has_database(config_here(root))


def firmware_repo(root: Path) -> bool:
    """A repo under the firmware ruleset: its config sets `firmware`, or its systems map lists a
    board, which almost certainly runs firmware."""
    return config_here(root).get("firmware") is True or bool(systems_board(read_systems_text(root)).get("boards"))
