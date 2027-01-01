"""Which system owns a file, the tests that guard it, and what is frozen."""
from __future__ import annotations

import json
import os
import posixpath
import re
import warnings
from pathlib import Path

from jig.base.paths import ADD_CHECK, CHECK, DIR, RULES_DIR
from jig.base.git import at_rev, base, git, git_raw, in_index, matches, show_at
from jig.base.markdown import unfenced
from jig.board.board import Board
from jig.board.map import SYSTEMS, system_checks, systems_docmap, walk_systems
from jig.items.specs import spec_key
from jig.systems.forms import page_forms, same_page


def system_files(systems) -> list[str]:
    """Every glob a system claims a file by: its code, and its tests that are paths (a smoke
    section's name holds no file)."""
    return [g for _, e in walk_systems(systems) for k in ("code", "tests")
            for g in (e.get(k) if isinstance(e.get(k), list) else []) if isinstance(g, str)]


def system_code(board: dict) -> list[str]:
    """Every system's `code` globs in BOARD (the map, or a board carrying its keys)."""
    systems = board.get("systems") if isinstance(board.get("systems"), dict) else {}
    return [g for _, e in walk_systems(systems) for g in (e.get("code") if isinstance(e.get("code"), list) else [])
            if isinstance(g, str)]


def frozen_systems(data: dict) -> dict[str, list[str]]:
    """Each frozen system's code globs, by its full name: one marked `frozen`, or under one that is."""
    out: dict[str, list[str]] = {}
    for full, e in walk_systems(data.get("systems")):
        if e.get("frozen") is True or full.rpartition("/")[0] in out:
            out[full] = [g for g in (e.get("code") if isinstance(e.get("code"), list) else []) if isinstance(g, str)]
    return out


def frozen_of(frozen: dict[str, list[str]], path: str) -> list[str]:
    """The FROZEN systems whose code PATH is, the innermost of each: a subsystem's file is often
    its system's too, and a waiver for the subsystem alone must open it."""
    hit = [n for n, globs in frozen.items() if matches(path, globs)]
    return [n for n in hit if not any(o.startswith(f"{n}/") for o in hit)]


def frozen_waived(name: str, waivers: set[str]) -> bool:
    """Whether WAIVERS open the frozen system NAME: they name it or a system above it."""
    return any(name == w or name.startswith(f"{w}/") for w in waivers)


def allow_frozen(text: str) -> set[str]:
    """The systems a spec's `Allow-Frozen: <system>` lines name, each on a line of its own outside
    fenced code, as `Bug-for:` is read, but to the line's end: a system's name may hold spaces."""
    lines = text.splitlines()
    return {m.group(1) for line, out in zip(lines, unfenced(lines))
            if out and (m := re.fullmatch(r"Allow-Frozen:[ \t]*([^<>\s](?:[^<>]*[^<>\s])?)[ \t]*", line))}


def job_waivers(board: "Board", name: str) -> set[str]:
    """The frozen systems job NAME may change: its entry's and its spec's, both as trunk has them,
    since the job's own branch must not be able to grant one. BOARD is trunk's (Board.load)."""
    job = board.jobs.get(name) or {}
    spec = job.get("spec") or ""
    return set(job.get("allow_frozen") or {}) | (allow_frozen(show_at(board.trunk, spec_key(board.root, spec)))
                                                 if spec.endswith(".md") else set())


def frozen_rules(board: "Board", jobs: list[str], paths: list[str]) -> list[str]:
    """R9 for PATHS, changed by JOBS (none: work on no job, which no waiver covers). The map is the
    hubnode's (R5) and says what is frozen, so a commit changing it is never judged by this rule."""
    frozen = frozen_systems(board.data)
    waivers = {w for n in jobs for w in job_waivers(board, n)} & set(frozen) if frozen else set()
    how = (f"on the owner's word, the hubnode commits `Allow-Frozen: <system>` in the job's spec on {board.trunk}"
           if jobs else f"on the owner's word, unfreeze it in {SYSTEMS} on {board.trunk} first")
    return [f"R9 {p} is the code of {n}, which is frozen: {how}" for p in paths if p != SYSTEMS
            for n in frozen_of(frozen, p) if not frozen_waived(n, waivers)]


