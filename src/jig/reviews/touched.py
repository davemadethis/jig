"""What a change touches: which tests a job's gate runs, and which earlier passes it ends."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Iterable, NamedTuple

from jig.base.paths import CHANGELOG, CITES, DECISIONS, DEFERRED_DIR, HANDOFFS, IDEAS, PROJECT_DIR, RETROS
from jig.base.git import blobs_at, git_raw, matches, show_at
from jig.cites.cites import cites_of
from jig.systems.owners import (
    C_EXT, JS_EXT, PY_EXT, TOOL_EXT, code_endings, import_edges, system_files, system_index)

# Nothing here is read by a test, unless a system's `code` or `tests` claims it: jig's own
# records, then a repo's pages and pictures. Any other file under docs/ counts, a schema a test
# reads among them. A lockfile or a shared helper is in no system and can break every test, so
# this is a list and never "whatever the map leaves out".
RECORD_DIRS = tuple(f"{d.rstrip('/')}/" for d in (PROJECT_DIR, HANDOFFS, DEFERRED_DIR, DECISIONS, IDEAS, RETROS))
PAGE_EXT = (".md", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".avif")
# A fixture's endings, so one that is gone isn't taken for a test's name. A short list on purpose:
# an ending it lacks shows at the gate as a test with no pass, where a wide guess would hide a test.
DATA_EXT = (".json", ".yaml", ".yml", ".toml", ".txt", ".csv", ".xml", ".html")


class Change(NamedTuple):
    """What a change touches, and what it leaves with no test."""
    tests: list[str]     # what a gate runs, in the map's order, then the test files only an import ties to it
    ended: set[str]      # the tests whose earlier pass it ends: those, and the users' tests
    systems: list[str]   # whose code or tests it changes, a subsystem's parents included
    users: list[str]     # whose `depends` names one of those, with a test `tests` leaves out
    bare: list[str]      # of the systems, those changed in more than a test that name no tests
    loose: list[str]     # changed files in no system, that no test imports
    subs: list[str]      # subsystems of a system changed only in its own code


def test_entries(system: dict) -> list[str]:
    return [t for t in (system.get("tests") if isinstance(system.get("tests"), list) else []) if isinstance(t, str)]


def code_globs(system: dict) -> list[str]:
    return [g for g in (system.get("code") if isinstance(system.get("code"), list) else []) if isinstance(g, str)]


def tests_of(data: dict, entries: list[str], files: Iterable[str]) -> list[str]:
    """The tests ENTRIES of a system's `tests` name among FILES, each once. An entry that names files
    names those that are code: a page or a fixture is what a test reads, not a test, and a test file
    that is gone is none, as is a page or a fixture. Any other entry is the test's own name, a section
    of a suite say."""
    out, code = [], (*code_endings(data), *TOOL_EXT)
    for e in entries:
        hit = [e] if e in files else [f for f in files if matches(f, [e])]
        if hit or any(c in e for c in "*?"):
            out += [f for f in hit if f.endswith(code)]
        elif not e.lower().endswith((*code, *PAGE_EXT, *DATA_EXT)):
            out.append(e)
    return list(dict.fromkeys(out))


def spends_no_check(data: dict, path: str) -> bool:
    """Whether a change to PATH can't break a test."""
    ours = path.startswith(RECORD_DIRS) and not path.endswith("/")
    page = path in ("README.md", CHANGELOG) or path.startswith("docs/") and path.lower().endswith(PAGE_EXT)
    return (ours or page) and not matches(path, system_files(data.get("systems")))


