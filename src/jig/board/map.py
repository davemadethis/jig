"""The systems map's file, .jig/product/systems.json: its shape, reading it and saving it."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import DIR
from jig.base.files import read_text, write_text

DOCMAP_DEFAULTS = {
    "docmap": {},          # {"<page>": [globs]}: the files each page covers
    "not_docs": [],        # globs whose markdown ships as code; survey finds no home for it
}
DOCMAP_OPTIONAL = (
    "deep_subsystems",     # {"docs/<system>/<subsystem>/<folder>": rationale}: owner-approved deeper pages
    "boards",              # ["docs/<board>/<board>.md", "docs/<system>/<board>/<board>.md"]: the pages that are boards, never inferred from a path
)
DOCMAP_KEYS = (*DOCMAP_DEFAULTS, *DOCMAP_OPTIONAL)
# The repo as a tree of systems (rules-systems.md): each system owns its code, its tests and its
# page, so a change's pages and tests follow from the systems it touches. The page map every
# page rule reads, `docmap`, is derived from it (a page covers its system's code), and
# `boards`, `deep_subsystems` and `not_docs` sit beside it.
# The map says what the product is, so it is the product's (homes): `.jig/product/`. A repo
# still holding it at OLD_SYSTEMS moves it by hand, `git mv` in one trunk commit; nothing reads
# the old path but survey and update's dry run, which name the move.
SYSTEMS = f"{DIR}/product/systems.json"
OLD_SYSTEMS = f"{DIR}/process/systems.json"
MAP_UNMOVED = (f"the repo holds its map at {OLD_SYSTEMS}: `git mv {OLD_SYSTEMS} {SYSTEMS}`, in one trunk "
               "commit, before jig writes it")


def map_unmoved(root: Path) -> bool:
    """The map still at OLD_SYSTEMS: any write to SYSTEMS now would stand an empty map in its
    place, and the owner's `git mv` would then fail."""
    return (root / OLD_SYSTEMS).is_file() and not (root / SYSTEMS).exists()


SYSTEMS_DEFAULTS = {
    "systems": {},         # {"<name>": {"page", "code", "tests", "depends", "subsystems"}}
    "not_docs": [],
}
# `guides` lists the guides that span systems, `docs/<name>.md` each: apart from `systems`,
# since a guide covers no code and draws on pages' sections instead (its `Draws on:` line).
# `test_files` says where the repo's test files are and the command that runs them (`jig check`).
SYSTEMS_KEYS = ("systems", "not_docs", "deep_subsystems", "boards", "genres", "guides", "code_endings", "test_files")
# A system's own keys. `depends` names the systems whose change can break this one, so a change
# to them ends its tests' kept passes; `subsystems` nests the same shape one level down; `tables` lists the
# database tables and views the system owns, each with its shape and spec (rules-data.md, D10);
# `frozen` refuses a change to its code without the owner's waiver (R9); `check` is a command that
# guards the system and isn't a test file, a firmware build say.
SYSTEM_FIELDS = ("page", "code", "tests", "depends", "subsystems", "tables", "frozen", "check")
# A system's `tables` entry: the shape the owner gave the table (D10) and the spec that added it,
# or "adopted" for a table the database held when the repo took the standard.
TABLE_SHAPES = ("table", "dataset")


class Runner(NamedTuple):
    """An entry of `test_files`: a test runner, and the files it is handed."""
    files: list[str]       # globs
    run: str               # its command, with `{files}` where their paths go
    timeout: int | None    # seconds, None where the map leaves it to jig


class SystemCheck(NamedTuple):
    """A system's own `check`."""
    system: str
    cmd: str
    timeout: int | None


def test_runners(data: dict) -> list[Runner]:
    """The runners DATA's `test_files` declares; an entry the hook would refuse is none."""
    entries = data.get("test_files")
    return [] if test_files_problems(entries) else [Runner(e["files"], e["run"], e.get("timeout")) for e in entries]


def test_globs(data: dict) -> list[str]:
    """The globs of every file some runner takes."""
    return [g for r in test_runners(data) for g in r.files]


def system_checks(data: dict) -> dict[str, SystemCheck]:
    """Each system's own `check`, by the name its runs are recorded under: `<system> check`."""
    out = {}
    for n, e in walk_systems(data.get("systems")):
        if "check" in e and not check_problems(n, e["check"]):
            c = e["check"] if isinstance(e["check"], dict) else {"cmd": e["check"]}
            out[f"{n} check"] = SystemCheck(n, c["cmd"], c.get("timeout"))
    return out


def board_systems(data: dict) -> dict:
    """The systems map DATA holds."""
    out = {"systems": data["systems"] if isinstance(data.get("systems"), dict) else {}}
    # Every key the map takes: one left out here is lost the next time jig writes the map.
    out.update({k: data[k] for k in SYSTEMS_KEYS if k != "systems" and k in data})
    out.setdefault("not_docs", [])
    return out


