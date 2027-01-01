#!/usr/bin/env python3
"""Build plugin/templates/jig/jig.py from the modules under src/jig/.

    python3 scripts/build_jig.py            write jig.py
    python3 scripts/build_jig.py --check    write nothing; fail when jig.py isn't this build

Both check the modules: each imports every name it uses from the module that defines it, and
only from its own system or one its system's `depends` names in .jig/product/systems.json, and
those `depends` form no ring. So calls between systems run one way.

jig.py stays one plain file because the hooks run `git show <trunk>:.jig/jig.py`.
"""
from __future__ import annotations

import ast
import builtins
import dis
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "jig"
BUILT = ROOT / "plugin" / "templates" / "jig" / "jig.py"
SYSTEMS = ROOT / ".jig" / "product" / "systems.json"
COMMAND = "python3 scripts/build_jig.py"

# The order the modules join in. Python runs the built file top to bottom, so a module whose
# constants need another's comes after it. A new module gets its line here.
ORDER = """
base/paths base/git base/files base/locks base/markdown
board/board board/map
registry/names registry/registry
family/family family/names family/ask family/delegate
items/specs items/items items/attachments
workflows/roles
queue/queue
systems/owners systems/forms
pages/homes pages/checks pages/pages pages/levels pages/findings pages/glossary pages/tuneup
roadmap/plan roadmap/states roadmap/held roadmap/show roadmap/edit
decisions/ledgers decisions/reading decisions/records decisions/numbers decisions/touches
cites/cites cites/links
messages/inbox
staging/items staging/staging
privacy/search
data/data
designers/designers
reviews/sync reviews/handoff reviews/checkouts reviews/touched reviews/runs reviews/checks reviews/runners reviews/steps reviews/gate
export/export
rig/wave rig/rig rig/envelope
grants/grants
jobs/numbers jobs/merge jobs/open jobs/docs_only
release/release
hooks/rules hooks/install hooks/run hooks/text
survey/survey
update/update update/review
commands/main
""".split()
# The module whose docstring is jig.py's, and whose last lines run it.
MAIN = "commands/main"

# What jig writes by a rule in one module only: the fact, its owner, and the helpers that would
# let another module write it past that rule. No other module calls one.
FACTS = {
    "the next number of a decision record or an idea": ("decisions/numbers", ("highest_in_history",)),
    "a folder's path as the repos list stores it": ("registry/registry", ("swap_prefix",)),
    "an inbox message's text and place": ("messages/inbox", ("message_text", "inbox_dir")),
    "the hash of a cited text": ("cites/cites", ("cited_hash",)),
    "where the roadmap's draft sits": ("roadmap/edit", ("draft_path",)),
    "the code that allows one push": ("privacy/search", ("push_code", "short_code")),
    "a repo's address, from its git remote": ("family/names", ("remote_address",)),
}


