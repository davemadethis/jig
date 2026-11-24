"""Every text read and write in the named Python files states its encoding.

Python's default is the locale's: cp1252 on Windows, where jig's `→` and `—` either crash the
write or land as other bytes. Lists each call that reads or writes text with no `encoding=`, as
`file:line: call`, and exits 1 if there is one. Run by .jig/scripts/check.sh.
"""
import ast
import sys

# Path methods that read or write text, and the open()s whose mode isn't binary.
TEXT_METHODS = ("read_text", "write_text")


def mode_of(call: ast.Call, at: int):
    """The call's mode argument as a string, or None when it's left out or not a literal."""
    for kw in call.keywords:
        if kw.arg == "mode":
            return kw.value.value if isinstance(kw.value, ast.Constant) else None
    if len(call.args) > at and isinstance(call.args[at], ast.Constant):
        return call.args[at].value
    return None


def unstated(tree: ast.AST) -> list[ast.Call]:
    """The calls in TREE that read or write text with the locale's encoding."""
    found = []
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        kws = {kw.arg for kw in n.keywords}
        if "encoding" in kws:
            continue
        f = n.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if name in TEXT_METHODS:
            found.append(n)
        elif name == "open":
            # Path.open(mode) and open(path, mode): the mode is the first or second argument.
            mode = mode_of(n, 0 if isinstance(f, ast.Attribute) else 1)
            if "b" not in (mode or ""):
                found.append(n)
        elif any(kw.arg in ("text", "universal_newlines") and isinstance(kw.value, ast.Constant)
                 and kw.value.value is True for kw in n.keywords):
            found.append(n)
    return found


def main(paths: list[str]) -> int:
    bad = []
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            src = fh.read()
        for c in unstated(ast.parse(src, p)):
            bad.append(f"{p}:{c.lineno}: {ast.unparse(c.func)}(...) has no encoding=\"utf-8\"")
    for line in sorted(bad):
        print(line, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
