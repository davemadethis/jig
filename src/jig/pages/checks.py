"""What a page must hold, and what it may not."""
from __future__ import annotations

import fnmatch
import os
import re
from pathlib import Path

from jig.base.paths import (
    CONFIG, DECISIONS, DEFERRED_DIR, DIR, DOCUMENTS, GLOSSARY, IDEAS, NOTES, PROMISES, RETROS, RULES_DIR, TEMPLATES,
    WORKAROUNDS)
from jig.base.git import at_rev, base, cat_files, diff_names, git, in_index, matches, renames, tracked
from jig.base.files import read_text
from jig.base.markdown import clip, heading_lines, link_targets, page_sections, sentences
from jig.board.board import Board
from jig.board.map import SYSTEMS
from jig.systems.owners import TOOL_DIRS, board_pages, page_globs
from jig.systems.forms import (
    DATASHEETS, GENRES, folder_owner, folder_page, genre_dir, load_genres, page_folder, page_forms,
    reference_file, same_page)
from jig.pages.homes import (
    guide_paths, product_pages, record_folders, rows_in, stated_invariants, stray_home)
from jig.pages.pages import (
    at_home, deep_home, depth_ok, flat_page, flat_spot, named_pages, naming, owner_page, page_home,
    page_in, page_shaped, reserved_page, system_above)
from jig.pages.levels import page_levels
from jig.pages.findings import finding_id, findings_record

# Board-build files, by name. A branch adding or changing one builds for a board, and a board
# has a page: the gate refuses one no registered board page's docmap covers. /jig:init also
# reads a main/ with C as firmware, which no file name can say, so this list is the gate's own.
BOARD_BUILD = ("sdkconfig*", "platformio.ini", "idf_component.yml", "west.yml", "*.ino", "*.overlay")
# Where each kind of document lives: a file by name, a folder by its trailing "/".
DOC_HOMES = {
    "AGENTS.md": "rules, always loaded",
    "CLAUDE.md": "pointer to AGENTS.md",
    "README.md": "for people outside",
    "docs/": f"what the code is now: docs/<system>.md each system, a board as much as any, docs/<system>/<subsystem>.md its subsystems one level down (deeper only where {SYSTEMS} deep_subsystems approves it); a page holding other files moves into a folder named for it, docs/<system>/<system>.md, beside the files it links; any other file there has no home",
    f"docs/…/{DATASHEETS}/": "the vendor documents a page leans on, in that page's folder; one two pages use, in the nearest folder both share",
    f"docs/{DATASHEETS}/": "a vendor document two systems use: reference files only, never a page",
    f"{DIR}/project/specs/": "a task in flight",
    f"{DIR}/process/process.md": "how the repo is worked where no other home takes it, one section per topic, read on demand",
    f"{DECISIONS}/": "one record per decision in force, changed only on its status line, deleted once a later record replaces it",
    f"{IDEAS}/": "the questions still to research, each deleted once decided or dropped",
    f"{WORKAROUNDS}/": "a record per patch that is in the code, deleted with its fix",
    f"{DEFERRED_DIR}/": "a job's review findings not taken, until the release's retro settles them",
    f"{RETROS}/": "a retro per release that had something to settle, the owner's word on each deferred finding",
    f"{TEMPLATES}/": "the shape each record starts from, jig's, rewritten by every update",
    f"{DIR}/project/staging/": "chat-born files waiting to be resolved (untracked)",
}

# The documents a repo keeps at its root: each is a home.
ROOT_DOCS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md", "CHANGELOG.md")
# Agent instruction files under their standard names. Off root, each is a second rulebook
# that an agent opening that folder may load in place of the real one.
RULES_NAMES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")
# Sections only the page contract has, so a file carrying one is a page wherever it sits.
CONTRACT_HEADS = re.compile(r"^ {0,3}##[ \t]+(Invariants|Undefined)[ \t#]*$", re.M)


