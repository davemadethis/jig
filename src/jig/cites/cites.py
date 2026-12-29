"""What this repo relies on in other repos' text, row by row."""
from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import CITES
from jig.base.git import TAG_PATTERN, cwd_env, die, git, git_common, in_index, matches, version_key
from jig.base.files import file_safe, read_text, write_text
from jig.base.markdown import unfenced
from jig.registry.registry import repo_matches, repo_path, unknown_repo
from jig.family.family import repo_trunk

# `guarded` is this repo's side of a stamp: the blob id of each file under `guards` when the row
# was stamped. Per file, so two jobs changing different guarded files under one row each answer
# for their own file, and a re-stamp at the sync settles a merge that needs one.
CITE_KEYS = ("cite", "hash", "at", "guards", "hold", "guarded")
STAMP_KEYS = ("hash", "at", "guarded")
# `<repo>/<path>`, with `#<heading>` for one section of a markdown file.
CITE = re.compile(r"^([^/#\s]+)/([^#]+?)(?:#(.+))?$")
CITE_HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t#]*$")


class CiteRow(NamedTuple):
    row: dict
    state: str       # unchanged, changed, missing, behind, or not reached
    detail: str


def cites_shape(raw: str) -> list[str]:
    """What is wrong with a cites file's text: every reader judges it by this before trusting a row."""
    try:
        rows = json.loads(raw) if raw.strip() else []
    except ValueError as e:
        return [f"{CITES} isn't valid JSON: {e}"]
    if not isinstance(rows, list):
        return [f"{CITES} is a list of rows"]
    out, seen = [], set()
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or not isinstance(r.get("cite"), str) or not CITE.match(r["cite"]):
            out.append(f"{CITES} row {i + 1}: each row has `cite`, `<repo>/<path>` with an optional `#<heading>`")
            continue
        if extra := sorted(set(r) - set(CITE_KEYS)):
            out.append(f"{CITES} {r['cite']}: unknown key{'s' if len(extra) > 1 else ''} {', '.join(extra)} "
                       f"(a row has {', '.join(CITE_KEYS)})")
        if not all(isinstance(r.get(k, ""), str) for k in ("hash", "at", "hold")):
            out.append(f"{CITES} {r['cite']}: `hash`, `at` and `hold` are strings")
        g = r.get("guards", [])
        if not (isinstance(g, list) and all(isinstance(x, str) for x in g)):
            out.append(f"{CITES} {r['cite']}: `guards` is a list of globs")
        gd = r.get("guarded", {})
        if not (isinstance(gd, dict) and all(isinstance(v, str) for v in gd.values())):
            out.append(f"{CITES} {r['cite']}: `guarded` maps each guarded file to its blob id; `jig cites stamp` writes it")
        if r["cite"] in seen:
            out.append(f"{CITES} {r['cite']}: cited twice; one row a cite")
        seen.add(r["cite"])
    return out


def cites_of(raw: str) -> list[dict]:
    """The rows of a cites file's text that passes cites_shape; [] otherwise."""
    return json.loads(raw) if raw and raw.strip() and not cites_shape(raw) else []


def cite_sections(text: str, heading: str) -> list[str]:
    """Every section a heading reading HEADING opens in markdown TEXT, its heading line through the
    line before the next heading of its level or higher. Fenced code is never a heading."""
    lines = text.splitlines(keepends=True)
    heads = [(i, len(m.group(1)), m.group(2).strip()) for i, (line, prose) in enumerate(zip(lines, unfenced(lines)))
             if prose and (m := CITE_HEADING.match(line.rstrip("\r\n")))]
    out = []
    for n, (i, level, title) in enumerate(heads):
        if title == heading.strip():
            end = next((j for j, lv, _ in heads[n + 1:] if lv <= level), len(lines))
            out.append("".join(lines[i:end]))
    return out


@functools.cache
def cite_bytes(loc: Path, rev: str, path: str) -> bytes | None:
    """PATH's bytes at REV in the repo at LOC, None when it isn't there."""
    p = subprocess.run(["git", "cat-file", "blob", f"{rev}:{path}"], capture_output=True, cwd=loc,
                       env=cwd_env(str(loc)))
    return p.stdout if p.returncode == 0 else None


def cite_read(loc: Path, rev: str, cite: str) -> tuple[str | None, str]:
    """The hash of what CITE names at REV, or None and why: its file isn't there, or its heading
    is in it never or more than once, which no reader picks between."""
    _, path, heading = CITE.match(cite).groups()
    data = cite_bytes(loc, rev, path)
    if data is None:
        return None, f"{rev} has no {path}"
    if heading:
        sects = cite_sections(data.decode("utf-8", errors="replace"), heading)
        if len(sects) != 1:
            return None, (f"{path} at {rev} has no heading {heading}" if not sects else
                          f"{path} at {rev} has {len(sects)} headings {heading}: cite one by a heading it holds once")
        data = sects[0].encode("utf-8")
    return hashlib.sha256(data).hexdigest(), ""