class Ties:
    """What ties a repo's tests to its files: the systems map in DATA, and what each test file
    imports. ALSO names test files the map doesn't, for a pass recorded under one's name. Trees are
    git trees (or commits), and each is read once."""

    def __init__(self, data: dict, also: Iterable[str] = ()):
        self.data, self.also, self.index = data, set(also), system_index(data)
        self._files: dict[str, dict[str, None]] = {}
        self._diffs: dict[tuple[str, str], list[str] | None] = {}
        self._importers: dict[str, dict[str, set[str]]] = {}
        self._changes: dict[tuple[str, str], Change | None] = {}
        self._named: dict[tuple[str, str], list[str]] = {}

    def files(self, tree: str) -> dict[str, None]:
        if tree not in self._files:
            self._files[tree] = dict.fromkeys(f for f in git_raw("ls-tree", "-r", "-z", "--name-only", "--full-tree",
                                                                 tree).split("\0") if f)
        return self._files[tree]

    def tests_in(self, system: str, tree: str) -> list[str]:
        """The tests SYSTEM names, itself and not its subsystems, at TREE."""
        if (system, tree) not in self._named:
            self._named[system, tree] = tests_of(self.data, test_entries(self.index[system]), self.files(tree))
        return self._named[system, tree]

    def tests(self, tree: str) -> list[str]:
        """Every test the map names at TREE: what a complete check runs, as far as jig can name it."""
        return list(dict.fromkeys(t for n in self.index for t in self.tests_in(n, tree)))

    def changed(self, old: str, new: str) -> list[str] | None:
        """The files that differ between two trees, or None where git no longer has one."""
        if (old, new) not in self._diffs:
            if old == new:
                return []
            p = subprocess.run(["git", "diff-tree", "-r", "-z", "--name-only", "--no-renames", old or "-", new or "-"],
                               capture_output=True)
            self._diffs[old, new] = None if p.returncode else [
                f for f in p.stdout.decode(errors="replace").split("\0") if f]
        return self._diffs[old, new]

    def same(self, old: str, new: str) -> bool:
        """Whether two trees differ only in paths that spend no check."""
        files = self.changed(old, new)
        return files is not None and all(spends_no_check(self.data, f) for f in files)

    def importers(self, tree: str) -> dict[str, set[str]]:
        """Each file of TREE → the test files that import it directly. A test also has each conftest.py
        above it, which pytest loads for it; what that imports in turn is left out."""
        if tree not in self._importers:
            files, out = self.files(tree), {}
            tests = [t for t in dict.fromkeys([*self.tests(tree), *sorted(self.also)])
                     if t in files and t.endswith((*PY_EXT, *JS_EXT, *C_EXT))]
            text = blobs_at(tree, tests)
            edges = import_edges(list(files), lambda f: text.get(f, ""), tests)
            for t in tests:
                above = {(d / "conftest.py").as_posix() for d in Path(t).parents} if t.endswith(PY_EXT) else set()
                for f in edges.get(t, set()) | {c for c in above if c in files and c != t}:
                    out.setdefault(f, set()).add(t)
            self._importers[tree] = out
        return self._importers[tree]

    def change(self, old: str, new: str) -> Change | None:
        """What the change from tree OLD to tree NEW touches; None where git no longer has one."""
        if (old, new) not in self._changes:
            files = self.changed(old, new)
            self._changes[old, new] = None if files is None else self._change(old, new, files)
        return self._changes[old, new]

    def touched(self, old: str, new: str) -> set[str] | None:
        """The tests whose pass on tree OLD the change to tree NEW ends; None where git no longer has one."""
        change = self.change(old, new)
        return None if change is None else change.ended

    def _change(self, old: str, new: str, files: list[str]) -> Change:
        have = self.files(new)
        # A moved pin is a change to the files its row guards: what reads the cited text is there.
        if CITES in files:
            was, now = ({r["cite"]: r for r in cites_of(show_at(tree, CITES))} for tree in (old, new))
            globs = [g for c in {**was, **now} for g in (now.get(c) or was[c]).get("guards") or []
                     if any((was.get(c) or {}).get(k) != (now.get(c) or {}).get(k) for k in ("hash", "at"))]
            guarded = [f for f in have if globs and matches(f, globs)]
            files = list(dict.fromkeys([*(f for f in files if f != CITES or not guarded), *guarded]))
        read = lambda f: f.endswith((*PY_EXT, *JS_EXT, *C_EXT))
        known = {t for n in self.index for t in self.tests_in(n, new)} | {t for t in self.also if t in have}
        coded: set[str] = set()       # systems whose code changed
        tested: set[str] = set()      # systems whose page or fixture in `tests` changed
        claimed: set[str] = set()
        tests: set[str] = set()
        loose = []
        for f in files:
            mine = {n for n, e in self.index.items() if matches(f, code_globs(e))}
            lists = {n for n, e in self.index.items() if matches(f, test_entries(e))}
            coded |= mine
            claimed |= mine | lists
            if f in known:
                tests.add(f)
            elif not f.endswith((*code_endings(self.data), *TOOL_EXT)):
                tested |= lists
            # A deleted file is imported by nothing now, so its importers are the old tree's.
            found = {t for t in self.importers(new if f in have else old).get(f, ()) if t in known} if read(f) else set()
            tests |= found
            if not (mine or lists or found or spends_no_check(self.data, f)):
                loose.append(f)
        # A subsystem is part of its system, so a change to it is one to the system too; its
        # siblings are not.
        up = {"/".join(n.split("/")[:i]) for n in coded for i in range(1, n.count("/") + 2)}
        names = up | {n.split("/")[-1] for n in up}
        users = [n for n, e in self.index.items() if n not in up
                 and names.intersection(e["depends"] if isinstance(e.get("depends"), list) else [])]
        own = [n for n in self.index if n in up | tested]
        for n in own:
            tests.update(self.tests_in(n, new))
        # A gate leaves these to trunk's complete check; a pass kept from before the change still ends.
        ended = tests.union(*(self.tests_in(n, new) for n in users))
        ordered = [t for n in own for t in self.tests_in(n, new)] + self.tests(new) + sorted(tests)
        systems = [n for n in self.index if n in up | claimed]
        return Change(tests=[t for t in dict.fromkeys(ordered) if t in tests], ended=ended, systems=systems,
                      users=[n for n in users if not tests.issuperset(self.tests_in(n, new))],
                      bare=[n for n in own if not self.tests_in(n, new)], loose=loose,
                      subs=[n for n in self.index if "/" in n and n not in up and n.rpartition("/")[0] in coded])
