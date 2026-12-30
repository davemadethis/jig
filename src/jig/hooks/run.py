"""What each git hook runs."""
from __future__ import annotations

import re
import shlex
import sys
from pathlib import Path

from jig.base.paths import DIR, EXPORT, RULES_DIR
from jig.base.git import AUTO_MERGE, git, is_main_worktree, main_root, worktrees_dir
from jig.base.files import python, read_text
from jig.board.board import Board, config_at
from jig.registry.registry import repos_file
from jig.family.family import load_meta, shut_in
from jig.roadmap.held import held_end_problems
from jig.decisions.records import idea_drop_problems
from jig.privacy.search import (
    commit_finds, family_hint, find_line, identity_file, load_identity, no_key_hint, own_author,
    privacy_finds, public_remote, refuse_push, remote_is_public)
from jig.reviews.sync import run_setup
from jig.grants.grants import grant_commit_problems
from jig.jobs.merge import delete_merged_branches
from jig.jobs.docs_only import meta_problems
from jig.hooks.rules import check_rules


def push_command(remote: str, refs: list[list[str]]) -> str:
    """The `git push` that sends REFS, pre-push's lines, from another checkout. A source that is no
    ref (a detached HEAD, HEAD~1) goes as its commit: the words would mean another one there."""
    words = []
    for here, sha, there, _ in refs:
        src = "" if set(sha) == {"0"} else here if here.startswith("refs/") else sha
        words.append(re.sub(r"^refs/(heads|tags)/", "", there) if src == there else f"{src}:{there}")
    return shlex.join(["git", "push", *filter(None, [remote]), *words])


def cmd_hook(root: Path, args) -> int:
    name = args.name
    # git just brought another commit's files into this checkout: a new worktree (its
    # previous ref is all zeros) or a merge. Neither needs the board.
    if name == "post-merge":
        run_setup(root)
        return 0
    if name == "post-checkout" and args.rest and set(args.rest[0]) == {"0"}:
        run_setup(root)
    refs = []
    if name == "pre-push":
        # git names what is pushed on stdin: `<local ref> <sha> <remote ref> <sha>`.
        refs = [l.split() for l in sys.stdin.read().splitlines() if len(l.split()) == 4]
        refs = [[git("symbolic-ref", "-q", "HEAD") or l, *rest] if l == "HEAD" else [l, *rest] for l, *rest in refs]
        # Before anything is read from .jig/: a script that lands in a worktree by mistake is
        # refused whatever state that worktree is in.
        if not is_main_worktree(root):
            # With nothing to send there is no command to name: a bare `git push` there sends trunk.
            there = f": `{push_command((args.rest or [''])[0], refs)}`" if refs else ""
            print(f"jig: refused: nothing is pushed from a worktree ({RULES_DIR}/rules-jobs.md, Nodes). The hubnode "
                  f"pushes, in the trunk checkout, {main_root().as_posix()}{there}", file=sys.stderr)
            return 1
    # A private repo that exports never pushes where anyone can read: what they may read is the
    # export's to write (rules-export.md). First, since that refusal holds whatever the commits hold.
    conf = config_at(Board.trunk_name(main_root())) if name == "pre-push" else {}
    if unmoved := shut_in(conf):
        print(f"jig: refused: {unmoved}", file=sys.stderr)
        return 1
    # The file itself, not its entries: one that can't be read never opens the way.
    if name == "pre-push" and git("rev-parse", "-q", "--verify", f"{Board.trunk_name(main_root())}:{EXPORT}"):
        remote, url = (list(args.rest) + ["", ""])[:2]
        if remote_is_public(url or remote):
            print(f"jig: refused: {remote or url} can be read by anyone, and this repo is private and exports "
                  f"({EXPORT}): what anyone may read is written by `jig export`, never "
                  f"pushed from here ({RULES_DIR}/rules-export.md)", file=sys.stderr)
            return 1
    # Before the board is read: a push of a repo whose board doesn't load is still a push.
    if name in ("pre-push", "pre-commit", "pre-merge-commit", "commit-msg") and hook_privacy(root, name, args.rest, refs):
        return 1
    try:
        board = Board.load(root)
    except SystemExit:
        return 0
    if name == "post-checkout":
        if board.open_jobs() and is_main_worktree(root):
            b = git("branch", "--show-current")
            if b and b != board.trunk:
                print(f"jig: the {board.trunk} checkout is on {b}. "
                      f"Work in {worktrees_dir()}/{b}.", file=sys.stderr)
        return 0
    meta = load_meta(board.trunk)
    if name == "commit-msg":
        refusals = idea_drop_problems(args.rest[0]) if args.rest else []
        refusals += held_end_problems(board, read_text(Path(args.rest[0]), errors="replace")) if args.rest else []
        refusals += grant_commit_problems(root, board, read_text(Path(args.rest[0]), errors="replace")) if args.rest else []
        for r in refusals:
            print(f"jig: {r}", file=sys.stderr)
        return 1 if refusals else 0
    if name == "pre-push":
        # What goes to the remote's trunk is judged, not the local trunk: `git push origin
        # HEAD:main` from a detached checkout sends a commit the local ref never had.
        # A tag is judged too: one made by hand skipped the release. Anything else sends neither.
        problems = []
        for _, sha, there, _ in refs if meta else []:
            tag = there.removeprefix("refs/tags/") if there.startswith("refs/tags/") else ""
            if set(sha) != {"0"} and (tag or there == f"refs/heads/{board.trunk}"):
                problems += [p for p in meta_problems(board.trunk, sha, tag) if p not in problems]
        for p in problems:
            print(f"jig: refused: {p}", file=sys.stderr)
        if not problems and args.rest:
            delete_merged_branches(args.rest[0], board.trunk, refs)
        return 1 if problems else 0
    if name == "pre-merge-commit":
        global AUTO_MERGE
        AUTO_MERGE = True
    refusals = check_rules(root, board, staged=True)
    for r in refusals:
        print(f"jig: {r}", file=sys.stderr)
    return 1 if refusals else 0