def cited_hash(loc: Path, rev: str, cite: str) -> str | None:
    return cite_read(loc, rev, cite)[0]


def cite_repo(cite: str) -> tuple[str, Path | None]:
    """The cited repo's name and its checkout on this machine, None when it isn't on it."""
    name = CITE.match(cite).group(1)
    loc = repo_path(name)
    return name, (loc if loc is not None and (loc / ".git").exists() else None)


def unreached(name: str) -> str:
    """Why a cited repo can't be read: a name that finds several repos says so, never one of them."""
    return unknown_repo(name) if len(repo_matches(name)) > 1 else \
        f"{name} isn't on this machine (`jig repos add {name} <path>`)"


@functools.cache
def cite_tags(loc: Path) -> list[str]:
    """The cited repo's release tags, oldest first."""
    pat = re.compile(TAG_PATTERN)
    return sorted((t for t in git("tag", "--list", cwd=str(loc)).splitlines() if pat.match(t)), key=version_key)


def cite_read_at(loc: Path, row: dict) -> str:
    """Where a row is read: its held tag, or the cited repo's trunk."""
    return row.get("hold") or repo_trunk(loc)


def cite_state(row: dict) -> CiteRow:
    cite = row["cite"]
    name, loc = cite_repo(cite)
    if loc is None:
        return CiteRow(row, "not reached", unreached(name))
    rev = cite_read_at(loc, row)
    now, why = cite_read(loc, rev, cite)
    if now is None:
        return CiteRow(row, "missing", f"{name}: {why}"
                       if git("rev-parse", "-q", "--verify", f"{rev}^{{commit}}", cwd=str(loc)) else f"{name} has no {rev}")
    if now != row.get("hash"):
        return CiteRow(row, "changed", f"its text at {rev} of {name} isn't what was stamped"
                       + (f" at {row['at'][:12]}" if row.get("at") else ""))
    if row.get("hold"):
        newer = [t for t in cite_tags(loc) if version_key(t) > version_key(row["hold"])]
        differs = [t for t in newer if cited_hash(loc, t, cite) != now]
        if differs:
            return CiteRow(row, "behind", f"held at {row['hold']}; {name} {differs[-1]} reads otherwise")
    return CiteRow(row, "unchanged", "")


def cites_raw(root: Path, raw: str | None = None) -> str:
    f = root / CITES
    return raw if raw is not None else read_text(f, errors="replace") if f.is_file() else ""


def cites_report(root: Path, raw: str | None = None, only=None) -> tuple[list[str], list[CiteRow]]:
    """What a session has to walk, from the cites file (RAW, or the work tree's): its shape's
    problems, or else each row not read as stamped (changed, missing, behind, not reached),
    and every row's state. ONLY, where given, picks the cites to read."""
    raw = cites_raw(root, raw)
    if bad := cites_shape(raw):
        return bad, []
    rows = [cite_state(r) for r in cites_of(raw) if only is None or only(r["cite"])]
    return [f"{r.row['cite']} is {r.state}: {r.detail}" for r in rows if r.state != "unchanged"], rows


def cites_problems(root: Path) -> list[str]:
    """What `jig release` refuses on."""
    return [p if p.startswith(CITES) else f"{CITES} {p}" for p in cites_report(root)[0]]


def guard_ids(paths: list[str], staged: bool) -> dict[str, str]:
    """Each path's blob id, in the index (STAGED) or the work tree; a path in neither is left out."""
    if not paths:
        return {}
    if staged:
        return {p: oid for line in git("ls-files", "-s", "-z", "--", *paths).split("\0") if line
                for meta, p in [line.split("\t", 1)] for oid in [meta.split()[1]]}
    links = [p for p in paths if os.path.islink(p)]
    here = [p for p in paths if Path(p).is_file() and p not in links]
    out = dict(zip(here, git("hash-object", "--", *here).splitlines())) if here else {}
    # The index holds a symlink as its target's path, not the file it points at.
    for p in links:
        out[p] = subprocess.run(["git", "hash-object", "--stdin"], input=os.readlink(p).encode(),
                                capture_output=True).stdout.decode().strip()
    return out


def guarded_now(row: dict, staged: bool) -> dict[str, str]:
    """The blob id of each file of this repo under ROW's guards, as it stands."""
    files = git("-c", "core.quotePath=false", "ls-files", *([] if staged else ["-co", "--exclude-standard"])).splitlines()
    return guard_ids([p for p in files if matches(p, row.get("guards") or [])], staged)