def frozen_reached(board: "Board", globs: list[str], waivers: set[str]) -> list[str]:
    """Each frozen system GLOBS reach (a path, or a glob by the files trunk holds under it), and
    whether WAIVERS open it, for the notices before work starts."""
    frozen = frozen_systems(board.data)
    if not frozen or not globs:
        return []
    waivers = waivers & set(frozen)     # one naming a system that isn't frozen opens nothing
    files = git_raw("ls-tree", "-r", "--name-only", "-z", board.trunk).split("\0")
    hit = {n for p in [*globs, *(f for f in files if matches(f, globs))] for n in frozen_of(frozen, p)}
    return [f"{n} ({'waived' if frozen_waived(n, waivers) else 'no waiver'})" for n in sorted(hit)]


def coverage_rules(trunk: str, staged: bool, paths: list[str]) -> list[str]:
    """What a change adds that the systems map doesn't hold: a code file in no system, and,
    where it adds a system, one with no tests. Only what it adds. A new system whose code globs match
    no file yet is survey's alone (the owner, 2026-12-01): trunk names it before a job writes
    its code, which no other order allows, since only trunk edits the map (R5)."""
    raw = in_index(SYSTEMS, staged) if SYSTEMS in paths else at_rev(trunk, SYSTEMS)
    try:
        sm = json.loads(raw) if raw.strip() else {}
    except ValueError:
        return []
    systems = sm.get("systems") if isinstance(sm, dict) else None
    if not isinstance(systems, dict) or not systems:
        return []
    out: list[str] = []
    claimed = system_files(systems)
    # A rename is an add at its new path: moving a code file out of every system is refused too.
    added = git("diff", "--name-only", "--diff-filter=AR", base(trunk), *(["--cached"] if staged else [])).splitlines()
    out += [f"{f} is a code file in no system: add it to a system's code or tests in {SYSTEMS} "
            f"({RULES_DIR}/rules-systems.md)"
            for f in added if is_code(f, code_endings(sm)) and not matches(f, claimed)]
    if SYSTEMS in paths:
        try:
            had = json.loads(at_rev(trunk, SYSTEMS) or "{}")
        except ValueError:
            had = {}
        old_pages = set(systems_docmap(had.get("systems") if isinstance(had, dict) else {}))
        # A system is the code it claims: one whose page moved, or that moved under a parent, is
        # the same system while its name, its page or any of its code globs is trunk's.
        old_names = {n for n, _ in walk_systems(had.get("systems") if isinstance(had, dict) else {})}
        old_globs = set(system_code(had if isinstance(had, dict) else {}))
        for full, e in walk_systems(systems):
            code = e.get("code") if isinstance(e.get("code"), list) else []
            if e.get("page") in old_pages or full in old_names or old_globs.intersection(g for g in code if isinstance(g, str)):
                continue
            if isinstance(e.get("tests"), list) and not e["tests"] and not e.get("check"):
                out.append(f"{SYSTEMS}: new system `{full}` has no tests: list its test files or "
                           "smoke sections under `tests`, or the command that guards it as its `check`")
    return out


def doc_owners(board: "Board", path: str) -> list[str]:
    """Every docmap page that covers this file. A file can have several — its system page,
    a seam page, the page of the board it runs on — and each must be asked about."""
    return [page for page, globs in (board.data.get("docmap") or {}).items()
            if matches(path, globs)]


def tests_unrun(root: Path, data: dict) -> str:
    """In a repo with no check.sh, the systems whose tests nothing runs, and how to run them; else ""."""
    named = [n for n, e in walk_systems(data.get("systems")) if e.get("tests")]
    if not named or (root / CHECK).is_file():
        return ""
    return f"nothing runs the tests of {', '.join(named)}, since this repo has no check: {ADD_CHECK}"


