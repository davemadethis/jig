"""Finding pages: by name, by folder, and the page above one."""
from __future__ import annotations

import os
import re
from pathlib import Path

from jig.base.paths import CONFIG, JOBS, TOOL_FILES
from jig.base.git import grep_hits
from jig.board.map import SYSTEMS
from jig.systems.owners import board_pages
from jig.systems.forms import (
    DATASHEETS, GENRES, folder_owner, folder_page, genre_dir, page_folder, page_forms, page_root,
    reference_file)
from jig.pages.checks import CONTRACT_HEADS, ROOT_DOCS, RULES_NAMES
from jig.pages.levels import level_line


def name_forms(path: str, files: list[str]) -> tuple[list[str], re.Pattern[str]]:
    """What names PATH in a text, and the pattern that finds it there (naming)."""
    base = Path(path).name
    pats = [path] + ([base] if base != path and [Path(f).name for f in files].count(base) == 1 else [])
    return pats, re.compile(r"(?:(?<![\w./-])|(?<=\./))(?:" + "|".join(map(re.escape, pats)) + r")(?![\w/-])")


def naming(root: Path, path: str, files: list[str]) -> dict[str, list[int]]:
    """The tracked files that name PATH, each with its line numbers: by path, or by bare name
    when no other tracked file has that name, since a bare `AGENTS.md` could mean any of them.
    A match needs a path boundary on both sides, so `ui.md` is not `touch_ui.md` and
    `docs/ui.md` is not `app/docs/ui.md`; a leading `./` or `../` still counts.
    A handoff records what was true then, and jig's own files define the names, so neither cites."""
    pats, bound = name_forms(path, files)
    # -I: a datasheet or firmware image that happens to hold the bytes is no citation.
    out: dict[str, list[int]] = {}
    for f, line, text in grep_hits("-I", "-F", *[a for p in pats for a in ("-e", p)], "--", ".", cwd=root):
        if (not line.isdigit() or f == path or "/handoffs/" in f"/{f}"
                or f in (*TOOL_FILES, CONFIG, SYSTEMS, JOBS) or not bound.search(text)):
            continue
        out.setdefault(f, []).append(int(line))
    return out


def inbound(root: Path, path: str, files: list[str]) -> int:
    return len(naming(root, path, files))


def reserved_page(path: str) -> bool:
    """A page named for a folder called datasheets: a system or subsystem under the reserved
    name, which would be read as reference files."""
    parts = path.split("/")
    return parts[0] == "docs" and len(parts) >= 3 and parts[-2] == DATASHEETS == Path(path).stem


def page_shaped(text: str) -> bool:
    """Sections only a page has, in the contract's shape."""
    return bool(CONTRACT_HEADS.search(text))


def flat_spot(path: str, have: set[str]) -> bool:
    """Where a flat page can sit: directly in docs/, or beside the page of the folder it is in.
    Nothing in the path tells such a page from a note beside it; flat_page says which."""
    parent, name = os.path.dirname(path), os.path.basename(path)
    return (path.startswith("docs/") and path.endswith(".md") and not folder_page(path)
            and not reference_file(path)
            and name not in RULES_NAMES and Path(path).stem != DATASHEETS
            and (page_root(parent) or bool(folder_owner(parent, have))))


def flat_page(path: str, have: set[str], docmap, read) -> bool:
    """docs/<name>.md or docs/<...>/<name>.md: a page with no folder of its own, which the
    systems map names (DOCMAP: named_pages) or its own sections make a page. Any other file there is
    one of its folder page's. A genre has no page, so a file directly in it is a page."""
    return flat_spot(path, have) and (path in docmap or genre_dir(os.path.dirname(path))
                                      or page_shaped(read(path)))


def page_in(path: str, have) -> str:
    """The form of page PATH that HAVE holds, PATH itself when it holds neither."""
    return next((f for f in page_forms(path) if f in have), path)


def owner_page(path: str, have: set[str], deep: dict) -> str:
    """The page whose folder PATH sits in, nearest first: its own folder's page holds the
    files it links. Empty when no folder above PATH has a page."""
    parts = path.split("/")
    for i in range(len(parts) - 1, 1, -1):
        d = "/".join(parts[:i])
        if (page := folder_owner(d, have)) and depth_ok(d, deep):
            return page
    return ""


def pages_above(page: str, have: set[str], deep: dict,
                flat: frozenset[str] = frozenset()) -> list[tuple[str, str]]:
    """Each page above PAGE in the docs tree, nearest first, as (page above, page below it).
    A page named for its folder climbs, and a flat page in FLAT; any other docmap key, a file
    outside the docs tree, has no page above it. A seam's page sits in the folder its two
    systems share, so what is above it is above both."""
    out, below = [], page
    while ((folder_page(below) or below in flat)
           and (up := owner_page(page_folder(below), have, deep))):
        out.append((up, below))
        below = up
    return out