def hook_privacy(root: Path, name: str, rest: list, refs: list) -> int:
    """The privacy half of a hook. An error refuses: a check that failed found nothing out."""
    try:
        ident = load_identity()
        if name in ("pre-commit", "pre-merge-commit") and ident:
            people = []
            for role in ("AUTHOR", "COMMITTER"):
                m = re.match(r"(.*?) ?<([^<>]*)>", git("var", f"GIT_{role}_IDENT"))
                people.append(m.groups() if m else ("", ""))
            # Whoever commits on this computer is the owner; the author may be someone else's.
            if not (people[1] == (ident["name"], ident["email"]) and not own_author(*people[0], ident)):
                bad = people[1] if people[1] != (ident["name"], ident["email"]) else people[0]
                print(f"jig: this commit would be made as {bad[0]} <{bad[1]}>, not {ident['name']} <{ident['email']}>. "
                      f"Set git's name and address with `{python()} {DIR}/jig.py privacy identity --apply`, on the owner's yes",
                      file=sys.stderr)
                return 1
        if name in ("pre-commit", "commit-msg"):
            finds = commit_finds(name, rest)
            # Asked only once something is found: a clean commit costs no call to the remote.
            if finds and (seen := public_remote()):
                print(f"jig: this commit is refused: anyone can read {seen}, and it holds what no commit "
                      f"there holds ({RULES_DIR}/rules-workflow.md, What a push may hold):", file=sys.stderr)
                for x in finds:
                    print(find_line(x), file=sys.stderr)
                print(f"{no_key_hint(finds)}Write what each arrow gives, then commit again.{family_hint(finds)}", file=sys.stderr)
                return 1
            return 0
        if name != "pre-push":
            return 0
        if not ident:
            print(f"jig: no {identity_file().as_posix()}, so this push isn't searched for the owner's name, email or "
                  f"author names: `{python()} {DIR}/jig.py privacy identity`", file=sys.stderr)
        if not repos_file().exists():
            print(f"jig: no {repos_file().as_posix()}, so this push isn't searched for other repos' names", file=sys.stderr)
        remote, url = (list(rest) + ["", ""])[:2]
        finds = privacy_finds(root, refs, remote, url)
        return 1 if refuse_push("this push", refs, remote, url, finds) else 0
    except Exception as e:
        print(f"jig: refused: the privacy check failed ({type(e).__name__}: {e})", file=sys.stderr)
        return 1