def system_index(data: dict) -> dict[str, dict]:
    """Every system and subsystem by its full name (`system/subsystem`)."""
    return dict(walk_systems(data.get("systems")))


def systems_of(data: dict, path: str) -> list[str]:
    """The systems claiming PATH: its code or tests cover it, or it is their page. A subsystem
    claims its own files; its system is above it, not beside it."""
    return [n for n, e in walk_systems(data.get("systems"))
            if (isinstance(e.get("code"), list) and matches(path, e["code"]))
            or (isinstance(e.get("tests"), list) and matches(path, [t for t in e["tests"] if isinstance(t, str)]))
            or (isinstance(e.get("page"), str) and same_page(path, e["page"]))]


def dependents(data: dict, names: list[str]) -> list[str]:
    """The systems that depend on NAMES, and on those, in the order they are reached. A
    `depends` entry names a system by its full name or its last part."""
    idx = system_index(data)
    seen, out, todo = set(names), [], list(names)
    while todo:
        n = todo.pop(0)
        for full, e in idx.items():
            deps = e.get("depends") if isinstance(e.get("depends"), list) else []
            if full not in seen and (n in deps or n.split("/")[-1] in deps):
                seen.add(full)
                out.append(full)
                todo.append(full)
    return out


def system_tests(data: dict, names: list[str]) -> list[str]:
    """The tests NAMES list, each once, in their order."""
    idx = system_index(data)
    out: list[str] = []
    for n in names:
        tests = idx.get(n, {}).get("tests")
        out += [t for t in (tests if isinstance(tests, list) else []) if isinstance(t, str) and t not in out]
    return out


def cmd_systems(root: Path, args) -> int:
    """`jig systems <system, page or path>…`: a system (by name or by its page) prints its page,
    code, tests, subsystems, what it depends on and what depends on it; any other path prints
    the systems claiming it. Only the map: `reading-list` adds what to read first. With no
    argument, every system's name and page."""
    data = Board.load(root).data
    deep = data.get("deep_subsystems") if isinstance(data.get("deep_subsystems"), dict) else {}
    boards = board_pages(data)
    idx = system_index(data)
    if not args.paths:
        if not idx:
            print(f"no systems: {SYSTEMS} names none")
        for n, e in idx.items():
            print(f"{n}: {e.get('page') or '(no page)'}")
        return 0
    for i, arg in enumerate(args.paths):
        if i:
            print()
        name = arg if arg in idx else next((n for n, e in idx.items()
                                            if isinstance(e.get("page"), str) and same_page(arg, e["page"])), "")
        if name:
            e = idx[name]
            page = e.get("page") or ""
            # Only a page is a board or a deep subsystem: a figure in a deep folder is a covered file.
            kinds = [w for w, yes in (("board", any(same_page(page, b) for b in boards)),
                                      ("deep subsystem", any(os.path.dirname(f).rstrip("/") in
                                                             {d.rstrip("/") for d in deep}
                                                             for f in page_forms(page)))) if yes]
            print(f"{name}: system" + (f" ({', '.join(kinds)})" if kinds else ""))
            print(f"  page: {page}")
            for key, label in (("code", "code"), ("tests", "tests")):
                vals = e.get(key) if isinstance(e.get(key), list) else []
                print(f"  {label}: " + (", ".join(vals) if vals else
                                       "none" + (": list its test files or smoke sections" if key == "tests" else "")))
            if own := system_checks(data).get(f"{name} check"):
                print(f"  check: {own.cmd}")
            subs = e.get("subsystems") if isinstance(e.get("subsystems"), dict) else {}
            if subs:
                print("  subsystems: " + ", ".join(f"{name}/{s}" for s in subs))
            deps = e.get("depends") if isinstance(e.get("depends"), list) else []
            if deps:
                print("  depends on: " + ", ".join(deps))
            if users := dependents(data, [name]):
                print("  depended on by: " + ", ".join(users))
            continue
        owners = systems_of(data, arg)
        # A page boards names is a board's page even before a system claims it.
        if not owners and any(same_page(arg, b) for b in boards):
            print(f"{arg}: a board page no system in {SYSTEMS} names")
            continue
        print(f"{arg}: " + ("in" if owners else f"in no system in {SYSTEMS}"))
        for n in owners:
            print(f"  {n} ({idx[n].get('page') or 'no page'})")
    return 0