def page_problems(text: str) -> list[str]:
    """What a page at home does against the page contract (rules-docs.md, Documentation)."""
    out, secs = [], page_sections(text)
    lead = [l.strip() for l in secs[0][1] if l.strip() and not l.lstrip().startswith("<!--")]
    # The title is the page's one `# ` line; whatever follows it first is the lead, or isn't.
    if lead and lead[0].startswith("# "):
        lead = lead[1:]
    if not lead or lead[0].startswith("#"):
        out.append("no lead paragraph: open with what the system is and why it exists")
    # The invariants are one list in promises.md, grouped by system (rules-docs.md, Homes): a
    # page's Invariants section only points to its system's entries.
    out += [f"invariant stated on a page: move it to {PROMISES} under `### <system>`, with its why and "
            f"its holder, and point to it here (`promises.md` I<n>): {clip(i)}" for i in stated_invariants(text)]
    return out


# A page names how the repository is worked when it names jig's own files: a `.jig/` path. The
# decision records and ideas are product, what a
# page may cite, and the plan's paths are listed as the project.
# Words ("jig", "CI", "pytest") may be the product's own, so nothing searches for them.
PROCESS_PATH = re.compile(r"(?<![\w/.~-])(?:\.\.?/)*\.jig/(?!(?:product/)?(?:decisions|ideas)(?:\.md|/)|product/promises\.md|(?:project/)?specs/|(?:process/)?handoffs/|roadmap\.md)[\w./-]*")
PROCESS_HOMES = (f"AGENTS.md for a rule every task needs, {DIR}/process/scripts/ for a step a script runs, "
                 f"a skill for a procedure an agent runs, {DIR}/process/process.md for the rest ({RULES_DIR}/rules-docs.md, "
                 "Homes)")


def process_prose(text: str) -> list[tuple[int, str]]:
    """(line number, path) for each `.jig/` path a page names outside fenced code and HTML
    comments: how the repository is worked, which a page never holds (rules-docs.md, Documentation:
    Product and process). Listed, never refused: a product that reads jig's files names them."""
    out, fence, comment = [], False, False
    for n, line in enumerate(text.splitlines(), 1):
        if not comment and line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if fence:
            continue
        kept = ""
        while line:
            if comment:
                end = line.find("-->")
                if end < 0:
                    line = ""
                else:
                    comment, line = False, line[end + 3:]
            else:
                # A comment opens only outside inline code: `<!--` quoted in prose hides nothing.
                code = [m.span() for m in re.finditer(r"`[^`]*`", line)]
                start = next((m.start() for m in re.finditer("<!--", line)
                              if not any(a <= m.start() < b for a, b in code)), -1)
                if start < 0:
                    kept, line = kept + line, ""
                else:
                    kept, line, comment = kept + line[:start], line[start + 4:], True
        out += [(n, m.group(0)) for m in PROCESS_PATH.finditer(kept)]
    return out


def process_lines(root: Path, files: list[str]) -> list[dict]:
    """A `process` finding for each `.jig/` path a page under docs/ names, one entry per line;
    the id is the page and the path, so every line naming that path shares one answer."""
    return [{"kind": "process", "path": f, "line": n, "names": path, "ref": f"{f}:{path}"}
            for f in product_pages(root, files) if f.startswith("docs/") and (root / f).is_file()
            for n, path in process_prose(read_text(root / f, errors="replace"))]


# rules-docs.md (Documentation, Product and process), said where each process line is listed.
PROCESS_WHY = ("names how the repository is worked: a page describes the product, and this goes to "
               f"{PROCESS_HOMES}; what the product itself does with that folder (reads, writes, refuses, "
               "or produces files for it) is the product's, and the owner's exception says so")


def meta_registers(root: Path, files: list[str], read) -> list[str]:
    """A metarepo's decision registers. The entry files are what pararepos cite, not where pages
    live; a register is no page, and stays wherever it is."""
    return [f for f in files if GENRES is not None and f.endswith(".md")
            and (Path(f).name == "DECISIONS.md" or bool(rows_in(read(f), None)))]


def meta_hidden(root: Path, files: list[str], not_docs: list[str], read) -> list[dict]:
    """Each not_docs glob that hides a metarepo's pages from survey, as {glob, pages}: Markdown
    outside docs/ that is no root document and no register is a page to convert, and a glob
    left over from a code repo's reading of the tree keeps it out of sight."""
    if GENRES is None:
        return []
    regs = set(meta_registers(root, files, read))
    md = [f for f in files if f.endswith(".md") and not f.startswith(("docs/", *TOOL_DIRS))
          and f not in ROOT_DOCS and f not in regs]
    return [{"glob": g, "pages": hit} for g in not_docs if (hit := [f for f in md if matches(f, [g])])]