def cites_rules(trunk: str, staged: bool) -> list[str]:
    """The cites file's shape, and C1: each file the branch changed under a row's guards stands as
    that row's stamp recorded it (`guarded`), so only a stamp made after the change answers it."""
    raw = in_index(CITES, staged)
    if not raw:
        return []
    since = git("merge-base", "HEAD", trunk) or "HEAD"
    paths = [p for p in git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", since,
                            *(["--cached"] if staged else [])).splitlines() if p]
    if CITES in paths and (bad := cites_shape(raw)):
        return bad
    out = []
    for row in cites_of(raw):
        hit = [p for p in paths if p != CITES and matches(p, row.get("guards") or [])]
        now = guard_ids(hit, staged)
        # A row never stamped answers nothing, a deleted file included.
        stale = [p for p in hit if "guarded" not in row or row["guarded"].get(p) != now.get(p)]
        if stale:
            out.append(f"C1 {', '.join(stale[:5])} {'is' if len(stale) == 1 else 'are'} under the guards of "
                       f"{row['cite']} and changed since its stamp: read it, then `jig cites stamp {row['cite']}`")
    return out


def restamp_only(old: str, new: str) -> bool:
    """Whether a change of the cites file from OLD to NEW only re-stamps rows: the same rows, the
    same guards and holds, new stamps. Such a change needs no review; it still needs a check,
    since cited text is an input to what reads it."""
    def bare(raw: str) -> list[dict]:
        return [{k: v for k, v in r.items() if k not in STAMP_KEYS} for r in cites_of(raw)]
    return not cites_shape(old) and not cites_shape(new) and bool(cites_of(new)) and bare(old) == bare(new)


def cites_stamp(root: Path, cite: str, hold: str | None) -> int:
    f = root / CITES
    raw = read_text(f) if f.is_file() else ""
    if bad := cites_shape(raw):
        die("; ".join(bad), 2)
    rows = cites_of(raw)
    row = next((r for r in rows if r.get("cite") == cite), None)
    if row is None:
        die(f"{CITES} has no row {cite}: a session adds it, on the owner's yes, as "
            f'{{"cite": "{cite}"}}, then stamps it', 2)
    name, loc = cite_repo(cite)
    if loc is None:
        die(f"{name} isn't on this machine: `jig repos add {name} <path>`, then stamp", 2)
    if hold:
        if hold not in cite_tags(loc):
            die(f"{name} has no release tag {hold}", 2)
        row["hold"] = hold
    rev = cite_read_at(loc, row)
    h = cited_hash(loc, rev, cite)
    if h is None:
        die(f"{cite} isn't there at {rev} of {name}: fix the row's path or heading", 2)
    row["hash"], row["at"] = h, git("rev-parse", f"{rev}^{{commit}}", cwd=str(loc))
    os.chdir(root)
    row.pop("guarded", None)
    if row.get("guards"):
        row["guarded"] = guarded_now(row, staged=False)
    write_text(f, json.dumps(rows, indent=2) + "\n")
    print(f"stamped {cite} at {rev} of {name} ({row['at'][:12]})")
    return 0


def cites_path(root: Path, cite: str) -> int:
    """Print where the held text of CITE is, filled from the cited repo's checkout into an
    uncommitted folder under .git/jig/ with only the cited file, checked against the row's hash."""
    raw = cites_raw(root)
    if bad := cites_shape(raw):
        die("; ".join(bad), 2)
    row = next((r for r in cites_of(raw) if r["cite"] == cite), None)
    if row is None:
        die(f"{CITES} has no row {cite}", 2)
    if not row.get("hold"):
        die(f"{cite} holds no tag: it is read at its repo's trunk, where it lives", 2)
    name, loc = cite_repo(cite)
    if loc is None:
        die(f"{name} isn't on this machine: `jig repos add {name} <path>`", 2)
    path = CITE.match(cite).group(2)
    data = cite_bytes(loc, row["hold"], path)
    if data is None or cited_hash(loc, row["hold"], cite) != row.get("hash"):
        die(f"{cite} at {row['hold']} isn't what its row stamped: `jig cites` lists it", 2)
    out = git_common() / "jig" / "cites" / file_safe(name) / row["hold"] / path
    if not out.is_file() or out.read_bytes() != data:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    print(out.as_posix())
    return 0


def cmd_cites(root: Path, args) -> int:
    if args.action == "stamp":
        return cites_stamp(root, args.cite, args.hold)
    if args.action == "path":
        return cites_path(root, args.cite)
    if args.cite or args.hold:
        die("`jig cites` lists; `jig cites stamp <cite> [--hold <tag>]` and `jig cites path <cite>` take a cite", 2)
    lines, rows = cites_report(root)
    for line in lines:
        print(line)
    if lines and not rows:
        return 2
    if lines:
        print("Walk each to an end: nothing here needs to change, `jig cites stamp <cite>`; or write a spec "
              "for the change here, the row staying until that work re-stamps it.")
    else:
        print(f"{len(rows)} row{'s' if len(rows) != 1 else ''} in {CITES}, each read as stamped")
    return 0
