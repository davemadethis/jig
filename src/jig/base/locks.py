"""Locks on files, and removing a file another process may hold."""
from __future__ import annotations

import json
from pathlib import Path

from jig.base.files import read_text


def lock_file(f) -> None:
    """Take F's lock without waiting, or raise OSError. The OS frees it when its holder dies,
    however it dies. On Windows, msvcrt locks a byte range other processes then can't read, so
    it locks one byte far past any stamp, and held() still reads who holds it."""
    try:
        import fcntl
    except ImportError:
        import msvcrt
        f.seek(1 << 30)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        return
    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


def try_lock(path: Path):
    """An open file holding PATH's lock, or None if another process holds it, so a killed run
    leaves nothing to clean up."""
    f = path.open("a+", encoding="utf-8", newline="\n")
    try:
        lock_file(f)
        return f
    except OSError:
        f.close()
        return None


def stamp(f, data: dict) -> None:
    f.seek(0)
    f.truncate()
    f.write(json.dumps(data))
    f.flush()


def held(path: Path) -> dict | None:
    """What holds PATH's lock, or None when nothing does."""
    probe = try_lock(path)
    if probe is not None:
        probe.close()
        return None
    try:
        return json.loads(read_text(path) or "{}")
    except (OSError, ValueError):
        return {}


def remove_file(path: Path) -> None:
    """Remove PATH if it is there. On Windows a file another process has open (a probe reading
    who holds it, a virus scanner) can't be removed, and stays: a lock file until a later sweep
    finds it free and old, a run's block or taking file until a scan finds its run ended."""
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass
