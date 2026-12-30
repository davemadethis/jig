"""What a docs-only repo's change must hold."""
from __future__ import annotations

from jig.base.paths import DIR, is_idea, is_record
from jig.base.git import (
    changed_paths, diff_names, git, merging_commits, on_trunk, releases_made, show_at)
from jig.board.board import Board, config_at, docs_only
from jig.systems.owners import code_endings
from jig.decisions.records import read_record, superseded_by


def meta_rules(board: "Board", staged: bool) -> list[str]:
    """M1 and M4: what may be committed to a metarepo."""
    trunk = board.trunk
    paths = changed_paths(trunk, staged)
    # M1 docs only: the checker and its scripts live in .jig/, like any jig repo's
    out = [f"M1 a metarepo holds no code: {p}" for p in paths
           if p.endswith(code_endings(board.data)) and not p.startswith(f"{DIR}/")]
    # A detached HEAD at trunk (or behind it) is trunk all the same: `git push origin
    # HEAD:main` lands what is committed there.
    if not merging_commits() and on_trunk(trunk, git("branch", "--show-current")) \
            and (unmerged := needs_merge("HEAD", *(["--cached"] if staged else []))):
        out.append(f"M4 {trunk} takes only merges, and this changes {', '.join(unmerged)}: commit on a branch")
    return out


def needs_merge(was: str, *now: str) -> list[str]:
    """M4's one judge: the paths a change to a metarepo's trunk may take only by a merge, from the
    commit WAS to NOW (git diff's other side), a deletion and both sides of a rename included. It
    keeps jig's own bookkeeping (the board, handoffs), which the hubnode commits on trunk, and the
    deletion of a superseded record, whose status M2 checked when a merge brought it. A record or an
    idea is no bookkeeping: it is reviewed work, like the pages that cite it."""
    paths = [p for p in diff_names("--no-renames", was, *now) if not p.startswith(f"{DIR}/") or reviewed_log(p)]
    if not paths or not docs_only(config_at(was)):
        return []                         # the commit that makes it a metarepo: nothing is gated yet
    gone = set(diff_names("--no-renames", "--diff-filter=D", was, *now))
    return [p for p in paths
            if not (p in gone and is_record(p) and superseded_by(read_record(p, show_at(was, p))))]


def meta_problems(trunk: str, rev: str = "", tag: str = "") -> list[str]:
    """What makes a metarepo's history unreleasable: a commit on trunk that is no merge (M4).
    Shared by release and pre-push, because a fast-forward runs no hook. REV is the commit to
    judge as trunk, when it isn't trunk's ref: what a push sends to it, or as TAG. The history judged
    starts at the last release `jig release` made: a version tag made by hand judged nothing. Before
    the first, it starts at the remote's copy of trunk: refusing what is published undoes nothing. A TAG
    being sent is judged from the release before it, never on its own word."""
    out: list[str] = []
    made = releases_made()
    last = next((t for t in made if t != tag), "") or remote_copy(trunk)
    own = git("rev-parse", f"{tag}^{{commit}}") if tag in made else ""
    rng = f"{last}..{rev or trunk}" if last else rev or trunk
    for line in git("rev-list", "--first-parent", "--parents", rng).splitlines():
        commit, *parents = line.split()
        if len(parents) != 1:
            continue                      # a merge, or the root commit, which predates the gates
        if commit == own:
            continue                      # the release's own commit, the one jig writes outside a merge
        if files := needs_merge(parents[0], commit):
            out.append(f"M4 {commit[:12]} is on {tag or trunk} without a merge ({git('log', '-1', '--format=%s', commit)}): "
                       f"it changes {', '.join(files)}")
    return out


def remote_copy(trunk: str) -> str:
    """The commit the remote's TRUNK was at when this clone last saw it, "" where it has none. The
    remote is the one a plain push goes to: the one TRUNK tracks, else origin, else the first."""
    remotes = git("remote").splitlines()
    remote = git("config", f"branch.{trunk}.remote") or ("origin" if "origin" in remotes else "".join(remotes[:1]))
    return git("rev-parse", "-q", "--verify", f"refs/remotes/{remote}/{trunk}") if remote else ""


def reviewed_log(path: str) -> bool:
    """A file of the metarepo's decisions, which reach its trunk only by a merge (M4): a record,
    or an idea."""
    return is_record(path) or is_idea(path)
