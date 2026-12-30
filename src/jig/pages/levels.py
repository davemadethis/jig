"""Which level a page belongs on, from the code it covers."""
from __future__ import annotations

import json
import os
import posixpath
import re
import warnings
from pathlib import Path

from jig.base.git import glob_re, matches
from jig.board.map import SYSTEMS
from jig.systems.owners import TOOL_DIRS, board_pages, code_endings
from jig.systems.forms import (
    GENRES, folder_owner, folder_page, page_folder, page_forms, reference_file, same_page)
from jig.pages.checks import RULES_NAMES
from jig.pages.pages import flat_page, named_pages, naming, pages_above

# A structure map is a hand-kept file; a JSON file past this is data, not a map.
MAP_MAX_BYTES = 1_000_000
# Build manifests: a folder holding one builds on its own, found by presence, never parsed.
MANIFESTS = ("package.json", "Cargo.toml", "go.mod", "pyproject.toml", "setup.py",
             "CMakeLists.txt", "idf_component.yml", "library.json")
OWNER_FILES = ("CODEOWNERS", ".github/CODEOWNERS", ".gitlab/CODEOWNERS", "docs/CODEOWNERS")
PY_EXT, JS_EXT = (".py",), (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs")
C_EXT = (".c", ".h", ".cc", ".cpp", ".hpp", ".hh", ".cxx", ".ino")
JS_SPEC = re.compile(r"""(?:from\s+|import\s*\(\s*|require\s*\(\s*|import\s+)['"](\.{1,2}/[^'"]+)['"]""")
C_INCLUDE = re.compile(r'^\s*#\s*include\s+"([^"]+)"', re.M)


def level_pages(files: list[str], board: dict, read) -> list[str]:
    """The docs pages a level is worked out for: a board page is what `boards` makes it."""
    have, named = set(files), named_pages(board)
    boards, not_docs = board_pages(board), board.get("not_docs") or []
    return [f for f in files if f.startswith("docs/") and f.endswith(".md") and not reference_file(f)
            and not matches(f, not_docs) and not any(same_page(b, f) for b in boards)
            and Path(f).name not in RULES_NAMES and (folder_page(f) or flat_page(f, have, named, read))]


def page_cover(files: list[str], docmap: dict, pages: list[str]) -> dict[str, set[str]]:
    """The tracked files each page's docmap globs cover, in either of its forms."""
    # Each key's globs under both forms of its page, once: page_globs per page is every key
    # against every page, which a docs tree of hundreds of pages pays for in seconds.
    forms: dict[str, list] = {}
    for k, gs in docmap.items():
        for f in page_forms(k) if isinstance(gs, list) else ():
            forms.setdefault(f, []).extend(gs)
    out = {}
    for p in pages:
        rxs = [glob_re(g) for g in forms.get(p, []) if isinstance(g, str)]
        out[p] = {f for f in files if any(r.match(f) for r in rxs)}
    return out


def subsequence(want: list[str], path: list[str]) -> bool:
    it = iter(path)
    return all(w in it for w in want)


def structure_maps(root: Path, files: list[str], pages: list[str], cover: dict, read) -> list[dict]:
    """Each tracked JSON file whose entries name two docs pages or more, as {path, declares,
    differs, naming}. An entry names a page when the page's folder names appear in order in
    its key path, ending on the last (`systems.a.parts.b` → docs/a/b.md); its files are the
    tracked files its own lists' strings match. DIFFERS are the declared pages whose files the
    docmap gives otherwise. A map that agrees is a second declaration all the same. It counts as
    a map only when two of its entries name tracked files."""
    names = {p: page_folder(p).split("/")[1:] for p in pages}
    by_last: dict[str, list[str]] = {}
    for p, n in names.items():
        if n:
            by_last.setdefault(n[-1], []).append(p)
    out = []
    for f in files:
        if (not f.endswith(".json") or f.startswith(TOOL_DIRS) or Path(f).name in MANIFESTS
                or f.endswith("-lock.json") or "node_modules/" in f
                or (root / f).is_file() and (root / f).stat().st_size > MAP_MAX_BYTES):
            continue
        text = read(f)
        # A map names two pages as keys; a file holding fewer of their names as strings can't.
        if sum(f'"{n}"' in text for n in by_last) < 2:
            continue
        try:
            data = json.loads(text)
        except (ValueError, RecursionError):
            continue
        found: dict[str, set[str]] = {}

        def walk(node, path: list[str]) -> None:
            if not isinstance(node, dict):
                return
            for k, v in node.items():
                if not isinstance(v, dict):
                    continue
                kp = path + [str(k)]
                hit = max((p for p in by_last.get(kp[-1], ()) if subsequence(names[p], kp)),
                          key=lambda p: len(names[p]), default="")
                if hit and hit not in found:
                    rxs = [glob_re(s) for lst in v.values() if isinstance(lst, list)
                           for s in lst if isinstance(s, str)]
                    found[hit] = {t for t in files if any(r.match(t) for r in rxs)}
                walk(v, kp)
        try:
            walk(data, [])
        except RecursionError:
            continue
        # Entries whose lists name tracked files: keys that happen to match page names, as a
        # locale file's do, name none.
        if sum(bool(v) for v in found.values()) >= 2:
            out.append({"path": f, "declares": sorted(found),
                        "differs": sorted(p for p in found if found[p] != cover.get(p, set())),
                        "naming": sorted(naming(root, f, files))})
    return out


def named_by(naming: list[str]) -> str:
    """The files that name a map: the code that reads or writes it by name, then a count of
    the prose that mentions it."""
    code = [f for f in naming if not f.endswith(".md")]
    prose = len(naming) - len(code)
    return (f"; named by {', '.join(code)}" if code else "; named by" if prose else "") + (
        f"{' and' if code else ''} {prose} Markdown file{'s' if prose > 1 else ''}" if prose else "")


def code_owners(files: list[str], read) -> list[tuple[re.Pattern[str], list[str]]]:
    """CODEOWNERS rules, last match wins, as gitignore-style globs read with jig's matcher."""
    f = next((o for o in OWNER_FILES if o in files), "")
    rules = []
    for line in read(f).splitlines() if f else []:
        parts = line.split("#", 1)[0].split()
        if len(parts) < 2:
            continue
        pat = parts[0].lstrip("/") if parts[0].startswith("/") else (
            parts[0] if "/" in parts[0].rstrip("/") else f"**/{parts[0]}")
        pat = pat + "**" if pat.endswith("/") else pat
        rules.append((glob_re(pat), parts[1:]))
    return rules


def import_edges(files: list[str], read) -> dict[str, set[str]]:
    """file → the tracked files it imports: Python by ast, JS/TS by relative specifier, C/C++
    by quoted include. Aliases, dynamic imports and runtime interfaces are not read."""
    import ast
    have, edges = set(files), {}
    mods: dict[str, list[str]] = {}
    for f in files:
        if f.endswith(PY_EXT):
            parts = f[:-3].split("/")
            parts = parts[:-1] if parts[-1] == "__init__" else parts
            for i in range(len(parts)):
                mods.setdefault(".".join(parts[i:]), []).append(f)
    base_of: dict[str, list[str]] = {}
    for f in files:
        base_of.setdefault(Path(f).name, []).append(f)
    for f in files:
        to: set[str] = set()
        if f.endswith(PY_EXT):
            try:
                # Only around the parse: a repo's own invalid escapes are its check's to report,
                # not a docs survey's, and jig's own warnings still show.
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    tree = ast.parse(read(f))
            except (SyntaxError, ValueError):
                continue
            for n in ast.walk(tree):
                wanted = []
                if isinstance(n, ast.Import):
                    wanted = [a.name for a in n.names]
                elif isinstance(n, ast.ImportFrom):
                    mod = n.module or ""
                    if n.level:
                        pkg = f.split("/")[:-n.level]
                        mod = ".".join(pkg + ([mod] if mod else []))
                    wanted = [mod] + [f"{mod}.{a.name}" for a in n.names]
                to |= {t for m in wanted for t in mods.get(m, [])}
        elif f.endswith(JS_EXT):
            for s in JS_SPEC.findall(read(f)):
                b = posixpath.normpath(posixpath.join(os.path.dirname(f), s))
                to |= {next((c for c in (b, *[b + e for e in JS_EXT], *[f"{b}/index{e}" for e in JS_EXT])
                             if c in have), "")} - {""}
        elif f.endswith(C_EXT):
            for s in C_INCLUDE.findall(read(f)):
                b = posixpath.normpath(posixpath.join(os.path.dirname(f), s))
                alone = [c for c in base_of.get(Path(s).name, []) if c.endswith(s)]
                to |= {b} if b in have else set(alone[:1]) if len(alone) == 1 else set()
        if to - {f}:
            edges[f] = to - {f}
    return edges


def page_levels(root: Path, files: list[str], board: dict, read, imports: bool = False,
                maps: list[dict] | None = None, only: set[str] | None = None) -> list[dict]:
    """Each page below a system with its level (rules-docs.md, Documentation: a subsystem has files
    of its own), as {path, level, into, own, covered, shared_with, evidence}. Own files are
    the files its docmap globs cover that no page but those above it covers. Levels:
    `unmapped`, with no docmap key, so its files are unknown (INTO is the page above);
    `section`, a key whose globs cover no tracked file, a section of INTO; `shared`, every file it covers
    covered by another page, a sibling (INTO, the same subsystem) or another system's (a seam,
    which misfiled_seams names); `subsystem`, with own files. Evidence is read-only: structure
    maps, CODEOWNERS and build manifests always, imports with IMPORTS. A metarepo has no code,
    and a system whose pages cover no file has no docmap to read. ONLY limits the pages judged,
    with no evidence and sharing weighed within their own systems: the hook asks whether a
    touched page is a section, which nothing outside its system decides."""
    if GENRES is not None:
        return []
    have = set(files)
    docmap = board.get("docmap") if isinstance(board.get("docmap"), dict) else {}
    deep = board.get("deep_subsystems") if isinstance(board.get("deep_subsystems"), dict) else {}
    pages = level_pages(files, board, read)

    def system_of(p: str) -> str:
        return "/".join(page_folder(p).split("/")[:2])
    if only is not None:
        maps, imports = [], False
        systems = {system_of(p) for p in only}
        pages = [p for p in pages if system_of(p) in systems]
    flats = frozenset(p for p in pages if not folder_page(p))
    cover = page_cover(files, docmap, pages)
    maps = structure_maps(root, files, pages, cover, read) if maps is None else maps
    owners = code_owners(files, read) if only is None else []
    units = {os.path.dirname(f) for f in files if Path(f).name in MANIFESTS and "/" in f}
    edges = import_edges(files, read) if imports else {}
    # A system the docmap maps nothing in gives no files to compare: its pages are not judged.
    mapped = {system_of(p) for p in pages if cover[p]}
    out = []
    for p in pages:
        # A folder no page owns is no system: the page is misplaced, which doc_homes reports.
        if (only is not None and p not in only) or page_folder(p).count("/") < 2 or system_of(p) not in mapped or not folder_owner(system_of(p), have):
            continue
        above = [u for u, _ in pages_above(p, have, deep, flats)]
        # Both forms of one page, flat and in its folder, are one page, not each other's sharer.
        others = [q for q in pages if not same_page(q, p) and q not in above]
        mine = cover[p]
        own = mine - set().union(*(cover[q] for q in others))
        sharers = sorted(q for q in others if cover[q] & mine)
        system = system_of(p)
        siblings = [q for q in sharers if system_of(q) == system]
        up = above[0] if above else folder_owner(system, have)
        # No docmap key says nothing about its files; a key whose globs match none says they are none.
        if not any(same_page(k, p) for k in docmap):
            level, into = "unmapped", up
        elif not mine:
            level, into = "section", up
        elif not own:
            level, into = "shared", siblings[0] if siblings else ""
        else:
            level, into = "subsystem", ""
        ev = []
        if level == "subsystem":
            ev.append(f"{len(own)} own file{'s' if len(own) > 1 else ''}"
                      + (f", {len(mine - own)} shared with {', '.join(sharers)}" if sharers else ""))
        if imports and own:
            rest = set().union(*(cover[q] for q in pages if system_of(q) == system and q != p)) - mine
            code = sorted(f for f in own if f.endswith((*PY_EXT, *JS_EXT, *C_EXT)))
            reached = {b: {a for a in rest if b in edges.get(a, ())} for b in code}
            reached = sorted(((b, len(a)) for b, a in reached.items() if a), key=lambda x: (-x[1], x[0]))
            if reached:
                ev.append("reached through " + "; ".join(
                    f"{b}, from {n} file{'s' if n > 1 else ''}" for b, n in reached[:5])
                    + (f" (and {len(reached) - 5} more)" if len(reached) > 5 else ""))
            elif code:
                ev.append(f"reached through none of its {len(code)} code files")
            unread = sorted({Path(f).suffix for f in own if f.endswith(code_endings(board))
                             and not f.endswith((*PY_EXT, *JS_EXT, *C_EXT))})
            ev += [f"no import evidence for {e}" for e in unread]
        ev += [f"declared in {m['path']}" for m in maps if p in m["declares"]]
        who = sorted({o for f in own for o in next((who for rx, who in reversed(owners) if rx.match(f)), [])})
        if who:
            ev.append(f"owned by {', '.join(who)} (CODEOWNERS)")
        built = sorted(u for u in units if any(f.startswith(f"{u}/") for f in own)
                       and all(f in own for f in files if f.startswith(f"{u}/")))
        if built:
            ev.append(f"builds on its own: {', '.join(built)}")
        out.append({"path": p, "level": level, "into": into, "own": sorted(own), "covered": len(mine),
                    "shared_with": sharers, "evidence": ev})
    return out


def level_line(e: dict) -> str:
    """A page's level and its evidence, as survey and redocument's seed show it."""
    if e["level"] == "unmapped":
        head = f"unmapped: no system names it: make it a system's page in {SYSTEMS}, or fold it into {e['into'] or 'its system page'}"
    elif e["level"] == "section":
        head = (f"section: covers no file: a section of {e['into'] or 'its system page'}; fold it "
                "in on the owner's yes")
    elif e["level"] == "shared":
        head = (f"shared: every file it covers is {e['into']}'s too: the same subsystem, fold one "
                "into the other" if e["into"] else
                f"shared: every file it covers is another system's too ({', '.join(e['shared_with'])}): "
                "a seam, which lives in the folder both systems share")
    else:
        return "subsystem: " + "; ".join(e["evidence"])
    return "; ".join([head, *e["evidence"]])