class Module:
    """One source file: its docstring, its imports, and its body, which is what the build keeps."""
    def __init__(self, name: str):
        self.name, self.system = name, name.split("/")[0]
        self.path = SRC / f"{name}.py"
        self.where = self.path.relative_to(ROOT).as_posix()
        self.text = self.path.read_text(encoding="utf-8")
        self.tree = ast.parse(self.text, self.where)
        self.doc = ast.get_docstring(self.tree) or ""
        head = 0
        for n in self.tree.body:
            if not (isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.Expr) and n is self.tree.body[0])):
                break
            head = n.end_lineno
        self.body = "\n".join(self.text.splitlines()[head:]).strip("\n")
        self.imports = [n for n in self.tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        # The build drops an import of another module, since every name lands in one file. Only the
        # plain form at the top survives that, and only it is read against `depends`.
        self.other_forms = [n for n in ast.walk(self.tree) if of_jig(n) and not (
            isinstance(n, ast.ImportFrom) and not n.level and n.module.count(".") == 2 and n.lineno <= head
            and not any(a.asname for a in n.names))]
        self.defines = {t.id for n in self.tree.body for t in targets(n)} | {
            n.name for n in self.tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}

    def from_jig(self) -> list[tuple[int, str, str]]:
        """Each name imported from another module: its line, that module and the name."""
        return [(n.lineno, n.module[len("jig."):].replace(".", "/"), a.name) for n in self.imports
                if of_jig(n) and n not in self.other_forms for a in n.names]

    def uses(self) -> set[str]:
        """The global names its code reads or sets when it runs, as Python compiles it, so a
        local variable named like another module's function is no use of it."""
        out, todo = set(), [compile(self.text, self.where, "exec")]
        while todo:
            code = todo.pop()
            out |= {i.argval for i in dis.get_instructions(code)
                    if i.opname in ("LOAD_GLOBAL", "LOAD_NAME", "STORE_GLOBAL")}
            todo += [c for c in code.co_consts if hasattr(c, "co_code")]
        return out


def of_jig(n: ast.AST) -> bool:
    """Whether N imports jig's own code, in any form Python has."""
    names = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
    return bool(getattr(n, "level", 0)) or any(x.split(".")[0] == "jig" for x in names)


def targets(n: ast.stmt) -> list[ast.Name]:
    tops = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
    return [t for top in tops for t in ast.walk(top) if isinstance(t, ast.Name)]


def build(modules: list[Module]) -> str:
    """The modules joined: one docstring, each standard import once, then every body as it is."""
    plain, froms = set(), {}
    for m in modules:
        for n in m.imports:
            if of_jig(n):
                continue
            if isinstance(n, ast.Import):
                plain |= {ast.unparse(ast.Import([a])) for a in n.names}
            elif n.module != "__future__":
                froms.setdefault(n.module, set()).update(ast.unparse(a) for a in n.names)
    main = next(m for m in modules if m.name == MAIN)
    out = ['#!/usr/bin/env python3', f'"""{main.doc}\n"""',
           "# Built from the modules under src/jig/ in jig's own repo: a change goes there, then the build.",
           "from __future__ import annotations", "", *sorted(plain),
           *(f"from {k} import {', '.join(sorted(v))}" for k, v in sorted(froms.items()))]
    for m in modules:
        said = "" if m is main else "".join(f"# {line}\n" for line in m.doc.splitlines())
        out.append(f"\n\n# {'-' * 64} {m.name}\n{said}\n{m.body}")
    return "\n".join(out) + "\n"


def problems(modules: list[Module]) -> list[str]:
    """What breaks the source's rules, a line each."""
    systems = json.loads(SYSTEMS.read_text(encoding="utf-8"))["systems"]
    depends = {s: e.get("depends") or [] for s, e in systems.items()}
    defines, out = {m.name: m.defines for m in modules}, []
    home = {x: m.name for m in modules for x in m.defines}
    for m in modules:
        out += [f"{m.where}:{n.lineno}: `{ast.unparse(n)}`: another module is imported only as "
                "`from jig.<system>.<module> import <names>`, at the top, with no `as`" for n in m.other_forms]
        for line, source, name in m.from_jig():
            if name not in defines.get(source, ()):
                out.append(f"{m.where}:{line}: imports {name} from {source}, which doesn't define it")
            other = source.split("/")[0]
            if other != m.system and other not in depends.get(m.system, ()):
                out.append(f"{m.where}:{line}: {m.system} imports {name} from {other}, which its "
                           "`depends` in .jig/product/systems.json leaves out")
        has = m.defines | {(a.asname or a.name).split(".")[0] for n in m.imports for a in n.names}
        out += [f"{m.where}: uses {x} without importing it" + (f" from {home[x]}" if x in home else "")
                for x in sorted(m.uses() - has) if not hasattr(builtins, x) and not x.startswith("__")]
        for fact, (owner, helpers) in FACTS.items():
            out += [f"{m.where}:{i}: calls {h}, but {fact} is written by {owner} alone"
                    for i, line in enumerate(m.text.splitlines(), 1) for h in helpers
                    if m.name != owner and re.search(rf"\b{h}\(", line)]
    return out + [f".jig/product/systems.json: `depends` closes a ring: {' → '.join(r)}" for r in rings(depends)]


def rings(depends: dict[str, list[str]]) -> list[list[str]]:
    """The first ring met walking `depends` down from each system not yet cleared."""
    clear: set[str] = set()

    def walk(s: str, path: list[str]) -> list[str]:
        if s in path:
            return path[path.index(s):] + [s]
        if s not in clear:
            for d in depends.get(s, ()):
                if ring := walk(d, path + [s]):
                    return ring
            clear.add(s)
        return []

    return [ring] if (ring := next(filter(None, (walk(s, []) for s in depends)), [])) else []


def main() -> int:
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        print(__doc__, file=sys.stderr)
        return 2
    found = {p.relative_to(SRC).as_posix()[:-len(".py")] for p in SRC.rglob("*.py")}
    if found != set(ORDER):
        print(f"ORDER in scripts/build_jig.py and the files under src/jig/ differ: {', '.join(sorted(found ^ set(ORDER)))}",
              file=sys.stderr)
        return 1
    modules = [Module(name) for name in ORDER]
    text, bad = build(modules), problems(modules)
    if not check:
        if not bad:     # a jig.py built from what is refused may not run
            BUILT.write_bytes(text.encode("utf-8"))
    elif BUILT.read_text(encoding="utf-8") != text:
        bad.append(f"{BUILT.relative_to(ROOT).as_posix()} isn't what the modules under src/jig/ build: "
                   f"change the modules, never jig.py, then run {COMMAND}")
    for line in bad:
        print(line, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