# Tooling directories, jig's own among them. Their contents are a tool's own records, not
# documents looking for a home, so the stray check skips them entirely.
TOOL_DIRS = (f"{DIR}/", ".claude/", ".github/", ".gitlab/", ".vscode/", ".devcontainer/")
# What a file no system claims is, by its ending, until the systems map's `code_endings` says
# (rules-systems.md, What the map leaves out). Read only through code_endings.
SRC_EXT = (".c", ".h", ".cpp", ".ino", ".rs", ".ts", ".tsx", ".js", ".jsx", ".py", ".go", ".swift")
# Build and tooling files the workaround scan reads beside the product's code.
TOOL_EXT = (".sh", ".cmake", ".kconfig")


def code_endings(sm: "dict | None") -> tuple[str, ...]:
    """The endings of product code in the systems map SM (or a board carrying its keys): its
    `code_endings`, the owner's list, or jig's default where it has none."""
    v = sm.get("code_endings") if isinstance(sm, dict) else None
    return tuple(x for x in v if isinstance(x, str)) if isinstance(v, list) else SRC_EXT


def trunk_endings(trunk: str) -> tuple[str, ...]:
    """code_endings of the map trunk holds."""
    try:
        sm = json.loads(at_rev(trunk, SYSTEMS) or "{}")
    except ValueError:
        sm = {}
    return code_endings(sm)


def page_globs(docmap: dict, page: str) -> list[str]:
    """Every glob docmap gives PAGE, under a key in either of its forms."""
    return [g for k, gs in docmap.items() if same_page(k, page) and isinstance(gs, list) for g in gs]


def board_pages(board: dict) -> list[str]:
    """The pages systems.json's boards names: a board is what a page is, never where it sits."""
    boards = board.get("boards")
    return [b for b in boards if isinstance(b, str)] if isinstance(boards, list) else []


# Code that isn't the product's: no system claims it and fold-in asks about none of it
# (rules-systems.md, What the map leaves out). Tests, vendored and built files at any depth; the
# repository's own tooling only at its root, since src/agent/tools/ is the product's own code.
NOT_PRODUCT = ("tests", "test", "__tests__", "node_modules", "vendor", "build", "dist")
TOOLING = ("scripts", "tools", "ci")


def is_product_file(f: str) -> bool:
    """A file of the product's own, by its path: not a test, a vendored or built file, the
    repo's own tooling (scripts/, tools/ and ci/ at its root), nor anything hidden."""
    return (not f.startswith((".", f"{DIR}/"))
            and not re.search(r"(^|/)\.", f)
            and not re.search(r"(^|/)(" + "|".join(map(re.escape, NOT_PRODUCT)) + r")/", f)
            and not re.match(r"(" + "|".join(map(re.escape, TOOLING)) + r")/", f)
            and not re.search(r"\.(test|spec)\.", f))


def is_code(f: str, endings: tuple[str, ...]) -> bool:
    """A product source file no system need claim to be code: survey counts it, the hook refuses
    it in no system, and fold-in asks about it. A file a system's code claims is code whatever
    its ending or folder; ENDINGS (code_endings) decide the rest."""
    return f.endswith(endings) and is_product_file(f)


def ending_of(f: str) -> str:
    """A file's ending as code_endings lists it, from its last dot; "" for none, or a dotfile."""
    suffix = Path(f).suffix
    return suffix if suffix and suffix != Path(f).name else ""


def unanswered_ending(f: str, endings: tuple[str, ...], rec: dict) -> bool:
    """Whether F, a product file no system claims, has an ending the owner hasn't answered:
    neither listed in code_endings nor recorded as no code. A page, and any file in the docs tree
    (a figure, a datasheet), is the docs' own, not this."""
    e = ending_of(f)
    return (bool(e) and e != ".md" and not f.startswith("docs/") and not f.endswith(endings) and is_product_file(f)
            and f"ending:{e}" not in rec)


