"""Reading and writing text files, and running a repo's own scripts."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

from jig.base.git import git


# Every text file jig reads or writes goes through these two, which name UTF-8 and "\n": with no
# encoding named, Python follows the locale, which on Windows is a code page, and a write ends
# lines in CRLF there. check.sh refuses an open, read_text, write_text or text=True elsewhere
# in jig.py that doesn't name UTF-8.

def read_text(p, errors: str = "strict") -> str:
    """A text file's content, decoded as UTF-8, its line ends read as LF."""
    with open(p, encoding="utf-8", errors=errors) as f:
        return f.read()


def write_text(p, s: str) -> int:
    """Write S to P as UTF-8. An edit keeps a file's own endings: a new or LF file's lines end LF on
    every OS, a file whose every line ended CRLF keeps CRLF, and in a file with mixed endings each
    line jig didn't change keeps its own, so its bytes outside the edit don't change."""
    s = own_endings(Path(p), s)         # before open() empties the file it reads
    with open(p, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.write(s)


def own_endings(path: Path, text: str) -> str:
    """TEXT, read as LF (read_text, read_raw), with PATH's own line endings put back: none for a
    new or LF file, CRLF on every line for a file whose every line ended CRLF (a Windows checkout's,
    core.autocrlf), and for a file with mixed endings, each line kept from it ending as it did there
    and each line the edit wrote ending LF, so its bytes outside the edit don't change."""
    old = path.read_bytes().decode("utf-8", errors="surrogateescape") if path.is_file() else ""
    text = text.replace("\r\n", "\n")
    if "\r\n" not in old:
        return text
    if crlf_only(old.encode("utf-8", errors="surrogateescape")):
        return text.replace("\n", "\r\n")
    from difflib import SequenceMatcher
    o = old.split("\n")
    o_lines = [l + "\n" for l in o[:-1]] + ([o[-1]] if o[-1] else [])
    o_keys = [l.removesuffix("\n").removesuffix("\r") for l in o_lines]
    n = text.split("\n")
    n_lines = [l + "\n" for l in n[:-1]] + ([n[-1]] if n[-1] else [])
    n_keys = [l.removesuffix("\n") for l in n_lines]
    out = []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, o_keys, n_keys, autojunk=False).get_opcodes():
        if tag == "equal":
            out += [ol if ol.endswith("\n") == nl.endswith("\n") else nl
                    for ol, nl in zip(o_lines[i1:i2], n_lines[j1:j2])]
        else:
            out += n_lines[j1:j2]
    return "".join(out)


def crlf_only(b: bytes) -> bool:
    """B's lines all end CRLF: a Windows checkout's (core.autocrlf) text. A file with some lines
    CRLF and some LF is neither: own_endings keeps each line's."""
    return b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"")


def lf_bytes(b: bytes) -> bytes:
    """B with CRLF line ends read as LF, unless it holds a NUL (binary). A Windows checkout with
    core.autocrlf leaves a repo's jig files, and the plugin's templates, CRLF: the same text."""
    return b if b"\0" in b else b.replace(b"\r\n", b"\n")


def copy_text(src: Path, dest: Path) -> None:
    """Copy SRC to DEST, its lines ended by LF whatever SRC's are."""
    dest.write_bytes(lf_bytes(src.read_bytes()))


def shell_word(x: Path | str) -> str:
    """X as one word of a command jig prints, so the command works as pasted whatever the folder,
    file or repo is called. Quoted for a POSIX shell, and only when X needs it."""
    return shlex.quote(x.as_posix() if isinstance(x, Path) else x)


