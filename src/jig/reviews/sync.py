"""Bringing trunk into a job, and what changed since a commit."""
from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from jig.base.paths import CITES, DEFERRED_DIR, DIR, HANDOFFS, SETUP
from jig.base.git import (
    blob, blobs_at, die, git, git_version, matches, read_raw, show_at, write_raw)
from jig.base.files import run_repo_script
from jig.board.board import Board, append_globs, config_at
from jig.cites.cites import restamp_only


def run_setup(root: Path) -> None:
    """Make this checkout runnable with its own .jig/process/scripts/setup.sh — the checkout's copy, not
    trunk's: it judges nothing, and must match the files checked out. Its output goes to
    stderr so whoever made the checkout sees it. A failure is reported and fails nothing,
    because the checkout exists either way."""
    script = root / SETUP
    if not script.exists():
        return
    print(f"jig: setting up {root} with {DIR}/process/scripts/setup.sh", file=sys.stderr)
    rc = run_repo_script(root, script)
    if rc:
        print(f"jig: {DIR}/process/scripts/setup.sh exited {rc} in {root}. Fix it, then run it again "
              f"in {root}.", file=sys.stderr)


def open_changes(board: "Board") -> dict[str, list[str]]:
    """What each open job's branch changed. A file a job moved away is as much its change as one
    it edited."""
    return {on: git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames",
                    f"{board.trunk}...{board.branch(on)}").splitlines() for on in board.open_jobs()}


CONFLICT = re.compile(
    r"^<<<<<<< .*?\n(?P<ours>.*?)^\|\|\|\|\|\|\| .*?\n(?P<base>.*?)^=======\r?\n"
    r"(?P<theirs>.*?)^>>>>>>> .*?\n",
    re.S | re.M,
)


def resolve_appends(path: Path) -> bool:
    """Resolve conflicts where both sides only added at the same spot. True if clean."""
    text, ok = resolved_appends(read_raw(path))
    write_raw(path, text)
    return ok


def resolved_appends(text: str) -> tuple[str, bool]:
    out, pos, ok = [], 0, True
    for m in CONFLICT.finditer(text):
        out.append(text[pos:m.start()])
        if m.group("base").strip() == "":
            out.append(m.group("theirs") + m.group("ours"))  # trunk's lines, then ours
        else:
            ok = False
            out.append(m.group(0))
        pos = m.end()
    out.append(text[pos:])
    return "".join(out), ok


def cmd_sync(root: Path, args) -> int:
    board = Board.load(root)
    trunk = board.trunk
    branch = git("branch", "--show-current")
    name, job = board.job_for_branch(branch)
    if not name:
        die("not on a job branch")
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD"):
        die("a merge is still open here: resolve its conflicts, settle what the hook refused, then `git commit`; "
            "or `git merge --abort` to drop it and `jig sync` again")
    if git("status", "--porcelain"):
        die("commit or stash first: the tree is dirty")
    stuck = merge_trunk(board, root)
    if stuck is None:
        print(f"merged {trunk}; nothing to resolve")
        return 0
    if stuck:
        print(f"resolve by hand, then `git commit` and `./{SETUP}`:", file=sys.stderr)
        for f in stuck:
            print(f"  {f}", file=sys.stderr)
        return 1
    print(f"merged {trunk}; append conflicts resolved automatically")
    return 0


def merge_trunk(board: "Board", here: Path) -> list[str] | None:
    """Merge trunk into the checkout at HERE, resolving append-only conflicts in append_files.
    None: git merged it cleanly. []: resolved and committed. Otherwise the files left for a
    hand, with the merge still in progress."""
    p = subprocess.run(["git", "-c", "merge.conflictStyle=diff3", "merge", "--no-edit", board.trunk],
                       stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", cwd=here)
    if p.returncode == 0:
        return None
    append_files = append_globs(board)
    stuck = []
    for f in git("diff", "--name-only", "--diff-filter=U", cwd=str(here)).splitlines():
        if matches(f, append_files) and resolve_appends(here / f):
            git("add", "--", f, cwd=str(here))
        else:
            stuck.append(f)
    if stuck:
        return stuck
    git("commit", "--no-edit", check=True, cwd=str(here))
    # git runs post-merge only for a merge it finished itself, not this one.
    run_setup(here)
    return []


def replay_sync(job: str, trunk: str) -> tuple[str, list[str]] | None:
    """git's half of `jig sync` merging TRUNK into JOB, written nowhere: the tree, with conflict
    markers in diff3 style, and the conflicted files. None when git can't (older than 2.38)."""
    p = subprocess.run(["git", "-c", "merge.conflictStyle=diff3", "merge-tree", "--write-tree",
                        "--name-only", "--no-messages", job, trunk], capture_output=True, text=True, encoding="utf-8", errors="replace")
    tree, *conflicted = p.stdout.splitlines() or [""]
    return (tree, conflicted) if p.returncode in (0, 1) and tree else None


def sync_resolutions(job: str, files: list[str]) -> dict[str, str] | None:
    """FILES as `jig sync` would leave them after merging trunk (HEAD) into JOB, or None if
    the sync would stop on any of them, or any isn't a conflict where both sides only added: a
    file one side deleted is conflicted with no markers, and resolving it would keep the file."""
    replay = replay_sync(job, "HEAD")
    if not replay:
        return None
    tree, conflicted = replay
    out = {}
    for f in files:
        raw = blob(tree, f)
        text, ok = resolved_appends(raw)
        if f not in conflicted or not CONFLICT.search(raw) or not ok:
            return None
        out[f] = text
    return out


def changed_since(commit: str, branch: str, board: "Board", review: bool = False) -> list[str]:
    """What a job did after the commit that was checked: the files its own commits changed,
    and what a merge of trunk carries beyond what `jig sync` makes of that merge. Trunk's
    changes aren't the job's, a hand edit hidden in a resolution is. Handoff notes, and the
    deferred file the review's untaken findings get beside them, are bookkeeping made after
    the check by design, at every path jig has kept them: a metarepo's history holds the old
    ones. A deferred file is judged by its net change over the whole range, not commit by
    commit: a row edited and restored later deleted nothing. A line the job's net
    change deletes rewrites a disposition no one checked, so it counts; one trunk deleted,
    brought in by a sync, is trunk's. For a REVIEW, a commit that only re-stamps cites rows
    changed nothing a reviewer reads (rules-docs.md, Cites); a check still counts it."""
    trunk, appends = board.trunk, append_globs(board)
    out: list[str] = []
    deferred = False

    def job_changes(old: str, new: str, sides: list[str] | None = None) -> list[str]:
        nonlocal deferred
        files = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", old, new).splitlines()
        mine = [f for f in files if is_deferred(f)]
        deferred |= bool(mine)
        # A sync whose cites conflict was settled by re-stamping keeps both sides' rows, guards and
        # holds as they were: a resolution that drops either side's is a change a review reads.
        if review and CITES in files and all(restamp_only(show_at(x, CITES), show_at(new, CITES))
                                             for x in (sides or [old])):
            mine.append(CITES)
        return [f for f in files if f not in mine]

    for line in git("rev-list", "--first-parent", "--parents", f"{commit}..{branch}").splitlines():
        c, *parents = line.split()
        if len(parents) > 1 and subprocess.run(["git", "merge-base", "--is-ancestor", parents[1], trunk],
                                               capture_output=True).returncode == 0:
            # Replay the sync: git's merge, then the append rule, compared with what was committed.
            replay = replay_sync(parents[0], parents[1])
            if not replay:
                if git_version() < (2, 38):
                    die(f"comparing a synced job needs git 2.38 or later (`git merge-tree "
                        f"--write-tree`); this is git {'.'.join(map(str, git_version()))}")
                # No replay to compare with: everything the merge changed counts as the job's.
                replay = (parents[0], [])
            tree, conflicted = replay
            # The sync took its append rule from the trunk it merged, which may predate the folders.
            then = [*appends, *(config_at(parents[1]).get("append_files") or [])]
            files = []
            for f in job_changes(tree, c, parents):
                if f in conflicted and matches(f, then):
                    text, ok = resolved_appends(blob(tree, f))
                    if ok and text == blob(c, f):
                        continue
                files.append(f)
        else:
            files = job_changes(parents[0], c)
        out += [f for f in files if f and not f.startswith(HANDOFFS) and f not in out]
    if deferred and deferred_deleted(commit, branch, trunk):
        out.append(f"{DEFERRED_DIR}/")
    return out


def is_deferred(path: str) -> bool:
    """A job's deferred findings, `.jig/process/deferred/<job>.md`."""
    return path.startswith(f"{DEFERRED_DIR}/") and path.endswith(".md")


def deferred_deleted(commit: str, branch: str, trunk: str) -> bool:
    """Whether the job's net change to its deferred files from COMMIT to BRANCH deletes a line: one
    COMMIT had that BRANCH lacks, unless trunk deleted it between the two syncs."""
    def rows(rev: str) -> Counter:
        if not rev:
            return Counter()
        names = [f for f in git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", rev, "--",
                                f"{DEFERRED_DIR}/").splitlines() if is_deferred(f)]
        return Counter(l for t in blobs_at(rev, names).values() for l in t.splitlines() if l.strip())
    gone = rows(commit) - rows(branch)
    if gone:
        gone -= rows(git("merge-base", commit, trunk)) - rows(git("merge-base", branch, trunk))
    return bool(gone)
