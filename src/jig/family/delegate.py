"""A command run in another repo, through that repo's own launcher."""
from __future__ import annotations

import subprocess

from jig.base.git import die
from jig.registry.registry import repo_path, unknown_repo
from jig.family.ask import launch, launcher_of

# Long enough for a merge there, which runs that repo's own scripts.
DELEGATE_SECONDS = 600


def cmd_delegate(args) -> int:
    """Everything after `--` run there, its output and exit code passed through. Its own hooks and
    refusals judge the change, so nothing here does."""
    words = args.words[1:] if args.words[:1] == ["--"] else args.words
    if not words:
        die("which command? jig delegate <repo> -- <command>…", 2)
    loc = repo_path(args.repo)
    if loc is None:
        die(f"refused: {unknown_repo(args.repo)}", 2)
    launcher, why = launcher_of(loc)
    if why:
        die(f"refused: {args.repo}: {why}", 2)
    try:
        return launch(loc, launcher, words, DELEGATE_SECONDS)
    except subprocess.TimeoutExpired:
        die(f"{args.repo}'s launcher was stopped after {DELEGATE_SECONDS} seconds: it may have done part of what you "
            "asked, and what it started may still be running, so look there before you run it again", 1)