def doc_homes(root: Path, files: list[str], not_docs: list[str],
              read=None, deep: dict | None = None, docmap=None,
              only: set[str] | None = None, names: bool = True) -> list[dict]:
    """Every tracked Markdown file with no home, as {path, kind, to, fold, naming, named_at}.
    Kinds: `rules` an agent instruction file off root, `genre` a metarepo page under docs/ but
    in no genre folder, `board` a file in the old docs/hardware/
    layout (TO is where it goes), `reserved` a page named datasheets, `deep` a page named for its folder below
    a subsystem that deep_subsystems doesn't approve, flat or not, `page` a page, old shape or
    new, in the wrong place (in a folder with no page of its own), `copy` three or more
    sentences of jig's rulesets word for word, `stray` anything else.
    DEEP is the systems map's deep_subsystems, DOCMAP the pages it names (named_pages): a flat
    file there is a page.
    READ maps a path to its text, for update, which judges the files where they will be.
    ONLY limits the files judged, and NAMES false leaves naming empty: the hook asks only
    whether the few pages a change touches have a home, and reading every file that might name
    each would cost it the whole repo."""
    read = read or (lambda f: read_text(root / f, errors="replace") if (root / f).is_file() else "")
    rules_dir = Path(__file__).resolve().parent / "process" / "rules"
    rules = " ".join(re.sub(r"\s+", " ", read_text(f)) for f in sorted(rules_dir.glob("rules-*.md"))) if rules_dir.is_dir() else ""
    load_genres(root)
    registers = meta_registers(root, files, read)
    # Until adoption moves them, a register and a folder of decision records are at home, as a
    # root CHANGELOG.md is.
    registers += [f for f in files if f.endswith(".md") and Path(f).name.lower() == "decisions.md"
                  and not f.startswith(TOOL_DIRS) and f not in registers and rows_in(read(f), None)]
    # The hook judges a few files: only their folders are read for records.
    folders = {os.path.dirname(o) for o in only or ()}
    near = files if only is None else [f for f in files if os.path.dirname(f) in folders]
    registers += [f for d, info in record_folders(root, near, read).items()
                  for f in [*(x for _, x in info["records"]), *info["other"]]]
    deep = deep if isinstance(deep, dict) else {}
    docmap = docmap or set()
    have = set(files)
    out = []

    def naming_of(f: str) -> dict[str, list[int]]:
        return naming(root, f, files) if names else {}
    # A guide that spans systems is at home beside the pages, listed in the map: it is no page.
    guides = set(guide_paths(root))
    for f in files:
        if (not f.endswith(".md") or f.startswith(TOOL_DIRS) or matches(f, not_docs)
                or (only is not None and f not in only) or f in guides):
            continue
        # The glossary is a docs file but no system's page: it is at home, in a metarepo too.
        if f == GLOSSARY:
            continue
        if f == "GLOSSARY.md":
            named = naming_of(f)
            out.append({"path": f, "kind": "stray", "to": GLOSSARY,
                        "fold": False, "naming": sorted(named),
                        "named_at": [f"{n}:{i}" for n in sorted(named) for i in named[n]]})
            continue
        # A metarepo's pages are all under docs/<genre>/,
        # and in whatever shape: outside docs/, only a root document or a register is at home.
        if GENRES is not None and (
                (f.startswith("docs/") and not at_home(f, registers, deep, have)
                 and (f.count("/") == 1 or not genre_dir("/".join(f.split("/")[:2]))))
                or (not f.startswith("docs/") and f not in registers
                    and ("/" in f or not at_home(f, registers, deep, have)))):
            named = naming_of(f)
            top = f.split("/")[0] if "/" in f and not f.startswith("docs/") else ""
            to = page_in(f"docs/{top}/{Path(f).stem}.md", have) if top else None
            out.append({"path": f, "kind": "genre" if f.startswith("docs/") else "page", "to": to,
                        "fold": bool(to and (to in have or (root / to).exists())),
                        "naming": sorted(named),
                        "named_at": [f"{n}:{i}" for n in sorted(named) for i in named[n]]})
            continue
        if reserved_page(f):
            named = naming_of(f)
            out.append({"path": f, "kind": "reserved", "to": None,
                        "fold": False, "naming": sorted(named),
                        "named_at": [f"{n}:{i}" for n in sorted(named) for i in named[n]]})
            continue
        # A README is its folder's own document for outsiders: docmap naming one asks it on
        # every change, so it is read, and it stays where it is.
        if f in docmap and Path(f).name == "README.md":
            continue
        flat = flat_page(f, have, docmap, read)
        # A page's own files are at home, but a page-shaped file in a subfolder with no page
        # of its own is a page in the wrong place.
        shaped = (not flat and not folder_page(f) and not reference_file(f)
                  and f.startswith("docs/") and owner_page(f, have, deep)
                  and (f in docmap or page_shaped(read(f))))
        if flat and depth_ok(page_folder(f), deep):
            continue
        if not flat and at_home(f, registers, deep, have) and not shaped:
            continue
        text, to = read(f), None
        # A page first: one that quotes the rulebook is still the repo's page, not a copy.
        if "/" in f and Path(f).name in RULES_NAMES:
            kind = "rules"
        elif folder_page(f) and not system_above(f, have, deep):
            kind, to = "page", page_home(f, have, deep)
        elif folder_page(f) or flat:
            kind, to = "deep", deep_home(f, deep, have)
        # The board naming a file makes it a page in any format and anywhere: fold-in asks
        # it on every change, so it is no stray, whatever its sections are called.
        elif f in docmap or (f.startswith("docs/") and page_shaped(text)):
            kind, to = "page", page_home(f, have, deep)
        elif rules and len([s for s in sentences(text) if s in rules]) >= 3:
            kind = "copy"
        else:
            kind, to = "stray", stray_home(f) or None
        named = naming_of(f)
        out.append({"path": f, "kind": kind, "to": to,
                    "fold": bool(to and kind != "stray" and (to in have or (root / to).exists())),
                    "naming": sorted(named),
                    "named_at": [f"{n}:{i}" for n in sorted(named) for i in named[n]]})
    return out