def depth_ok(folder: str, deep: dict) -> bool:
    """A docs folder may hold a page: docs/<system> and docs/<system>/<subsystem> always, each
    level below that only with the owner's rationale in the systems map's deep_subsystems. The key
    is trunk-only (R5), so the agent proposing a level can't approve it. Every level needs its
    own entry: approving docs/a/b/c says nothing about docs/a/b/c/d."""
    return not unapproved(folder, deep)


def unapproved(folder: str, deep: dict) -> list[str]:
    """Each level of FOLDER below a subsystem that deep_subsystems doesn't approve."""
    parts = folder.split("/")
    if parts[0] != "docs":
        return []
    # A genre adds no depth: its pages are systems, as docs/<system> is in a code repo.
    first = 4 if GENRES is None else 5
    return [d for i in range(first, len(parts) + 1) if not (
        isinstance(r := deep.get(d := "/".join(parts[:i])), str) and r.strip())]


def deep_fix(h: dict, deep: dict, level: dict | None = None) -> str:
    """A deep page's choices, shared by survey and update. LEVEL is its page_levels entry,
    None where there is none. A section covers no file, so it is no subsystem by rules-docs.md's
    definition, no rationale can hold, and the fold is the one choice; a shared page gets
    level_line's one answer; a subsystem's own files are the rationale's evidence."""
    move = f"{'fold it into' if h['fold'] else 'move it to'} {h['to']}"
    if level and level["level"] == "section":
        return f"{move}: it owns no files, so it is a section, not a subsystem"
    if level and level["level"] in ("shared", "unmapped"):
        return level_line(level)
    own = level["own"] if level and level["level"] == "subsystem" else []
    ask = " and ".join(unapproved(page_folder(h["path"]), deep))
    have = (f", naming the files it has of its own ({', '.join(own[:3])}{' …' if len(own) > 3 else ''})"
            if own else "")
    return f"{move}, or ask the owner to approve {ask} in {SYSTEMS} deep_subsystems, with its rationale{have}"


def at_home(path: str, registers: list[str], deep: dict, have: set[str] = frozenset()) -> bool:
    """rules-docs.md (Documentation) lists these homes; a change there changes this. A file in a
    page's folder that isn't a page is one of that page's files, wherever it sits below it."""
    return (path in ROOT_DOCS or reference_file(path, have) or path in registers
            or (folder_page(path) and depth_ok(os.path.dirname(path), deep) and system_above(path, have, deep))
            or (not folder_page(path) and bool(owner_page(path, have, deep))))


def system_above(page: str, have: set[str], deep: dict) -> bool:
    """A folder page sits where a page may: its folder is a system's, flat in the page root,
    or inside a folder a page owns. A folder no page owns is no system, so a page below it is
    misplaced, the test a flat page passes through owner_page."""
    up = os.path.dirname(os.path.dirname(page))
    return page_root(up) or bool(owner_page(os.path.dirname(page), have, deep))


def page_home(path: str, have: set[str], deep: dict) -> str:
    """Flat beside the nearest page that has a folder, as a subsystem's page sits in its
    system's folder; else a system of its own, flat in docs/. A page of that name already
    there, flat or in its folder, is where it folds. Where the page would be deeper than the
    docs tree allows, the nearest page itself: fold it in. In a metarepo, the system of its own
    is flat in its genre folder. A page in its own folder moves with that folder, so it climbs
    from the folder above and lands in its folder unless the flat form is there to fold into,
    or the folder holds nothing else: a lone page lands flat, the form the hook lets in."""
    stem, folders = Path(path).stem, path.split("/")[:-1]
    own = folder_page(path)
    if own:
        folders = folders[:-1]
    lone = own and not any(f.startswith(f"{page_folder(path)}/") and f != path for f in have)

    def there(d: str) -> str:
        flat, inner = f"{d}/{stem}.md", f"{d}/{stem}/{stem}.md"
        return flat if (own and (flat in have or lone)) or (not own and inner not in have) else inner
    for i in range(len(folders), 1, -1):
        d = "/".join(folders[:i])
        if (page := folder_owner(d, have)) and depth_ok(d, deep):
            return there(d) if depth_ok(f"{d}/{stem}", deep) else page
    return there("/".join(folders[:2]) if GENRES is not None and len(folders) >= 2 else "docs")


def deep_home(path: str, deep: dict, have: set[str] = frozenset()) -> str:
    """The page of the nearest folder above PATH's own that the docs tree allows: in that
    folder, or flat beside it when only that one is there."""
    d = os.path.dirname(page_folder(path))
    while not depth_ok(d, deep):
        d = os.path.dirname(d)
    page = f"{d}/{os.path.basename(d)}.md"
    return f"{d}.md" if page not in have and f"{d}.md" in have else page


def named_pages(board: dict) -> set[str]:
    """The files the board names as pages, docmap's keys and boards: a flat file is a page
    when one of these names it, whatever its sections."""
    docmap = board.get("docmap") if isinstance(board.get("docmap"), dict) else {}
    return {f for p in set(docmap) | set(board_pages(board)) for f in page_forms(p)}
