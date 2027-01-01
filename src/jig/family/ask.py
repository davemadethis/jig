"""What a repo on another flavor says of its own items, asked through its launcher."""
from __future__ import annotations

import functools
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import DIR
from jig.base.git import cwd_env, git, show_at
from jig.board.board import dotfolder
from jig.registry.registry import repo_matches, repo_path, unknown_repo
from jig.family.family import repo_trunk

# Set for a launcher this one runs, which hands it on to whatever it runs: an asked launcher asks
# no other, so two repos that wait on each other never ask in a ring.
ASKED = "JIG_ASKED"
ASK_SECONDS = 30
ITEM_STATES = ("staged", "specced", "under way", "done", "cancelled", "unknown")


class Answer(NamedTuple):
    """What a repo said: each of its own items, id to name and state; what each waits on in other
    repos, id to `<repo>:<item id>`s; and why it is not reached, "" once it answered."""
    items: dict[str, dict]
    waits: dict[str, list[str]]
    why: str


def is_asked(loc: Path) -> bool:
    """Whether the repo at LOC is asked, not read: it runs another flavor, or two at once, which no
    reader picks between."""
    flavor, two = dotfolder(loc)
    return bool(two) or flavor not in ("", DIR)


def ask(loc: Path) -> Answer:
    """The repo at LOC's own `roadmap --json`, asked once per command."""
    return _ask(loc.resolve())


def launcher_of(loc: Path) -> tuple[str, str]:
    """The path of the launcher trunk holds in the repo at LOC; "" and why when it has none."""
    flavor, two = dotfolder(loc)
    if not flavor:
        return "", two or "no .jig, .cjig or .fjig there holds process/config.json"
    path, trunk = f"{flavor}/{flavor[1:]}.py", repo_trunk(loc)
    for p in (path, f"{flavor}/process/config.json"):
        if not show_at(trunk, p, loc):
            return "", f"{trunk} there has no {p}"
    return path, ""


def launch(loc: Path, launcher: str, words: list[str], seconds: int, env: dict | None = None, **streams) -> int:
    """The exit code of LAUNCHER, a path `launcher_of` gave, run on WORDS in the repo at LOC. What runs is
    trunk's copy, in a temporary folder: the checkout may hold a branch's. Its flavor's process folder is
    beside it, as it is there: `jig update` takes a template missing there for one jig dropped."""
    tmp, own = Path(tempfile.mkdtemp(prefix="jig-ask-")), dict(cwd_env(loc) or os.environ)
    try:
        # An index of its own, so the repo's is neither read nor locked.
        subprocess.run(["git", "--git-dir", git("rev-parse", "--absolute-git-dir", cwd=loc), "--work-tree", str(tmp),
                        "restore", "--source", repo_trunk(loc), "--worktree", "--", launcher,
                        f"{launcher.split('/')[0]}/process"],
                       cwd=tmp, env={**own, "GIT_INDEX_FILE": str(tmp / "index")}, check=True)
        return subprocess.run([sys.executable, str(tmp / launcher), *words], cwd=loc, timeout=seconds,
                              env={**own, **(env or {})}, **streams).returncode
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def hear(loc: Path, launcher: str, words: list[str], env: dict | None = None) -> tuple[int, str, str]:
    """`launch` for ASK_SECONDS at most: the exit code, what it printed, and its last line on stderr."""
    # Into files: a process the launcher left behind would hold a pipe open past the time limit.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        code = launch(loc, launcher, words, ASK_SECONDS, env, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
        said = []
        for f in (out, err):
            f.seek(0)
            said.append(f.read().decode("utf-8", errors="replace"))
    return code, said[0], (said[1].strip().splitlines() or ["nothing on stderr"])[-1]


@functools.cache
def _ask(loc: Path) -> Answer:
    none = lambda why: Answer({}, {}, why)
    if os.environ.get(ASKED):
        return none("another repo's launcher asked for this, and an asked launcher asks no other")
    launcher, why = launcher_of(loc)
    if why:
        return none(why)
    said = f"its `{launcher} roadmap --json`"
    try:
        code, out, last = hear(loc, launcher, ["roadmap", "--json"], {ASKED: "1"})
        data = json.loads(out)
    except ValueError:
        return none(f"{said} printed no JSON (exit {code}: {last})")
    except subprocess.TimeoutExpired:
        return none(f"{said} gave no answer in {ASK_SECONDS} seconds")
    except OSError as e:
        return none(f"{said} didn't run: {e}")
    items = data.get("items") if isinstance(data, dict) and data.get("interop_version") == 1 else None
    if not isinstance(items, dict):
        return none(f"{said} has no `interop_version` 1 with `items`")
    waits: dict[str, list[str]] = {}
    for w in data["waits"] if isinstance(data.get("waits"), list) else []:
        if isinstance(w, dict) and isinstance(w.get("from"), str) and isinstance(w.get("target"), str):
            waits.setdefault(w["from"], []).append(w["target"])
    return Answer({i: {"name": str(e.get("name") or i), "state": s if (s := e.get("state")) in ITEM_STATES else "unknown"}
                   for i, e in items.items() if isinstance(e, dict)}, waits, "")


def unanswered(name: str) -> str:
    """Why the repo NAME, asked for its items, gave none; "" for one that did, or that isn't asked."""
    loc = repo_path(name)
    return ask(loc).why if loc is not None and is_asked(loc) else ""


def unreached(name: str) -> str:
    """Why the repo NAME can't be read: a name that finds several repos says so, never one of them."""
    if len(repo_matches(name)) > 1:
        return unknown_repo(name)
    if why := unanswered(name):
        return f"{name}: {why}"
    return f"{name} isn't on this machine (`jig repos add {name} <path>`)"