def page_shapes(root: Path, files: list[str], not_docs: list[str], docmap: set[str],
                skip: set[str], read, sections: frozenset[str] = frozenset(),
                only: set[str] | None = None) -> list[dict]:
    """Pages in the wrong one of their two shapes, as {path, to, into, fold, named}: a page
    named for its folder with nothing else there to hold, which goes flat beside its parent's
    page (INTO false), and a flat page with a folder of its own name, which goes into it (INTO
    true). SKIP are the files with no home, reported already. NAMED is false where the flat
    page would be neither in DOCMAP nor page-shaped, so read as a note. SECTIONS are pages that
    cover no file (page_levels): each folds into the page above it, so its form is moot, unless
    its other form is there too. ONLY limits the pages judged; company is still the whole tree's."""
    have, out = set(files), []
    def company(f: str) -> bool:
        # An ignored datasheet isn't tracked, but the folder on disk or the page's link says it's there.
        d = page_folder(f)
        return (any(g.startswith(f"{d}/") and g != f for g in have) or (root / d / DATASHEETS).is_dir()
                or any(t.startswith(f"{d}/") for t in link_targets(f, read(f))))
    for f in files:
        if f in skip or matches(f, not_docs) or (only is not None and f not in only):
            continue
        if folder_page(f):
            to = f"{page_folder(f)}.md"
            if not company(f) and to not in have and flat_spot(to, have) and f not in sections:
                out.append({"path": f, "kind": "shape", "to": to, "into": False, "fold": False,
                            "named": f in docmap or page_shaped(read(f))})
        elif flat_page(f, have, docmap, read) and company(f):
            to = f"{page_folder(f)}/{Path(f).stem}.md"
            # Both forms present are one page twice, folded whatever its level.
            if f in sections and to not in have:
                continue
            out.append({"path": f, "kind": "shape", "to": to, "into": True, "fold": to in have, "named": True})
    return out


