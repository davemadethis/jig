"""Calling git: the root, trunk, what changed, and a file's text at a commit."""
from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from jig.base.files import own_endings, read_text

# A release tag, in every repo: vX.Y.Z, or an older vX.Y.
TAG_PATTERN = r"^v\d+\.\d+(\.\d+)?$"


def cwd_env(cwd) -> dict | None:
    """The environment for a git call in another checkout: inside a hook git exports GIT_DIR and
    GIT_INDEX_FILE, which would point that call back at the repo the hook runs for."""
    hooked = ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE")
    if cwd is None or not any(k in os.environ for k in hooked):
        return None
    # The hook's own repo keeps them: its index may be a commit's temporary one.
    if Path(cwd).resolve().is_relative_to(main_root().resolve()):
        return None
    return {k: v for k, v in os.environ.items() if k not in hooked}


def revs_only(args: tuple | list) -> list:
    """ARGS, a `git show` among them ending its revisions with --. On Windows `C:path`, a one-letter
    job's REV:PATH, is also a path on drive C, and git refuses the pair as ambiguous."""
    return [*args, "--"] if os.name == "nt" and "show" in args and "--" not in args else list(args)


def git(*args: str, check: bool = False, cwd: str | None = None) -> str:
    # A tracked file may be in any encoding, and git hands its bytes back as they are. jig only
    # matches ASCII ids, paths and headings here, so a byte it can't decode becomes U+FFFD
    # rather than a crash. Text jig writes back into a file is read with git_raw instead.
    p = subprocess.run(["git", *revs_only(args)], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, env=cwd_env(cwd))
    if check and p.returncode:
        die(f"git {' '.join(args)}: {p.stderr.strip()}", 2)
    return p.stdout.strip()


def grep_hits(*args: str, cwd: str | Path | None = None) -> list[tuple[str, str, str]]:
    """`git grep -n --null ARGS` as (path, line number, line text). Read as bytes and split on
    newlines only: text mode turns a lone CR into a line break, and splitlines() also breaks on
    form feeds and other separators a matched line may hold."""
    raw = git_raw("grep", "-n", "--null", *args, cwd=cwd)
    return [tuple(h.split("\0", 2)) for h in raw.split("\n") if h.count("\0") >= 2]


def git_raw(*args: str, errors: str = "replace", cwd: str | Path | None = None) -> str:
    """git's stdout as it is: no newline translation (text mode turns a lone CR or a CRLF into
    a line break) and nothing stripped. errors="surrogateescape" keeps bytes that aren't UTF-8,
    for text that write_raw puts back into a file unchanged."""
    return subprocess.run(["git", *revs_only(args)], capture_output=True, cwd=cwd, env=cwd_env(cwd)).stdout.decode(errors=errors)


def read_raw(path: Path) -> str:
    """PATH's text for jig to edit and write back with write_raw: its bytes kept, a byte that isn't
    UTF-8 included, and CRLF read as LF. A Windows checkout (core.autocrlf) leaves jig's files CRLF
    on disk, LF in git: jig reads them as the same text, and write_raw puts each line's ending back."""
    return path.read_bytes().decode(errors="surrogateescape").replace("\r\n", "\n")


def write_raw(path: Path, text: str) -> None:
    """TEXT, read by read_raw, written back to PATH with its own line endings (own_endings): an edit
    to an owner's page changes only the lines it edits, not their endings."""
    path.write_bytes(own_endings(path, text).encode(errors="surrogateescape"))


def die(msg: str, code: int = 1) -> None:
    print(f"jig: {msg}", file=sys.stderr)
    sys.exit(code)


def repo_root() -> Path:
    top = git("rev-parse", "--show-toplevel")
    if not top:
        die("not a git repository", 2)
    return Path(top)


def main_root() -> Path:
    """The primary checkout's root, even when called from a linked worktree."""
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common.parent


def worktrees_dir() -> str:
    """Where jobs are checked out, relative to the primary checkout. Inside .git/ because
    a worktree is git state, and tools that walk the repo (test runners, globbers) never
    look there — a visible folder would hand them every job's full copy of the repo."""
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    return Path(os.path.relpath(common / "jig" / "worktrees", main_root())).as_posix()