def save_systems(root: Path, data: dict) -> None:
    """Write systems.json from DATA."""
    (root / SYSTEMS).parent.mkdir(parents=True, exist_ok=True)
    write_text(root / SYSTEMS, systems_json(board_systems(data)))


def walk_systems(systems, parent: str = ""):
    """Each system and subsystem as (its name, `system/subsystem` below the top, its entry)."""
    if not isinstance(systems, dict):
        return
    for name, entry in systems.items():
        if not isinstance(entry, dict):
            continue
        full = f"{parent}/{name}" if parent else name
        yield full, entry
        yield from walk_systems(entry.get("subsystems"), full)


def systems_docmap(systems) -> dict:
    """The page map the page rules read: each system's page covers its own code globs. Two
    systems naming one page share it, their globs together."""
    out: dict[str, list[str]] = {}
    for _, e in walk_systems(systems):
        page = e.get("page")
        if isinstance(page, str) and page:
            code = e.get("code") if isinstance(e.get("code"), list) else []
            out.setdefault(page, [])
            out[page] += [g for g in code if isinstance(g, str) and g not in out[page]]
    return out


def systems_board(raw: str) -> dict:
    """The board keys systems.json gives: its own four, and `docmap` derived from its systems."""
    try:
        sm = json.loads(raw) if raw.strip() else {}
    except ValueError:
        return {}
    if not isinstance(sm, dict):
        return {}
    out = {k: v for k, v in sm.items() if k in SYSTEMS_KEYS}
    out["docmap"] = systems_docmap(sm.get("systems"))
    return out


def with_map(config: dict, systems_raw: str) -> dict:
    """CONFIG with the repo's systems map laid over it."""
    config.update(systems_board(systems_raw))
    return config


def read_systems_text(root: Path) -> str:
    p = (root / SYSTEMS)
    return read_text(p, errors="replace") if p.is_file() else ""


def systems_json(data: dict) -> str:
    """systems.json as jig writes it: keys sorted, so two jobs' hand edits merge as text."""
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def systems_problems(raw: str) -> list[str]:
    """Why systems.json can't be committed: a key jig doesn't know, a value of another shape
    than the one each key reads, or a page two systems claim."""
    try:
        sm = json.loads(raw)
    except ValueError as e:
        return [f"{SYSTEMS} is not JSON: {e}"]
    if not isinstance(sm, dict):
        return [f"{SYSTEMS} is not a JSON object"]
    out = [f"{SYSTEMS}: `{k}` is not a key it holds; it holds only {', '.join(SYSTEMS_KEYS)}"
           for k in sm if k not in SYSTEMS_KEYS]
    strs = lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v)
    shape = {
        "systems": (lambda v: isinstance(v, dict), "an object mapping each system's name to its entry"),
        "not_docs": (strs, "a list of globs"),
        "deep_subsystems": (lambda v: isinstance(v, dict) and all(isinstance(x, str) for x in v.values()),
                            "an object mapping each folder to its rationale"),
        "boards": (strs, "a list of page paths"),
        "genres": (strs, "a list of the folder names under docs/ that are genres"),
        "guides": (lambda v: strs(v) and all(re.fullmatch(r"docs/[^/]+\.md", g) for g in v),
                   "a list of guide paths, each docs/<name>.md beside the pages"),
        "code_endings": (lambda v: isinstance(v, list) and all(isinstance(x, str) and re.fullmatch(r"\.[\w.+-]+", x) for x in v),
                         'a list of endings, each from its dot: [".ts", ".css"]'),
    }
    out += [f"{SYSTEMS}: `{k}` must be {why}" for k, (ok, why) in shape.items()
            if k in sm and not ok(sm[k])]
    if "test_files" in sm:
        out += test_files_problems(sm["test_files"])
    if not isinstance(sm.get("systems", {}), dict):
        return out

    def check(level: dict, parent: str) -> None:
        for name, e in level.items():
            full = f"{parent}/{name}" if parent else name
            if not isinstance(e, dict):
                out.append(f"{SYSTEMS}: system `{full}` must be an object with page, code and tests")
                continue
            out.extend(f"{SYSTEMS}: system `{full}`: `{k}` is not a system's key; it holds only "
                       f"{', '.join(SYSTEM_FIELDS)}" for k in e if k not in SYSTEM_FIELDS)
            if not isinstance(e.get("page"), str) or not e.get("page"):
                out.append(f"{SYSTEMS}: system `{full}` needs `page`, the path of its page")
            for k in ("code", "tests"):
                if not strs(e.get(k)):
                    out.append(f"{SYSTEMS}: system `{full}` needs `{k}`, a list of "
                               + ("globs" if k == "code" else "test files or smoke sections"))
            if "depends" in e and not strs(e["depends"]):
                out.append(f"{SYSTEMS}: system `{full}`: `depends` must be a list of system names")
            if "tables" in e:
                out.extend(table_entry_problems(full, e["tables"]))
            if "check" in e:
                out.extend(check_problems(full, e["check"]))
            if "frozen" in e and e["frozen"] is not True:
                out.append(f"{SYSTEMS}: system `{full}`: `frozen` must be true; a system that isn't frozen has no `frozen` key")
            if "subsystems" in e:
                if isinstance(e["subsystems"], dict):
                    check(e["subsystems"], full)
                else:
                    out.append(f"{SYSTEMS}: system `{full}`: `subsystems` must be an object of systems")

    check(sm.get("systems", {}), "")
    names = {n for n, _ in walk_systems(sm.get("systems"))} | {n.split("/")[-1] for n, _ in walk_systems(sm.get("systems"))}
    for full, e in walk_systems(sm.get("systems")):
        for d in e.get("depends") or [] if isinstance(e.get("depends"), list) else []:
            if d not in names:
                out.append(f"{SYSTEMS}: system `{full}` depends on `{d}`, which no system is")
    seen: dict[str, str] = {}
    for full, e in walk_systems(sm.get("systems")):
        page = e.get("page")
        if isinstance(page, str) and page:
            if page in seen:
                out.append(f"{SYSTEMS}: `{page}` is the page of both `{seen[page]}` and `{full}`: "
                           "a page is one system's")
            seen.setdefault(page, full)
    return out


