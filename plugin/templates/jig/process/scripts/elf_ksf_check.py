#!/usr/bin/env python3
"""The firmware check (rules-firmware.md): F9 on each C file, F2, F3 and F4 on the built image.

  elf_ksf_check.py [--elf <path>] [--max-ksf 35] [--budget <json-or-toml>] <src_dirs...>

Prints one line per broken rule, and one per rule it didn't check. Exits 0 when none is broken,
1 when one is, 2 when it couldn't read what it was given. $NM names the toolchain's nm.
"""
import argparse
import copy
import json
import os
import re
import struct
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path
from types import SimpleNamespace

ARM = 40  # e_machine
HEAP = "_sbrk"
SOFT_DOUBLE = "__aeabi_d*"
# Any allocator by its name's end, and the C library's own, which grow by _sbrk where it is linked.
ALLOCATOR = re.compile(r"\w*alloc(?:ate)?(?:_r)?", re.I)
C_ALLOCATOR = re.compile(r"_*(?:m|c|re)alloc(?:_r)?")
CPP = (".cpp", ".cc", ".cxx", ".c++", ".C", ".ino", ".h", ".hpp", ".hh", ".hxx", ".inc", ".inl", ".ipp", ".tpp")
DECISION = re.compile(r"\b(?:if|for|while|case)\b|&&|\|\||\?")
# These open only inside a function: met anywhere else, a function was not recognised.
STATEMENTS = ("if", "for", "while", "do", "switch", "case", "return", "goto")
PIECE = re.compile(r"[{};]|\w+|&&|\|\||[^{};\w&|?]+|.", re.S)
TOKEN = re.compile(r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'", re.S)
# The reason sits on the marker's own line: the next line is code.
F9_MARK = re.compile(r"\bjig F9:[ \t]*\w")
# An attribute's parentheses are not a function's.
GROUP = r"\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)"
PARENS = r"\s*(?!\(\s*\*)" + GROUP
ATTRIBUTE = re.compile(r"\b(?:__attribute__|_Alignas|alignas|__declspec|__aligned|__ALIGNED|__section|__SECTION)" + PARENS)
CALL = re.compile(rf"\b(\w+)({PARENS})")
MACRO_NAME = re.compile(r"[A-Z][A-Z0-9_]*|__\w+")
# A call that is a declaration's type: by its name, by the `(*` after it, or by standing first.
TYPE_CALL = re.compile(rf"\b(?:_Atomic|_*typeof(?:_unqual)?_*){PARENS}|\b\w+{PARENS}(?=\s*\(\s*\*)")
FIRST_CALL = re.compile(rf"^(\s*(?:(?:const|volatile)\s+)*)(?:\w+{PARENS}\s*)+(?=[\w*])")
MACRO_LINES = re.compile(rf"\s*(?:\w+{PARENS}\s*)+")
TAGGED = re.compile(rf"\b(?:struct|union|enum)\b\s*(?:\w+{PARENS}\s*)*\w*\s*$")
TYPE_WORDS = ("const", "volatile", "void", "char", "short", "int", "long", "float", "double", "signed", "unsigned", "bool")
# What only a parameter list holds: nothing, a type's name, two words in a row, or a `*` that multiplies no number.
PARAMETERS = re.compile(rf"\(\s*\)|\b(?:{'|'.join(TYPE_WORDS)}|\w+_t)\b|\b[A-Za-z_]\w*\s+[A-Za-z_]|\*(?!\s*[\d(])")
# The combinations of one file's conditionals the check follows at once.
READINGS = 256


class Unreadable(Exception):
    pass


def is_prototype(name: str, args: str) -> bool:
    """Whether NAME's parentheses ARGS, in a declaration with no value, hold parameters, not a macro's arguments."""
    args = re.sub(r"\b(?:sizeof|_*[Aa]lignof_*)\s*\([^()]*\)", "0", args)
    if PARAMETERS.search(args):
        return True
    # Only numbers and strings are a macro's; for any other word the text doesn't say, so the name's case does.
    return bool(re.search(r"\b[A-Za-z_]", args)) and not MACRO_NAME.fullmatch(name)


def shared_globals(statement: str) -> int:
    """How many non-constant variables other files can reach STATEMENT, a file-scope one with
    each brace's contents dropped, defines."""
    s = re.sub(r"\[[^\]]*\]", "", ATTRIBUTE.sub(" ", statement))
    if re.search(r"\b(?:static|extern|typedef)\b", s):
        return 0
    s = FIRST_CALL.sub(r"\1 TYPE ", TYPE_CALL.sub(" TYPE ", s))
    s = re.sub(r"\)" + PARENS, ")", s)  # a function pointer's own parameters
    if "=" not in re.sub(GROUP, "", s) and any(is_prototype(*c) for c in CALL.findall(s)):
        return 0
    s = CALL.sub(" ", s)
    s = re.sub(r"\b(?:struct|union|enum)\b\s*(?:\w+\s*)?(?:\{\})?", " TYPE ", s)
    head = s.split("=")[0]
    if "(" in head and not re.match(r"[^(]*\(\s*\*", head):
        return 0  # a prototype, its name in parentheses; `(*` first is a function pointer, a variable
    while "(" in s:
        shorter = re.sub(r"\(\s*\*\s*(const\b)?[^()]*\)|\([^()]*\)", lambda m: f" * {m[1] or ''} fn " if "*" in m[0] else " ", s)
        if shorter == s:
            break
        s = shorter
    declarators = [d.split("=")[0] for d in s.split(",")]
    words = [w for w in re.findall(r"[A-Za-z_]\w*", declarators[0]) if w not in ("const", "volatile")]
    if len(words) < 2 or all(w in (*TYPE_WORDS, "TYPE") for w in words):
        return 0  # a type alone, `struct x {...};`, or a macro call alone
    base_const = bool(re.search(r"\bconst\b", declarators[0].split("*")[0]))
    # What `*` points to may be const while the pointer is not.
    return sum(not (re.search(r"\bconst\b", d.rsplit("*", 1)[1]) if "*" in d else base_const) for d in declarators)


def body_kind(head: str) -> str:
    """What the brace after HEAD, the file-scope text before it, opens."""
    head = ATTRIBUTE.sub(" ", head)
    bare = head
    while bare != (bare := re.sub(r"\([^()]*\)", " ", bare)):
        pass
    if re.search(r'\bextern\s*""\s*$', bare):
        return "linkage"
    if re.search(r"(?<![=!<>])=(?!=)", bare):
        return "value"
    if TAGGED.search(head):
        return "type"
    if "(" in head:
        return "function"
    return "type" if re.search(r"\b(?:struct|union|enum)\b", head) else "unknown"


def function_name(head: str) -> str:
    """The word before HEAD's last parentheses: a macro's line may stand above the function's."""
    bare = ATTRIBUTE.sub(" ", head)
    while bare != (bare := re.sub(r"\([^()]*\)", "\0", bare)):
        pass
    return (re.findall(r"(\w+)\s*\0", bare) or ["a function"])[-1]


def condition(word: str, rest: str) -> tuple:
    """A conditional's test, and whether its first branch is the one where the test holds, so
    `#ifdef X` and `#if !defined(X)` are one question."""
    rest = re.sub(r"\bdefined\s*\(?\s*(\w+)\s*\)?", r"defined(\1)", rest)
    test = (rest if word == "if" else f"defined({rest})").replace(" ", "")
    if m := re.fullmatch(r"!\(?(\w+|defined\(\w+\))\)?", test):
        return m[1], False
    return "0" if test == "(0)" else test, word != "ifndef"


def merged(readings: list) -> list:
    """READINGS with those standing at the same place made one, the worst of each count kept."""
    out = {}
    for r in readings:
        key = (r.depth, r.linkage, r.kind, r.head, frozenset(r.known.items()))
        if key not in out:
            out[key] = r
            continue
        o = out[key]
        if r.worst > o.worst:
            o.worst, o.name = r.worst, r.name
        o.decisions, o.shared, o.skipped = max(o.decisions, r.decisions), max(o.shared, r.shared), o.skipped or r.skipped
        o.chunks |= r.chunks
    if len(out) > READINGS:
        raise Unreadable(f"its #if branches combine in more than {READINGS} ways")
    return list(out.values())


def read_on(r, pieces: list) -> bool:
    """Carry the reading R through PIECES of code; False when a brace closes that none opened."""
    for p in pieces:
        if p in STATEMENTS and (r.depth == 0 or r.kind != "function"):
            r.skipped = True
        if p == "{":
            if r.depth == 0:
                r.kind = body_kind(r.head)
                if r.kind == "linkage":
                    r.linkage, r.head = r.linkage + 1, ""
                    continue
                r.decisions = 0
            r.depth += 1
        elif p == "}":
            if r.depth == 0:
                if not r.linkage:
                    return False
                r.linkage, r.head = r.linkage - 1, ""
                continue
            r.depth -= 1
            if r.depth:
                continue
            r.known = {}
            if r.kind == "function":
                if r.decisions + 1 > r.worst:
                    r.worst, r.name = r.decisions + 1, function_name(r.head)
                r.head = ""
            else:
                r.skipped = r.skipped or r.kind == "unknown" and r.decisions > 0
                r.head = "" if r.kind == "unknown" else r.head + "{}"
        elif r.depth:
            r.decisions += bool(DECISION.fullmatch(p))
        elif p == ";":
            r.shared += shared_globals(r.head)
            r.head = ""
        else:
            r.head += p if p.strip() else " "
    # Lines that are only macro calls read alike, or each #if around one would double the readings.
    r.head = "MACRO() " if MACRO_LINES.fullmatch(r.head) else " ".join(r.head.split()) + " "
    return True


def measure(raw: str) -> dict:
    """A C file's F9 numbers, from its braces, not its layout. Each branch of an #if is read from
    where the #if stands, and the worst one counts: only `#if 0` is no branch."""
    code = TOKEN.sub(lambda m: '""' if m[0][0] in "\"'" else " ", raw.replace("\r\n", "\n"))
    loc = sum(1 for line in code.split("\n") if line.strip())
    readings = [SimpleNamespace(depth=0, linkage=0, kind="", head="", known={}, decisions=0, worst=0,
                                name="no function", shared=0, skipped=False, chunks=set())]
    stack, chunk, macro, code_chunks = [], [], (0, ""), 0

    def flush() -> None:
        nonlocal readings, code_chunks
        text = "\n".join(chunk) + "\n"
        chunk.clear()
        if text.strip() and not dead():
            code_chunks += 1
            pieces = PIECE.findall(text)
            for r in readings:
                r.chunks.add(code_chunks)
            readings = merged([r for r in readings if read_on(r, pieces)])

    def dead() -> bool:
        return any(g.test == "0" and (g.taken is None) == g.holds for g in stack)

    for line in code.replace("\\\n", " ").split("\n"):
        m = re.match(r"\s*#\s*(\w*)\s*(.*)", line)
        if not m:
            chunk.append(line)
            continue
        word, rest = m[1], m[2].strip()
        if word == "define" and not dead():
            macro = max(macro, (1 + len(DECISION.findall(rest)), re.match(r"\w*", rest)[0]))
        if word not in ("if", "ifdef", "ifndef", "elif", "elifdef", "elifndef", "else", "endif"):
            continue
        flush()
        if word in ("if", "ifdef", "ifndef"):
            test, holds = condition(word, rest)
            # A test an earlier #if hung a brace on has its answer already.
            first = [r for r in readings if r.known.get(test, holds) == holds and (test, holds) != ("0", True)]
            others = [r for r in readings if r.known.get(test, not holds) != holds and (test, holds) != ("0", False)]
            stack.append(SimpleNamespace(test=test, holds=holds, others=others, taken=None, rest=[], closed=False))
            readings = copy.deepcopy(first)
            continue
        if not stack:
            raise Unreadable(f"its #{word} has no #if")
        g = stack[-1]
        if g.taken is None:
            g.taken = readings
        else:
            g.rest += readings
        if word != "endif":
            g.closed = word == "else"
            readings = copy.deepcopy(g.others)
            continue
        stack.pop()
        rest_of = g.rest if g.closed else g.rest + g.others
        if g.test != "0" and {(r.depth, r.linkage) for r in g.taken} != {(r.depth, r.linkage) for r in rest_of}:
            for r in g.taken:
                r.known = {**r.known, g.test: g.holds}
            for r in rest_of:
                r.known = {**r.known, g.test: not g.holds}
        readings = merged(g.taken + rest_of)
    flush()
    readings = [r for r in readings if r.depth == 0]
    # Code only a dropped reading passed through was not measured.
    if stack or not readings or len(set().union(*(r.chunks for r in readings))) < code_chunks:
        raise Unreadable("its braces or its #if lines don't balance, so its functions can't be told apart")
    if any(r.skipped for r in readings):
        raise Unreadable("it holds statements in no function the check can recognise (old-style parameters, or a "
                         "macro for a brace), so they can't be measured")
    worst, name = max(macro, max((r.worst, r.name) for r in readings))
    shared = max(r.shared for r in readings)
    return {"ksf": worst + 5 * shared + loc // 20, "worst": worst, "name": name, "globals": shared, "loc": loc}


def check_sources(dirs: list, limit: int, unchecked: list) -> list:
    found, files, others = [], [], 0
    for d in map(Path, dirs):
        here = [d] if d.is_file() else sorted(d.rglob("*.c"))
        if not here:
            raise Unreadable(f"{d}: no C file there")
        files += here
        others += 0 if d.is_file() else sum(f.suffix in CPP or f.suffix.lower() in CPP for f in d.rglob("*"))
    if others:
        unchecked.append(f"F9 on {others} header, include and C++ files: left to the reviewer")
    for f in files:
        raw = f.read_text(encoding="utf-8", errors="replace")
        if any(F9_MARK.search(m[0]) for m in TOKEN.finditer(raw) if m[0][0] == "/"):
            continue
        try:
            m = measure(raw)
        except Unreadable as e:
            raise Unreadable(f"{f.as_posix()}: F9: {e}. Rewrite it, or measure it by hand and mark the "
                             "file `jig F9: <reason>`") from None
        if m["ksf"] > limit:
            found.append(f"{f.as_posix()}: F9: KSF {m['ksf']} is over {limit}: {m['worst']} for {m['name']}, "
                         f"5 x {m['globals']} shared globals, {m['loc']} lines / 20")
    return found


def check_symbols(elf: str, allow: dict, unchecked: list) -> list:
    nm = os.environ.get("NM") or "nm"
    try:
        run = subprocess.run([nm, "--print-size", elf], capture_output=True, encoding="utf-8", errors="replace")
    except OSError as e:
        raise Unreadable(f"{nm} did not run ({e.strerror}): set NM to the toolchain's nm") from None
    if run.returncode:
        raise Unreadable(f"{nm} can't read {elf}: {run.stderr.strip()}")
    # The compiler names a copy it made of a function `malloc.part.0`.
    symbols = sorted({line.split()[-1].split(".")[0] for line in run.stdout.splitlines() if len(line.split()) > 1})
    if not symbols:
        raise Unreadable(f"{nm} lists no symbol in {elf}: check the image before it is stripped")
    banned = {HEAP: "F4: the heap can grow"}
    if elf_header(elf)[2] == ARM:
        banned[SOFT_DOUBLE] = "F2: software double arithmetic"
    else:
        # Elsewhere the helpers' names prove nothing: a chip's ROM table lists them unused.
        unchecked.append(f"F2 on {elf}: not an Arm image, so only -Wdouble-promotion shows a double")
    heaps = [s for s in symbols if ALLOCATOR.fullmatch(s) and not (HEAP in symbols and C_ALLOCATOR.fullmatch(s))
             and not any(fnmatchcase(s, a) for a in allow)]
    if heaps:
        more = f" and {len(heaps) - 3} more" if len(heaps) > 3 else ""
        unchecked.append(f"F4 on {elf}: {', '.join(heaps[:3])}{more} may allocate without {HEAP}: left to the reviewer")
    return [f"{elf}: {why}: `{s}` is linked in" for s in symbols for name, why in banned.items()
            if fnmatchcase(s, name) and not any(fnmatchcase(s, a) for a in allow)]


def elf_header(elf: str) -> tuple:
    """The image's byte order, whether it is 64-bit, its machine and its bytes."""
    b = Path(elf).read_bytes()
    if b[:4] != b"\x7fELF" or len(b) < 52:
        raise Unreadable(f"{elf} is not an ELF image")
    end = "<" if b[5] == 1 else ">"
    return end, b[4] == 2, struct.unpack_from(end + "H", b, 18)[0], b


def image_sizes(elf: str) -> dict:
    """The bytes the image's sections take in flash and in RAM, from its section headers."""
    end, wide, _, b = elf_header(elf)
    try:
        offset = struct.unpack_from(end + ("Q" if wide else "I"), b, 40 if wide else 32)[0]
        entry, count = struct.unpack_from(end + "HH", b, 58 if wide else 46)
        sizes = {"flash": 0, "ram": 0}
        for i in range(count):
            _, kind, flags, _, _, size = struct.unpack_from(end + ("IIQQQQ" if wide else "IIIIII"), b, offset + i * entry)
            if flags & 2:  # SHF_ALLOC: it takes memory on the target
                sizes["flash"] += size if kind != 8 else 0  # SHT_NOBITS: zeroed at startup, not stored
                sizes["ram"] += size if flags & 1 else 0  # SHF_WRITE
    except struct.error:
        raise Unreadable(f"{elf} is cut short") from None
    if not any(sizes.values()):
        raise Unreadable(f"{elf} has no section that takes memory")
    return sizes


def read_budget(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith(".toml"):
        try:
            import tomllib
        except ImportError:
            raise Unreadable(f"{path}: TOML needs Python 3.11 or later: write the budget as JSON") from None
        parse = tomllib.loads
    else:
        parse = json.loads
    try:
        budget = parse(text)
    except ValueError as e:
        raise Unreadable(f"{path}: {e}") from None
    if not isinstance(budget, dict) or not budget or set(budget) - {"flash", "ram", "allow"}:
        raise Unreadable(f"{path}: it holds flash, ram and allow, one or more, and nothing else")
    for k in ("flash", "ram"):
        if k in budget and (type(budget[k]) is not int or budget[k] <= 0):
            raise Unreadable(f"{path}: {k} must be a whole number of bytes")
    allow = budget.get("allow", {})
    if not isinstance(allow, dict) or not all(isinstance(v, str) and v.strip() for v in allow.values()):
        raise Unreadable(f"{path}: allow must give each symbol its reason")
    return budget


def main() -> int:
    ap = argparse.ArgumentParser(description="The firmware check: rules F2, F3, F4 and F9 of rules-firmware.md.")
    ap.add_argument("--elf", help="the built image: its banned symbols, and its size with --budget")
    ap.add_argument("--max-ksf", type=int, default=35, help="the highest KSF a C file may have (35)")
    ap.add_argument("--budget", help="a JSON or TOML file: flash and ram in bytes, allow {symbol: reason}")
    ap.add_argument("src_dirs", nargs="*", help="folders of the repo's own C files")
    args = ap.parse_args()
    if not (args.src_dirs or args.elf):
        ap.error("nothing to check: name a source folder, --elf, or both")
    if args.budget and not args.elf:
        ap.error("--budget needs --elf, the image it measures")
    unchecked = []
    try:
        found = check_sources(args.src_dirs, args.max_ksf, unchecked)
        if not args.src_dirs:
            unchecked.append("F9: no source folder named")
        if args.elf:
            budget = read_budget(args.budget) if args.budget else {}
            found += check_symbols(args.elf, budget.get("allow", {}), unchecked)
            sizes = image_sizes(args.elf)
            found += [f"{args.elf}: F3: {k} takes {sizes[k]} bytes, over its budget of {budget[k]}"
                      for k in sizes if k in budget and sizes[k] > budget[k]]
            unchecked += [f"F3 on {k}, which takes {sizes[k]} bytes: no budget for it" for k in sizes if k not in budget]
        else:
            unchecked.append("F2, F3 and F4: no --elf")
    except (Unreadable, OSError) as e:
        print(f"elf_ksf_check: {e}", file=sys.stderr)
        return 2
    for line in [*found, *(f"not checked: {u}" for u in unchecked)]:
        print(line, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