def is_main_worktree(root: Path) -> bool:
    """True in the primary checkout, false in a linked worktree. By git's own folders, as only a
    linked worktree has one apart from the shared one: a submodule's .git is not in its checkout.
    Asked with no cwd, so a hook's GIT_DIR is the one judged, wherever the push was run from."""
    own, shared = (git("rev-parse", "--path-format=absolute", d) for d in ("--git-dir", "--git-common-dir"))
    return bool(own) and Path(own).resolve() == Path(shared).resolve()


# With no limit: a map can hold more globs than re keeps compiled, and each pass over them would compile all again.
@functools.lru_cache(maxsize=None)
def glob_re(pattern: str) -> re.Pattern[str]:
    out, i = "", 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif c == "*":
            out, i = out + "[^/]*", i + 1
        elif c == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(c), i + 1
    return re.compile(f"^{out}$")


def matches(path: str, patterns: list[str]) -> bool:
    return any(glob_re(p).match(path) for p in patterns)


AUTO_MERGE = False   # set by the pre-merge-commit hook: git has not written MERGE_HEAD yet


def base(trunk: str) -> str:
    """What a change is compared against: HEAD, or trunk while a merge of trunk is
    being finished — otherwise everything trunk brought in looks like ours."""
    if AUTO_MERGE:
        return trunk
    merge_head = git("rev-parse", "-q", "--verify", "MERGE_HEAD")
    if merge_head and subprocess.run(["git", "merge-base", "--is-ancestor", merge_head, trunk],
                                     capture_output=True).returncode == 0:
        return merge_head
    return "HEAD"


def since_trunk(trunk: str) -> str:
    """Where a branch's log and numbers are judged from: where it left trunk, so a branch is judged
    as its squash would be and a later commit may correct an earlier one. On trunk, on a detached
    HEAD (the gate's scratch merge), or finishing a merge of trunk, it is base()."""
    b = base(trunk)
    if b != "HEAD" or git("branch", "--show-current") in (trunk, ""):
        return b
    return git("merge-base", trunk, "HEAD") or b


def changed_paths(trunk: str, staged: bool, removed: bool = False) -> list[str]:
    """What the change writes: a rename shows under its new path only, and a delete not at all,
    which is what a rule on content judges. With REMOVED, every path it adds, edits or removes,
    both sides of a rename included: a rule guarding a path counts taking it away as changing it."""
    return diff_names("--no-renames" if removed else "--diff-filter=ACMRT", base(trunk),
                      *(["--cached"] if staged else []))


def diff_names(*args: str) -> list[str]:
    """The paths `git diff ARGS` lists, as they are: without -z git quotes a name holding a quote, a
    backslash or a control character, and a quoted name matches no glob a rule guards. ARGS are
    options and revisions, ended with --: a trunk named as a folder is (`main/`) is else ambiguous,
    and git lists nothing."""
    return [p for p in git_raw("diff", "--name-only", "-z", *args, "--").split("\0") if p]


def differing(trunk: str, since: str, *now: str) -> set[str]:
    """The paths a branch leaves other than trunk had them, both where it left trunk (SINCE) and as
    trunk is: one put back to either is no change of the branch's. NOW is git diff's other side."""
    return set(diff_names("--no-renames", since, *now)) & set(diff_names("--no-renames", trunk, *now))


def show_at(rev: str, path: str, cwd: "str | Path | None" = None) -> str:
    """PATH's text at REV, '' when it isn't there."""
    return git("show", f"{rev}:{path}", **({"cwd": str(cwd)} if cwd else {}))


def at_rev(rev: str, path: str) -> str:
    return show_at(rev, path)


def exists_at(rev: str, path: str, cwd: "str | Path | None" = None) -> str:
    """The object type of PATH at REV (blob, tree); '' when it isn't there."""
    return git("cat-file", "-t", f"{rev}:{path}", **({"cwd": str(cwd)} if cwd else {}))


def in_index(path: str, staged: bool) -> str:
    if not staged:
        return read_text(Path(path), errors="replace") if Path(path).exists() else ""
    return git("show", f":{path}")


def git_common() -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))


