"""Writing the git hooks."""
from __future__ import annotations

import os
import re
import shlex
import sys
from pathlib import Path

from jig.base.paths import DIR
from jig.base.git import git_common
from jig.base.files import read_text, write_text
from jig.board.board import Board

HOOK = """#!/bin/sh
# jig hook ({dir}/jig.py). Delete to disable; `jig install-hooks` rewrites it.
# Runs TRUNK's copy of the checker, so a branch cannot weaken its own rules.
# git hands pre-push the pushed refs on stdin, once: read here, a chained .local hook
# (git-lfs) and jig each get them, where the first reader would otherwise take them all.
if [ {name} = pre-push ]; then refs=$(cat); fi
feed() {{ if [ {name} = pre-push ]; then printf '%s\n' "$refs" | "$@"; else "$@"; fi; }}
[ -x "$0.local" ] && {{ feed "$0.local" "$@" || exit $?; }}
copy=$(mktemp "${{TMPDIR:-/tmp}}/jig.XXXXXX") || exit 0
git show {trunk}:{dir}/jig.py > "$copy" 2>/dev/null || {{ rm -f "$copy"; exit 0; }}
# The Python that wrote this hook, or python3 where that path no longer runs: a Python moved
# since, or a .git that a second system shares (WSL and Git for Windows' bash).
py={py}
[ -x "$py" ] || py=python3
feed "$py" "$copy" hook {name} "$@"
status=$?
rm -f "$copy"
exit $status
"""


def hook_text(trunk: str, name: str, py: str | None = None) -> str:
    """Hook NAME's text, running PY: by default the Python running jig now, which needs no lookup
    on any OS (on Windows a bare python3 may be the Store's stub)."""
    return HOOK.format(dir=DIR, trunk=trunk, name=name,
                       py=shlex.quote(py if py is not None else Path(sys.executable).as_posix()))


def hook_python(text: str) -> str | None:
    """The Python an installed hook of jig's names, so a hook that differs from today's only in a
    Python that still runs isn't stale."""
    m = re.search(r"(?m)^py=(.*)$", text)
    return shlex.split(m.group(1))[0] if m and shlex.split(m.group(1)) else None


def live_python(text: str) -> str | None:
    """The Python an installed hook runs, while that path still runs: a hook whose Python is gone
    (removed by an upgrade) falls back to python3, which on Windows may be the Store's stub, so
    it is stale and update rewrites it."""
    p = hook_python(text)
    return p if p and os.access(p, os.X_OK) else None


HOOKS = ("pre-commit", "pre-merge-commit", "pre-push", "post-checkout", "post-merge",
         "commit-msg")
# The line every hook jig writes carries: a hook without it is someone else's to keep.
HOOK_MARKERS = ("# jig hook",)


def foreign_hooks() -> list[str]:
    """Hooks in this clone that jig didn't write."""
    hooks = git_common() / "hooks"
    if not hooks.exists():
        return []
    return sorted(h.name for h in hooks.iterdir()
                  if h.is_file() and not h.name.endswith(".sample")
                  and not any(m in read_text(h, errors="replace") for m in HOOK_MARKERS))


def unused_hooks() -> list[Path]:
    """The hooks jig wrote in this clone that it no longer runs."""
    hooks = git_common() / "hooks"
    return sorted(h for h in (hooks.iterdir() if hooks.exists() else [])
                  if h.is_file() and h.name not in HOOKS and not h.name.endswith((".sample", ".local"))
                  and any(m in read_text(h, errors="replace") for m in HOOK_MARKERS))


def cmd_install_hooks(root: Path, args) -> int:
    trunk = Board.trunk_name(root)
    common = git_common()
    hooks = common / "hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    for name in HOOKS:
        t = hooks / name
        if t.exists() and not any(m in read_text(t, errors="replace") for m in HOOK_MARKERS):
            if getattr(args, "replace", False):
                t.unlink()
                print(f"removed predecessor hook {name}")
            else:
                t.rename(hooks / f"{name}.local")
                print(f"kept existing {name} as {name}.local; it runs first")
        if getattr(args, "replace", False) and (hooks / f"{name}.local").exists():
            (hooks / f"{name}.local").unlink()
            print(f"removed {name}.local")
        write_text(t, hook_text(trunk, name))
        t.chmod(0o755)
    for h in unused_hooks():
        h.unlink()
        print(f"removed hook {h.name}, which jig no longer runs")
        # The repo's own, which jig's ran first: git runs it by itself again.
        if (kept := hooks / f"{h.name}.local").exists():
            kept.rename(h)
            print(f"put back the repo's own {h.name}")
    # Opt-in marker for the Claude Code plugin's own hooks. It lives in .git/, which is
    # never cloned or committed, so a repo you fetched cannot enable them for itself.
    (common / "jig").mkdir(exist_ok=True)
    write_text(common / "jig" / "enabled", "jig hooks enabled for this checkout\n")
    print(f"hooks installed in {hooks}")
    return 0