def command_problems(at: str, entry: dict, key: str) -> list[str]:
    """Why ENTRY, named AT, can't be run: its KEY is no command, or its `timeout` no time."""
    out = []
    if not isinstance(entry.get(key), str) or not entry[key].strip():
        out.append(f"{at}: `{key}` must be a command")
    if "timeout" in entry and (type(entry["timeout"]) is not int or entry["timeout"] < 1):
        out.append(f"{at}: `timeout` must be a whole number of seconds from 1 up")
    return out


def test_files_problems(entries) -> list[str]:
    """Why `test_files` can't be committed."""
    at = f"{SYSTEMS}: `test_files`"
    form = '{"files": ["<glob>", …], "run": "<command with {files}>"}, with an optional `timeout` in seconds'
    if not isinstance(entries, list):
        return [f"{at} must be a list, one entry for each test runner: {form}"]
    out = []
    for i, e in enumerate(entries, 1):
        files = e.get("files") if isinstance(e, dict) else None
        if not (isinstance(files, list) and files and all(isinstance(g, str) and g for g in files)
                and set(e) <= {"files", "run", "timeout"}):
            out.append(f"{at}: entry {i} must be {form}")
            continue
        out += command_problems(f"{at}: entry {i}", e, "run")
        if isinstance(e.get("run"), str) and e["run"].strip() and "{files}" not in e["run"]:
            out.append(f"{at}: entry {i}: `run` needs {{files}} where the test files' paths go")
    return out


def check_problems(full: str, check) -> list[str]:
    """Why system FULL's `check` can't be committed."""
    at = f"{SYSTEMS}: system `{full}`: `check`"
    if isinstance(check, dict) and set(check) <= {"cmd", "timeout"}:
        return command_problems(at, check, "cmd")
    if isinstance(check, str):
        return [] if check.strip() else [f"{at} is empty: give it a command, or take the key out"]
    return [f'{at} must be a command, or {{"cmd": "<command>", "timeout": <seconds>}}']


def checks_need_script(data: dict) -> list[str]:
    """The keys of DATA that only a repo with a check script may hold: a gate asks for no check where
    there is none, so what they name would never be asked for."""
    return [*(["`test_files`"] if "test_files" in data else []),
            *(f"system `{n}`'s `check`" for n, e in walk_systems(data.get("systems")) if "check" in e)]


def table_entry_problems(full: str, tables) -> list[str]:
    """Why a system's `tables` can't be committed: not an object of {shape, spec} entries."""
    if not isinstance(tables, dict):
        return [f"{SYSTEMS}: system `{full}`: `tables` must be an object mapping each table or view to "
                "{\"shape\": \"table\" | \"dataset\", \"spec\": \"<spec name>\" | \"adopted\"}"]
    out = []
    for t, e in tables.items():
        if not (isinstance(e, dict) and set(e) == {"shape", "spec"} and e.get("shape") in TABLE_SHAPES
                and isinstance(e.get("spec"), str) and e.get("spec")):
            out.append(f"{SYSTEMS}: system `{full}`: table `{t}` must be {{\"shape\": \"table\" | \"dataset\", "
                       f"\"spec\": \"<spec name>\" | \"adopted\"}}, not {json.dumps(e)}")
    return out