def git_version() -> tuple[int, ...]:
    m = re.search(r"(\d+)\.(\d+)", git("version"))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def blob(rev: str, path: str) -> str:
    """PATH at REV, its bytes kept: a merge writes the resolution built from it into the file."""
    return git_raw("show", f"{rev}:{path}", errors="surrogateescape")


def tracked(root: Path) -> list[str]:
    # At the root, so a command run from a subfolder still sees every file, by its path from the root.
    return [p for p in git("ls-files", cwd=str(root)).splitlines() if p]


def merging_commits() -> list[str]:
    """The commits a merge in progress brings in. pre-merge-commit runs before git writes
    MERGE_HEAD, but git names what it merges in GIT_REFLOG_ACTION ("merge <ref>...")."""
    head = git("rev-parse", "-q", "--verify", "MERGE_HEAD")
    if head:
        # An octopus writes one line per head; rev-parse reads only the first.
        f = Path(git("rev-parse", "--git-path", "MERGE_HEAD"))
        heads = [l.split()[0] for l in read_text(f).splitlines() if l.strip()] if f.is_file() else []
        return heads or [head]
    action = os.environ.get("GIT_REFLOG_ACTION", "")
    if AUTO_MERGE and action.startswith("merge "):
        return [c for c in (git("rev-parse", "-q", "--verify", f"{r}^{{commit}}")
                            for r in action.split()[1:] if not r.startswith("-")) if c]
    if AUTO_MERGE and action.startswith("pull"):
        # A pull merges what it just fetched: FETCH_HEAD's lines not marked not-for-merge.
        fetched = git_common() / "FETCH_HEAD"
        lines = read_text(fetched).splitlines() if fetched.exists() else []
        return [l.split()[0] for l in lines if l and "not-for-merge" not in l]
    return []


def releases_made() -> list[str]:
    """The version tags `jig release` made, newest first, each known by what it writes: an annotated
    tag whose message is its name, on a commit titled `release <tag>`."""
    rows = [l.split("\t") for l in git("for-each-ref", "refs/tags", "--format=%(refname:strip=2)%09%(contents:subject)%09"
                                       "%(*contents:subject)").splitlines()]
    return sorted((t for t, said, on in (r for r in rows if len(r) == 3)
                   if re.match(TAG_PATTERN, t) and said == t and on == f"release {t}"), key=version_key, reverse=True)