def misfiled_seams(files: list[str], board: dict) -> list[dict]:
    """Each page filed in a system's folder whose docmap globs cover a file another system's
    page also covers, as {path, other}: a seam filed under one side, which the reading list
    would climb from as that side's subsystem. A board page under a system is its system's, whatever
    its globs reach, so none is listed."""
    docmap = board.get("docmap") if isinstance(board.get("docmap"), dict) else {}
    boards = board_pages(board)
    # A system is docs/<system> in a code repo, docs/<genre>/<page> in a metarepo.
    n = 1 if GENRES is None else 2

    def system_of(k: str) -> str:
        return "/".join(page_folder(k).split("/")[:n + 1])
    tops = {k: system_of(k) for k in docmap
            if k.startswith("docs/") and k.endswith(".md") and page_folder(k).count("/") == n}
    have, out = set(files), []
    for p, globs in docmap.items():
        if (not isinstance(globs, list) or not p.startswith("docs/") or page_folder(p).count("/") < n + 1
                or any(same_page(b, p) for b in boards)):
            continue
        system = system_of(p)
        # A folder no page owns is no system: the page is misplaced, which doc_homes reports.
        if not folder_owner(system, have):
            continue
        other = next((t for f in files if matches(f, globs)
                      for t, s in tops.items() if s != system and matches(f, docmap[t] or [])), "")
        if other:
            out.append({"path": p, "other": other})
    return out


def shape_fix(e: dict) -> str:
    """What to do with a page in the wrong shape, shared by survey and update."""
    if e["into"]:
        return (f"has a folder of its own name, {page_folder(e['path'])}/: "
                f"{'fold it into' if e['fold'] else 'move it to'} {e['to']}")
    return (f"flat at {e['to']}: its folder holds nothing else"
            + ("" if e["named"] else f"; make it a system's page in {SYSTEMS}, or it reads as a note there"))


def board_build(f: str) -> bool:
    return any(fnmatch.fnmatchcase(Path(f).name, b) for b in BOARD_BUILD)


def unpaged_build(board: dict, files: list[str]) -> list[tuple[str, str]]:
    """Each board-build file in FILES no registered board page's docmap covers, with the page
    docmap maps it to when there is one: that page is the board's, missing only from boards
    (an old-layout repo after update), and needs listing, not writing."""
    docmap = board.get("docmap") if isinstance(board.get("docmap"), dict) else {}
    pages = board_pages(board)
    globs = [g for p in pages for g in page_globs(docmap, p)]
    return [(f, next((p for p, gs in docmap.items() if isinstance(gs, list) and matches(f, gs)), ""))
            for f in files if board_build(f) and not matches(f, globs)]


def unpaged_fix(f: str, page: str) -> str:
    if page:
        return f"{SYSTEMS} gives {f} to the system whose page is {page}, which its boards doesn't list: add it to boards"
    return (f"write the board's page with /jig:hardware, list it in {SYSTEMS} boards, and add "
            f"{f} to its system's code")