def run_repo_script(root: Path, script: Path) -> int:
    # The same script runs from a hook, from sync, or by hand: none of git's hook variables.
    env = {k: v for k, v in os.environ.items()
           if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
    return subprocess.run(script_cmd(script), cwd=root, env=env, stdout=sys.stderr).returncode


def runs_itself(script: Path | str) -> bool:
    """Whether a repo's script starts by itself: when executable, in any language. Windows calls
    every file executable and starts none of them (WinError 193), so there it never does."""
    return os.name != "nt" and os.access(script, os.X_OK)


def bash() -> str:
    """The bash that runs a repo's scripts. On Windows it's Git for Windows' own, found from
    git's install: the `bash` on a PowerShell PATH, when there is one, is usually WSL's, which
    runs a Linux that doesn't see this checkout's paths as they are written."""
    if os.name != "nt":
        return "bash"
    for d in Path(git("--exec-path") or ".").parents:
        if (d / "bin" / "bash.exe").is_file():
            return str(d / "bin" / "bash.exe")
    return "bash"


def script_cmd(script: Path | str) -> list[str]:
    """The command that starts a repo's script: itself when it runs itself, through bash when not."""
    return [str(script)] if runs_itself(script) else [bash(), str(script)]


def python() -> str:
    """The command a person types to start jig's Python, for the command lines jig prints:
    python3, but `py -3` on Windows, where python3 may be the Store's stub and the py launcher
    comes with every python.org install."""
    return "py -3" if os.name == "nt" else "python3"


def file_safe(name: str) -> str:
    """A job or branch name as one file or folder name. git allows `/` in a branch; the notes
    and the gate's scratch stay flat, so `a/b` and `a-b` share a stem, and a note's header,
    not its file name, says whose it is."""
    return name.replace("/", "-")


def plain_env(**extra) -> dict:
    """The environment for a command run outside every checkout: no git variable a hook set."""
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
    return {**env, **extra}


def read_json(f: Path) -> dict:
    try:
        d = json.loads(read_text(f)) if f.is_file() else {}
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def one_of_each(pairs: list) -> dict:
    """A JSON object's pairs as a dict, refusing a key written twice: json.loads would keep the
    last quietly, and the edit that wrote the first would be lost unseen."""
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"key {json.dumps(k, ensure_ascii=False)} appears twice in one object")
        out[k] = v
    return out


def strs(v) -> list[str]:
    return [str(x) for x in v] if isinstance(v, list) else []


def json_error(raw: str) -> str:
    try:
        json.loads(raw, object_pairs_hook=one_of_each)
    except ValueError as e:
        return str(e)
    return "not an object"


def same_type(v, example) -> bool:
    if isinstance(example, bool):
        return isinstance(v, bool)
    if isinstance(example, list):
        if not isinstance(v, list):
            return False
        inner = example[0] if example else None
        return all(same_type(x, inner) for x in v) if inner is not None and not isinstance(inner, dict) \
            else all(isinstance(x, dict) for x in v)
    if isinstance(example, dict):
        return isinstance(v, dict)
    return isinstance(v, type(example))


def type_said(example) -> str:
    if isinstance(example, bool):
        return "true or false"
    if isinstance(example, list):
        return "a list of records" if example and isinstance(example[0], dict) or not example else "a list of strings"
    return "a string"


def rings(edges: dict[str, list[str]]) -> list[set[str]]:
    """Each strongly connected set of more than one node in EDGES (Tarjan's): a ring, once.
    Iterative, so a long chain of waits can't exhaust the stack and crash the hook."""
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on: set[str] = set()
    out: list[set[str]] = []
    for root in sorted(edges):
        if root in index:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = len(index)
                stack.append(v)
                on.add(v)
            nexts = edges.get(v, [])
            if i > 0:
                low[v] = min(low[v], low[nexts[i - 1]])
            while i < len(nexts) and (nexts[i] in index):
                if nexts[i] in on:
                    low[v] = min(low[v], index[nexts[i]])
                i += 1
            if i < len(nexts):
                work += [(v, i + 1), (nexts[i], 0)]
                continue
            if low[v] == index[v]:
                comp = set()
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp.add(w)
                    if w == v:
                        break
                if len(comp) > 1:
                    out.append(comp)
    return out


def free_name(folder: Path, f: Path) -> Path:
    """Where f goes in folder: a name reused later never overwrites what was set there."""
    dest, n = folder / f.name, 1
    while dest.exists():
        n += 1
        dest = folder / f"{f.stem}-{n}{f.suffix}"
    return dest