def version_key(tag: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", tag))


def latest_tag(tags: list[str]) -> str:
    return max(tags, key=version_key) if tags else ""


# The line `git cat-file --batch` and `--batch-check` print for an object they found.
OBJECT_LINE = re.compile(rb"([0-9a-f]{40,}) (\w+) (\d+)")


def blobs_at(rev: str, paths: list[str], cwd: "str | Path | None" = None) -> dict[str, str]:
    """PATHS' text at REV (':' the index) in one git call: a log of records reads hundreds."""
    names = {f":{p}" if rev == ":" else f"{rev}:{p}": p for p in paths}
    return {names[n]: text for n, text in blobs_named(list(names), cwd).items()}


def blobs_named(names: list[str], cwd: "str | Path | None" = None) -> dict[str, str]:
    """The text of each of NAMES (`<rev>:<path>`) that is a file, in one git call."""
    if not names:
        return {}
    r = subprocess.run(["git", "cat-file", "--batch"], input=("\n".join(names) + "\n").encode(), capture_output=True,
                       cwd=str(cwd) if cwd else None, env=cwd_env(cwd))
    out, data, i = {}, r.stdout, 0
    for p in names:
        nl = data.find(b"\n", i)
        if nl < 0:
            break
        # Matched whole: a path with spaces makes a "missing" line as many words as a header.
        head = OBJECT_LINE.fullmatch(data[i:nl])
        i = nl + 1
        if not head:
            continue
        size = int(head.group(3))
        if head.group(2) == b"blob":
            out[p] = data[i:i + size].decode(errors="replace")
        i += size + 1
    return out


def texts_at(rev: str, paths: list[str], cwd: "str | Path | None" = None) -> dict[str, str]:
    """PATHS' text at REV (':' the index), each as show_at (the index: `git show`) gives it, in one
    git call."""
    out = blobs_at(rev, paths, cwd)
    return {p: out.get(p, "").replace("\r\n", "\n").replace("\r", "\n").strip() for p in paths}


def objects_at(names: list[str], cwd: "str | Path | None" = None) -> dict[str, tuple[str, str]]:
    """Each of NAMES git knows an object by, as (id, type), in one git call."""
    if not names:
        return {}
    r = subprocess.run(["git", "cat-file", "--batch-check"], input=("\n".join(names) + "\n").encode(),
                       capture_output=True, cwd=str(cwd) if cwd else None, env=cwd_env(cwd))
    found = zip(names, map(OBJECT_LINE.fullmatch, r.stdout.split(b"\n")))
    return {n: (m.group(1).decode(), m.group(2).decode()) for n, m in found if m}


def shallow(cwd: str | None = None) -> bool:
    return git("rev-parse", "--is-shallow-repository", cwd=cwd) == "true"


def on_trunk(trunk: str, branch: str) -> bool:
    """On trunk, or a detached HEAD at trunk or behind it: `git push origin HEAD:main` lands
    what is committed there."""
    return branch == trunk or (not branch and subprocess.run(
        ["git", "merge-base", "--is-ancestor", "HEAD", trunk], capture_output=True).returncode == 0)


def head_texts_at(rev: str, paths: list[str]) -> list[tuple[str, str]]:
    """PATHS' text at REV (':' the index), binary files left out."""
    out = []
    for p in paths:
        body = subprocess.run(["git", "show", f"{rev}{p}" if rev == ":" else f"{rev}:{p}", "--"],
                              capture_output=True).stdout
        if body and b"\0" not in body:
            out.append((p, body.decode(errors="replace")))
    return out


def git_bytes(*args: str, data: bytes = b"", env: dict | None = None, cwd=None) -> bytes:
    """git's output as bytes, dying on a failure: a search that failed must not read as clean."""
    env = {**(cwd_env(cwd) or os.environ), **(env or {})}
    p = subprocess.run(["git", *args], input=data, capture_output=True, cwd=cwd, env=env)
    if p.returncode:
        die(f"git {args[0]}: {p.stderr.decode(errors='replace').strip()}", 2)
    return p.stdout


def as_text(b: bytes) -> str:
    return b.decode("utf-8", errors="surrogateescape")


def as_bytes(s: str) -> bytes:
    return s.encode("utf-8", errors="surrogateescape")


def diff_path(p: str) -> str:
    """A `+++ b/<path>` line's path, git's quoting undone; empty for /dev/null."""
    p = p.rstrip("\t")
    if p.startswith('"'):
        p = as_text(re.sub(rb"\\([0-7]{3}|.)", lambda m: bytes([int(m.group(1), 8)]) if len(m.group(1)) == 3
                           else {b"t": b"\t", b"n": b"\n"}.get(m.group(1), m.group(1)), as_bytes(p[1:-1])))
    return p[2:] if p.startswith("b/") else ""


def is_ancestor(a: str, b: str, cwd: Path | None = None) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b],
                          capture_output=True, cwd=str(cwd) if cwd else None, env=cwd_env(cwd)).returncode == 0


def body_at(rev: str, path: str) -> str | None:
    """PATH's text at REV ('' the index); '' for a folder; None when neither is there."""
    if exists_at(rev, path) == "blob":
        return at_rev(rev, path)
    listed = git("ls-tree", "-r", "--name-only", rev, "--", path) if rev else git("ls-files", "--", path)
    return "" if listed else None


def body_now(path: str, staged: bool) -> str | None:
    if staged:
        return body_at("", path)
    return read_text(Path(path), errors="replace") if Path(path).is_file() else "" if Path(path).is_dir() else None


def renames(rev: str, staged: bool = True) -> dict[str, str]:
    """Every file the change renames from REV, old path to new, across the whole tree: a page
    moved into docs/ from outside is a rename too, and git sees one only with both sides in view."""
    out = {}
    for line in git("-c", "core.quotePath=false", "diff", *(["--cached"] if staged else []), "-M",
                    "--name-status", rev).splitlines():
        parts = line.split("\t")
        if parts[0].startswith("R") and len(parts) == 3:
            out[parts[1]] = parts[2]
    return out