def board_refusals(board: dict, trunk: str, at: str) -> list[str]:
    """Every board has a page: a board-build file the branch adds or changes that no registered
    board page's docmap covers, and a registered board page the branch deletes or moves. A
    boards entry naming a page that is nowhere yet is survey's to report: the page may be on
    another job's branch, and refusing here would hold every job until that one merges. A repo
    that builds for no board has nothing here to refuse."""
    rng = f"{trunk}...{at}"
    changed = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames",
                  "--diff-filter=AM", rng).splitlines()
    out = [f"{f} builds for a board no page covers: {unpaged_fix(f, page)}"
           for f, page in unpaged_build(board, changed)]
    gone = set(git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames",
                   "--diff-filter=D", rng).splitlines())
    # Flat to folder or back is the same page: boards names it in either form.
    there = set(git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", at).splitlines())
    out += [f"{p} is a board page {SYSTEMS} boards lists, and this branch deletes or moves it: "
            "keep it, or move its boards entry and its system's page with it on trunk first"
            for p in board_pages(board) if set(page_forms(p)) & gone and not set(page_forms(p)) & there]
    return out


def shared_home(a: str, b: str, have: set[str]) -> str:
    """The datasheets/ of the nearest folder above both A and B that has a page of its own,
    docs/datasheets/ at the top."""
    common = os.path.commonpath([a, b]).split("/")
    while len(common) > 1 and not folder_owner("/".join(common), have):
        common.pop()
    return f"{'/'.join(common)}/{DATASHEETS}/"


def datasheet_links(root: Path, files: list[str], pages: list[str], deep: dict,
                    not_docs: list[str]) -> tuple[list[str], list[tuple[str, str]], list[tuple[str, str, str]]]:
    """Files in a page's folder, or in docs/datasheets/, that no page or note there links;
    links into a datasheets/ folder that point at nothing on disk (disk, not git: an ignored
    datasheet that was fetched is present); and links into the datasheets/ of a page that is
    not the linker's own or above it, with the shared folder the file belongs in."""
    have = set(files)
    notes = [f for f in files if f.endswith(".md") and f not in pages and f.startswith("docs/")
             and not reference_file(f) and not matches(f, not_docs) and owner_page(f, have, deep)]
    linked, missing, misplaced = set(), [], []
    for page in pages + notes:
        text = read_text(root / page, errors="replace") if (root / page).exists() else ""
        for path in link_targets(page, text):
            linked.add(path)
            if not reference_file(path):
                continue
            if not (root / path).exists() and (page, path) not in missing:
                missing.append((page, path))
            owner = path[:path.index(f"/{DATASHEETS}/")]
            here = page_folder(page) if page in pages else os.path.dirname(page)
            if here != owner and not here.startswith(f"{owner}/"):
                misplaced.append((page, path, shared_home(owner, here, have)))
    pool = f"docs/{DATASHEETS}/"
    unlinked = [f for f in files if f not in linked and f not in pages and not matches(f, not_docs)
                and (f.startswith(pool) or (f.startswith("docs/") and not folder_page(f)
                                            and owner_page(f, have, deep)))]
    return unlinked, missing, misplaced


def heading_rules(trunk: str, staged: bool, paths: list[str], not_docs: list[str]) -> list[str]:
    """A heading is the address `<page> § <heading>` cites, as a section number was before the
    page contract, so a page holds each once. Two jobs that each add `## Cache` to a shared page
    merge cleanly into two, and every citation then lands on both. Only a change that raises a
    heading's count past one is refused, so a page that already holds a duplicate stays editable
    and movable."""
    files = [f for f in paths if f.startswith("docs/") and f.endswith(".md") and not reference_file(f)
             and not matches(f, not_docs) and Path(f).name not in ("CHANGELOG.md", "DECISIONS.md")]
    if not files:
        return []
    b = base(trunk)
    came_from = {new: old for old, new in renames(b, staged).items()}
    # A move that rewrites most of a page is a delete and an add to git. What the change deleted
    # is where such a page came from, so its duplicates are no new ones either.
    gone = [f for f in git("-c", "core.quotePath=false", "diff", *(["--cached"] if staged else []),
                           "--name-only", "--diff-filter=D", b).splitlines() if f.endswith(".md")]
    out = []
    for f in files:
        olds = [came_from[f]] if f in came_from else [f, *gone]
        before = [heading_lines(at_rev(b, o)) for o in olds]
        for key, copies in heading_lines(in_index(f, staged)).items():
            if len(copies) > max(1, *(len(h.get(key, [])) for h in before)):
                lines = ", ".join(str(n) for n, _ in copies)
                out.append(f"{f} has `{copies[0][1]}` {len(copies)} times (lines {lines}): a heading "
                           f"is the address `{f} § {copies[0][1]}` cites, so a page "
                           f"holds each once. Rename one or join the sections ({RULES_DIR}/rules-docs.md, Documentation)")
    return out


def stray_rules(root: Path, data: dict, trunk: str, staged: bool) -> list[str]:
    """A new Markdown file under docs/ or at the root that isn't a page or a root document. One the base
    has already, moved or not, is survey's to list. DATA is the config with the systems map this change
    leaves. A job can't edit the map, so a new page under docs/ shows it is one by its sections."""
    new = [f for f in diff_names("--diff-filter=A", "-M", base(trunk), *(["--cached"] if staged else []))
           if f.endswith(".md") and (f.startswith("docs/") or "/" not in f and not f.startswith("LICENSE"))]
    if not new:
        return []
    load_genres(root)
    home = {*ROOT_DOCS, GLOSSARY, *guide_paths(root), *named_pages(data)}
    return [f"{f} has no home: a note for the owner goes in {NOTES}/, a report in {DOCUMENTS}/. A page under docs/ "
            f"has an Invariants section; one with no invariants needs its system to name it in {SYSTEMS} first, which "
            f"the hubnode does on trunk. A file {CONFIG} lists in `not_docs` stays ({RULES_DIR}/rules-docs.md, Homes)"
            for f in new if f not in home and not matches(f, data.get("not_docs") or []) and not reference_file(f)
            and not (f.count("/") > 1 and genre_dir("/".join(f.split("/")[:2])))
            and not (f.startswith("docs/") and page_shaped(in_index(f, staged)))]


def form_entries(root: Path, files: list[str], board: dict, read, only: set[str]) -> list[dict]:
    """page_shapes as survey judges FILES, for the pages in ONLY: pages with no home, sections,
    and a shape the owner made an exception of left out."""
    not_docs = board.get("not_docs") or []
    deep = board.get("deep_subsystems") if isinstance(board.get("deep_subsystems"), dict) else {}
    docmap = named_pages(board)
    homeless = {h["path"] for h in doc_homes(root, files, not_docs, read, deep, docmap, only, names=False)}
    sections = frozenset(e["path"] for e in page_levels(root, files, board, read, only=only)
                         if e["level"] == "section")
    rec = findings_record(board)
    return [e for e in page_shapes(root, files, not_docs, docmap, homeless, read, sections, only)
            if not rec.get(finding_id(e), "").startswith("exception:")]


def form_candidates(paths: list[str], files: list[str] = (), born: set[str] = frozenset()) -> set[str]:
    """The pages whose form PATHS can change: each page among them, and both forms of the page
    of each folder above each, whose company it is. A page BORN or gone gives the pages in FILES
    under its folder a home or takes it, which decides whether their form is judged at all."""
    out = {f for p in born for f in files
           if f.startswith(f"{page_folder(p)}/") and f.endswith(".md")}
    for p in paths:
        if not p.startswith("docs/"):
            continue
        if p.endswith(".md"):
            out.add(p)
        parts = p.split("/")
        for i in range(2, len(parts)):
            out |= set(page_forms("/".join(parts[:i]) + ".md"))
    return out


def page_form_rules(root: Path, board: "Board", trunk: str, staged: bool, guarded: list[str]) -> list[str]:
    """A page this change puts in the wrong form, as survey words it. Form's fix is a `git mv`
    any branch can make, unlike depth's, so it is refused. Only what this change does is: an
    entry the base already has is survey's, as an old line in a touched page is never refused.
    Only the pages the change can reform are judged, so a commit costs what it touches."""
    if not any(f.startswith("docs/") for f in guarded):
        return []
    b = base(trunk)
    q = ("-c", "core.quotePath=false")
    # From the root: run in a subfolder, both list only what is under it.
    before = [f for f in git(*q, "ls-tree", "-r", "--name-only", b, cwd=str(root)).splitlines() if f]
    after = [f for f in git(*q, "ls-files", cwd=str(root)).splitlines()
             if f and (staged or (root / f).exists())]
    was, now = set(before), set(after)
    only = form_candidates(guarded, before + after,
                           {p for p in guarded if p.endswith(".md") and (p in was) != (p in now)})

    def reader(files: list[str], rev: str | None):
        # Every docs page's text in one git call: a page outside ONLY is still read for its
        # level, and a call per page would cost a large tree minutes.
        md = [f for f in files if f.startswith("docs/") and f.endswith(".md")]
        if rev is None:
            texts = {f: read_text(root / f, errors="replace") for f in md if (root / f).is_file()}
        else:
            got = cat_files([f"{rev}:{f}" for f in md])
            texts = {f: got[f"{rev}:{f}"] for f in md}
        return lambda f: texts[f] if f in texts else (at_rev(rev, f) if rev else in_index(f, staged))
    old = {e["path"] for e in form_entries(root, before, board.data, reader(before, b), only)}
    # An unnamed page's fix is a docmap key, trunk's (R5), not a move: survey's alone.
    return [f"{e['path']}: {shape_fix(e)} ({RULES_DIR}/rules-docs.md, Documentation: this change puts the "
            "page in the wrong form; make the move in it)"
            for e in form_entries(root, after, board.data, reader(after, "" if staged else None), only)
            if e["named"] and e["path"] not in old]