def ending_findings(files: list[str], board: dict) -> list[dict]:
    """An `ending` finding for each ending of product files no system claims that code_endings
    doesn't list (rules-systems.md, What the map leaves out), with the files carrying it. A repo
    with no systems has none: its finding is that it has no map."""
    systems = board.get("systems") if isinstance(board.get("systems"), dict) else {}
    if not systems:
        return []
    claimed, endings = system_files(systems), code_endings(board)
    by: dict[str, list[str]] = {}
    for f in files:
        if unanswered_ending(f, endings, {}) and not matches(f, claimed):
            by.setdefault(ending_of(f), []).append(f)
    return [{"kind": "ending", "path": fs[0], "ref": e, "files": fs} for e, fs in sorted(by.items())]


def listing_ending(e: str, board: dict) -> str:
    """How to list ending E as code. A map with no code_endings reads jig's default list, which
    the key replaces once written, so the line to write carries the default too: `[".css"]`
    alone would stop .ts and .py being code."""
    if isinstance(board.get("code_endings"), list):
        return f'add "{e}" to code_endings in {SYSTEMS}'
    return (f'write "code_endings": {json.dumps([*code_endings(board), e])} in {SYSTEMS} (it replaces jig\'s default '
            "list, so keep those endings that are code)")


def systems_findings(board: dict, files: list[str], src: list[str]) -> dict:
    """What the systems map leaves out (rules-systems.md): a code file in no system, a system
    with no tests and no `check`, a page covering no code. A repo with no systems yet has none of these: its
    finding is that it has no map."""
    systems = board.get("systems") if isinstance(board.get("systems"), dict) else {}
    if not systems:
        return {"code_unclaimed": [], "systems_untested": [], "pages_no_code": []}
    claimed = system_files(systems)
    return {
        "code_unclaimed": [f for f in src if not matches(f, claimed)],
        "systems_untested": [n for n, e in walk_systems(systems) if not (e.get("tests") or e.get("check"))],
        "pages_no_code": [{"system": n, "page": e.get("page") or ""} for n, e in walk_systems(systems)
                          if not any(matches(f, e.get("code") if isinstance(e.get("code"), list) else [])
                                     for f in files)],
    }


PY_EXT, JS_EXT = (".py",), (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs")
C_EXT = (".c", ".h", ".cc", ".cpp", ".hpp", ".hh", ".cxx", ".ino")
JS_SPEC = re.compile(r"""(?:from\s+|import\s*\(\s*|require\s*\(\s*|import\s+)['"](\.{1,2}/[^'"]+)['"]""")
C_INCLUDE = re.compile(r'^\s*#\s*include\s+"([^"]+)"', re.M)


def import_edges(files: list[str], read, of: "list[str] | None" = None) -> dict[str, set[str]]:
    """Each of FILES, or of OF alone, → the files it imports: Python by ast, JS/TS by relative
    specifier, C/C++ by quoted include. Aliases, dynamic imports and runtime interfaces are not
    read, and a file that doesn't parse imports nothing."""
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
    for f in files if of is None else of:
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
                # TypeScript's own rule: an import names the `.js` its `.ts` file is built into.
                ts = [b[:-3] + e for e in (".ts", ".tsx")] if b.endswith(".js") else []
                to |= {next((c for c in (b, *ts, *[b + e for e in JS_EXT], *[f"{b}/index{e}" for e in JS_EXT])
                             if c in have), "")} - {""}
        elif f.endswith(C_EXT):
            for s in C_INCLUDE.findall(read(f)):
                b = posixpath.normpath(posixpath.join(os.path.dirname(f), s))
                alone = [c for c in base_of.get(Path(s).name, []) if c.endswith(s)]
                to |= {b} if b in have else set(alone[:1]) if len(alone) == 1 else set()
        if to - {f}:
            edges[f] = to - {f}
    return edges