def added_lines(trunk: str, staged: bool, files: list[str]) -> list[tuple[str, int, str]]:
    """(path, line number, text) for each line the change adds to FILES. Renames are followed,
    so a moved page's old lines aren't new, and a line counts as added only while the file's
    diff adds its text more times than it removes it, so a line moved within a file isn't new
    either: a line diff shows every move as a delete plus an add. The prefixes are fixed,
    whatever the owner's diff settings."""
    # Both sides of every rename are in the pathspec, or git can't see the rename.
    gone = [f for f in changed_paths(trunk, staged, removed=True) if f.endswith(".md") and f not in files]
    diff = git_raw("-c", "core.quotePath=false", "diff", "-M", "-U0", "--no-ext-diff", "--no-color",
                   "--src-prefix=a/", "--dst-prefix=b/", base(trunk), *(["--cached"] if staged else []),
                   "--", *files, *gone)
    return net_added(diff, set(files))


def net_added(diff: str, want: set[str]) -> list[tuple[str, int, str]]:
    """(path, line number, text) for each line a `-U0` diff with a/ and b/ prefixes adds to a
    file in WANT, kept only while that file's diff adds the text more times than it removes it:
    a line diff shows every move as a delete plus an add, so a moved line isn't new. DIFF is
    read raw and split on newlines only, so a form feed or lone CR in a line can't split off a
    line that reads as a header."""
    out, at, n = [], "", 0
    net: dict[str, Counter] = {}
    hunk = False  # the ---/+++ headers sit outside hunks, so they are never counted as text
    for line in diff.split("\n"):
        if line.startswith("diff "):
            hunk = False
        elif not hunk and line.startswith("+++ "):
            # git ends the header with a tab when the name holds a space
            name = line[6:].removesuffix("\t") if " " in line[6:] else line[6:]
            at = name if line.startswith("+++ b/") and name in want else ""
        elif m := re.match(r"@@ -\S+ \+(\d+)", line):
            n, hunk = int(m.group(1)), True
        elif hunk and at and line.startswith("+"):
            out.append((at, n, line[1:]))
            net.setdefault(at, Counter())[line[1:]] += 1
            n += 1
        elif hunk and at and line.startswith("-"):
            net.setdefault(at, Counter())[line[1:]] -= 1
    kept = []
    for f, n, text in out:
        if net[f][text] > 0:
            net[f][text] -= 1
            kept.append((f, n, text))
    return kept


def cat_files(specs: list[str]) -> dict[str, str]:
    """The text of each `<rev>:<path>` in SPECS, in one git call: empty where it is missing."""
    if not specs:
        return {}
    data = subprocess.run(["git", "cat-file", "--batch"], input="\n".join(specs).encode() + b"\n",
                          capture_output=True).stdout
    out, at = {}, 0
    for spec in specs:
        nl = data.index(b"\n", at)
        head, at = data[at:nl].split(), nl + 1
        if len(head) < 3 or head[-1] == b"missing":
            out[spec] = ""
            continue
        n = int(head[2])
        out[spec], at = data[at:at + n].decode(errors="replace"), at + n + 1
    return out


def worktree_tree(root: Path) -> str:
    """The git tree of what a commit of everything in ROOT would hold, untracked files included, or
    "" where git can't say. Through a temporary index, so the real one and anything staged is left
    alone. The stop hook (plugin/scripts/check.sh) reads it the same way."""
    # A submodule enters the tree as its HEAD alone, so edits inside one would read as no change.
    status = git("status", "--porcelain=v2", "--ignore-submodules=none", cwd=str(root))
    if any(re.match(r"[12] .. S(.M.|..U)", l) for l in status.splitlines()):
        return ""
    with tempfile.TemporaryDirectory(prefix="jig-index-") as tmp:
        index = Path(tmp) / "index"
        # Seeded from the real index, so unchanged files are not hashed again.
        real = Path(git("rev-parse", "--path-format=absolute", "--git-path", "index", cwd=str(root)))
        if real.is_file():
            shutil.copyfile(real, index)
        env = {**(cwd_env(root) or os.environ), "GIT_INDEX_FILE": str(index)}
        for cmd in (["add", "-A"], ["write-tree"]):
            p = subprocess.run(["git", *cmd], cwd=str(root), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if p.returncode:
                return ""
        return p.stdout.strip()
