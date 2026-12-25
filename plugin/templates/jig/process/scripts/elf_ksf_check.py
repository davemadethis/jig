#!/usr/bin/env python3
"""The firmware check (rules-firmware.md): F9 on each C file, F2, F3 and F4 on the built image.

  elf_ksf_check.py [--elf <path>] [--max-ksf 35] [--budget <json-or-toml>] <src_dirs...>

Prints one line per broken rule. Exits 0 when none is, 1 when one is, 2 when it couldn't
read what it was given: it never passes having read nothing. $NM names the toolchain's nm.
"""
import argparse
import json
import os
import re
import struct
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path

BANNED = {"_sbrk": "F4: the heap can grow", "__aeabi_d*": "F2: software double arithmetic"}
DECISION = re.compile(r"\b(?:if|for|while|case)\b|&&|\|\||\?")
TOKEN = re.compile(r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'", re.S)
F9_MARK = re.compile(r"(?://|/\*).*\bjig F9:\s*\w")
# An attribute's parentheses are not a function's.
ATTRIBUTE = re.compile(r"\b(?:__attribute__|_Alignas|__declspec)\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)")


class Unreadable(Exception):
    pass


def one_branch(code: str) -> str:
    """CODE without its preprocessor lines, keeping one branch of each conditional: both
    branches of an #if/#else may open the same brace. `#if 0` and C++'s linkage braces go."""
    out, stack = [], []  # stack: [this branch kept, some branch was kept]
    for line in code.replace("\\\n", " ").split("\n"):
        m = re.match(r"\s*#\s*(\w*)\s*(.*)", line)
        if not m:
            if all(kept for kept, _ in stack):
                out.append(line)
            continue
        word, rest = m[1], m[2].strip()
        if word in ("if", "ifdef", "ifndef"):
            keep = not (word == "if" and rest == "0" or word != "ifndef" and re.search(r"(?<!!)\b__cplusplus\b", rest))
            stack.append([keep, keep])
        elif word in ("elif", "else") and stack:
            stack[-1] = [not stack[-1][1], True]
        elif word == "endif" and stack:
            stack.pop()
    return "\n".join(out)


def shared_globals(statement: str) -> int:
    """How many non-constant variables other files can reach STATEMENT, a file-scope one with
    each brace's contents dropped, defines."""
    s = re.sub(r"\[[^\]]*\]", "", statement)
    if re.match(r"\s*(?:typedef|extern)\b", s) or re.search(r"\bstatic\b", s):
        return 0
    s = re.sub(r"\b(?:struct|union|enum)\b\s*(?:\w+\s*)?(?:\{\})?", " TYPE ", s)
    head = s.split("=")[0]
    if "(" in head and not re.match(r"[^(]*\(\s*\*", head):
        return 0  # a prototype or a macro call; `(*` first is a function pointer, a variable
    while "(" in s:
        shorter = re.sub(r"\(\s*\*\s*(const\b)?[^()]*\)|\([^()]*\)", lambda m: f" * {m[1] or ''} fn " if "*" in m[0] else " ", s)
        if shorter == s:
            break
        s = shorter
    declarators = [d.split("=")[0] for d in s.split(",")]
    if len([w for w in re.findall(r"[A-Za-z_]\w*", declarators[0]) if w not in ("const", "volatile")]) < 2:
        return 0  # a type alone: `struct x {...};`
    base_const = bool(re.search(r"\bconst\b", declarators[0].split("*")[0]))
    # What `*` points to may be const while the pointer is not.
    return sum(not (re.search(r"\bconst\b", d.rsplit("*", 1)[1]) if "*" in d else base_const) for d in declarators)


def measure(raw: str) -> dict:
    """A C file's F9 numbers, from its braces, not its layout."""
    code = TOKEN.sub(lambda m: '""' if m[0][0] in "\"'" else " " + "\n" * m[0].count("\n"), raw.replace("\r\n", "\n"))
    loc = sum(1 for line in code.split("\n") if line.strip())
    text = ATTRIBUTE.sub(" ", one_branch(code))
    worst, name, shared = 0, "no function", 0
    depth, start, head, in_function = 0, 0, "", False
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start, in_function = i, "=" not in head and "(" in head
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                break
            if depth == 0 and in_function:
                complexity = 1 + len(DECISION.findall(text[start:i]))
                if complexity > worst:
                    worst, name = complexity, re.search(r"(\w*)\s*\(", head)[1]
                head = ""
            elif depth == 0:
                head += "{}"
        elif depth == 0 and ch == ";":
            shared += shared_globals(head)
            head = ""
        elif depth == 0:
            head += ch
    if depth:
        raise Unreadable("its braces don't balance, so its functions can't be told apart")
    return {"ksf": worst + 5 * shared + loc // 20, "worst": worst, "name": name, "globals": shared, "loc": loc}


def check_sources(dirs: list, limit: int) -> list:
    found, files = [], []
    for d in map(Path, dirs):
        here = [d] if d.is_file() else sorted(d.rglob("*.c"))
        if not here:
            raise Unreadable(f"{d}: no C file there")
        files += here
    for f in files:
        raw = f.read_text(encoding="utf-8", errors="replace")
        if F9_MARK.search(raw):
            continue
        try:
            m = measure(raw)
        except Unreadable as e:
            raise Unreadable(f"{f.as_posix()}: {e}") from None
        if m["ksf"] > limit:
            found.append(f"{f.as_posix()}: F9: KSF {m['ksf']} is over {limit}: {m['worst']} for {m['name']}, "
                         f"5 x {m['globals']} shared globals, {m['loc']} lines / 20")
    return found


def check_symbols(elf: str, allow: dict) -> list:
    nm = os.environ.get("NM") or "nm"
    try:
        run = subprocess.run([nm, "--print-size", elf], capture_output=True, encoding="utf-8", errors="replace")
    except OSError as e:
        raise Unreadable(f"{nm} did not run ({e.strerror}): set NM to the toolchain's nm") from None
    if run.returncode:
        raise Unreadable(f"{nm} can't read {elf}: {run.stderr.strip()}")
    symbols = sorted({line.split()[-1] for line in run.stdout.splitlines() if len(line.split()) > 1})
    if not symbols:
        raise Unreadable(f"{nm} lists no symbol in {elf}: check the image before it is stripped")
    return [f"{elf}: {why}: `{s}` is linked in" for s in symbols for banned, why in BANNED.items()
            if fnmatchcase(s, banned) and not any(fnmatchcase(s, a) for a in allow)]


def image_sizes(elf: str) -> dict:
    """The bytes the image's sections take in flash and in RAM, from its section headers."""
    b = Path(elf).read_bytes()
    if b[:4] != b"\x7fELF":
        raise Unreadable(f"{elf} is not an ELF image")
    try:
        end, wide = "<" if b[5] == 1 else ">", b[4] == 2
        offset = struct.unpack_from(end + ("Q" if wide else "I"), b, 40 if wide else 32)[0]
        entry, count = struct.unpack_from(end + "HH", b, 58 if wide else 46)
        sizes = {"flash": 0, "ram": 0}
        for i in range(count):
            _, kind, flags, _, _, size = struct.unpack_from(end + ("IIQQQQ" if wide else "IIIIII"), b, offset + i * entry)
            if flags & 2:  # SHF_ALLOC: it takes memory on the target
                sizes["flash"] += size if kind != 8 else 0  # SHT_NOBITS: zeroed at startup, not stored
                sizes["ram"] += size if flags & 1 else 0  # SHF_WRITE
    except (struct.error, IndexError):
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
    try:
        found = check_sources(args.src_dirs, args.max_ksf)
        if args.elf:
            budget = read_budget(args.budget) if args.budget else {}
            found += check_symbols(args.elf, budget.get("allow", {}))
            if "flash" in budget or "ram" in budget:
                sizes = image_sizes(args.elf)
                found += [f"{args.elf}: F3: {k} takes {sizes[k]} bytes, over its budget of {budget[k]}"
                          for k in sizes if k in budget and sizes[k] > budget[k]]
    except (Unreadable, OSError) as e:
        print(f"elf_ksf_check: {e}", file=sys.stderr)
        return 2
    for line in found:
        print(line, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
