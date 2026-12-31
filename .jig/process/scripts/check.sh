#!/usr/bin/env bash
# Two levels. With no argument this is the quick check: it runs on every stop (the hook's
# limit is 300s), and while working, beside the smoke sections a change touched. With --full
# it adds the complete suite: the check role runs that once per gate, or once per batch on
# trunk. Exit 2 blocks the agent from finishing; stderr is shown to it.
set -u

fail() { echo "check: $1" >&2; exit 2; }
# No bytecode beside the source: roles_svg.py imports jig.py, and smoke copies whatever lands in
# plugin/templates/jig/ into every .jig/ it makes.
export PYTHONDONTWRITEBYTECODE=1
# The Python running jig when jig started this (jig queue sets JIG_PYTHON, one path, which may
# hold a space), else the one the plugin's hooks find, which may be two words (py -3).
if [ -n "${JIG_PYTHON:-}" ]; then
  py=("$JIG_PYTHON")
else
  . plugin/scripts/python.sh
  [ -n "$py" ] || fail "no Python 3.9 or newer found"
  py=($py)
fi
"${py[@]}" -c '' 2>/dev/null || fail "Python doesn't run: ${py[*]}"

# --- quick -----------------------------------------------------------------
command -v claude >/dev/null 2>&1 || fail "claude isn't found on the PATH, so the plugin wasn't validated"
said=$(claude plugin validate ./plugin 2>&1) || { printf '%s\n' "$said" >&2; fail "claude plugin validate ./plugin failed"; }
# jig.py is built from the modules under src/jig/: it matches them, and calls between systems run
# one way (scripts/build_jig.py says each rule).
"${py[@]}" scripts/build_jig.py --check || fail "the modules under src/jig/ or the jig.py they build (python3 scripts/build_jig.py builds it)"
# compile() rather than py_compile, which writes __pycache__ beside the source whatever
# PYTHONDONTWRITEBYTECODE says, and smoke copies that folder into every .jig/ it makes.
"${py[@]}" -W error -c 'import pathlib, sys
for f in sys.argv[1:]: compile(pathlib.Path(f).read_text(encoding="utf-8"), f, "exec")' plugin/templates/jig/jig.py scripts/roles_svg.py scripts/build_jig.py || fail "jig.py does not compile"
# A top-level name defined twice in jig.py: the later one silently wins, so a new function named
# like an old one breaks every caller of the old one, and compiles.
"${py[@]}" - plugin/templates/jig/jig.py <<'PY' || fail "jig.py defines a top-level name twice: rename one"
import ast, sys
path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    tree = ast.parse(f.read())
seen, bad = {}, []
for n in tree.body:
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        names = [n.name]
    elif isinstance(n, (ast.Assign, ast.AnnAssign)):
        names = [t.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) if isinstance(t, ast.Name)]
    else:
        continue
    for name in names:
        if name in seen:
            bad.append(f"{path}:{n.lineno}: {name} is defined twice, at lines {seen[name]} and {n.lineno}")
        else:
            seen[name] = n.lineno
for line in bad:
    print(line, file=sys.stderr)
sys.exit(1 if bad else 0)
PY
# Every text read and write in jig.py names UTF-8: with none named Python follows the locale, a
# code page on Windows. Its helpers read_text(p) and write_text(p, s) name it; this names each
# line that reads or writes text another way without it.
"${py[@]}" - plugin/templates/jig/jig.py <<'PY' || fail "jig.py reads or writes text without naming UTF-8 (use read_text(p) / write_text(p, s), or encoding=\"utf-8\")"
import ast, sys
path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    tree = ast.parse(f.read())
def named(call):
    return any(k.arg == "encoding" and isinstance(k.value, ast.Constant)
               and str(k.value.value).lower().replace("-", "") == "utf8" for k in call.keywords)
def binary(call):
    mode = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "mode"), None)
    return isinstance(mode, ast.Constant) and "b" in str(mode.value)
bad = []
for n in ast.walk(tree):
    if not isinstance(n, ast.Call):
        continue
    f = n.func
    text = any(k.arg in ("text", "universal_newlines") and isinstance(k.value, ast.Constant) and k.value.value
               for k in n.keywords)
    opens = (isinstance(f, ast.Name) and f.id == "open") or (
        isinstance(f, ast.Attribute) and f.attr == "open" and not (isinstance(f.value, ast.Name) and f.value.id == "os"))
    method = isinstance(f, ast.Attribute) and f.attr in ("read_text", "write_text")
    if (text or method or (opens and not binary(n))) and not named(n):
        bad.append(n.lineno)
for line in bad:
    print(f"{path}:{line}: text read or written without UTF-8 named", file=sys.stderr)
sys.exit(1 if bad else 0)
PY
# The skill once called decision-cards is decide, and no page names the old one.
! grep -rn 'decision-cards' docs >&2 || fail "a page names decision-cards: the skill is decide"
# docs/workflows.md's pictures are derived: derive.sh redraws them at every merge, so a gate's
# checkout, which holds trunk's copies beside the job's jig.py, isn't compared here.

# --- complete --------------------------------------------------------------
if [ "${1:-}" = "--full" ]; then
  bash tests/smoke.sh || fail "smoke failed (bash tests/smoke.sh)"
fi

exit 0
