"""`jig check`: hands the tests that are due to the commands the systems map names for them."""
from __future__ import annotations

import os
import shlex
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

from jig.base.git import die, git, worktree_tree
from jig.board.board import Board
from jig.board.map import SYSTEMS
from jig.queue.queue import TIME_LIMIT, in_a_run, measured, run_bounded, run_in_slot
from jig.reviews.checks import by_hand, owed_tests, tree_of
from jig.reviews.runs import (
    append_line, check_script, lines_of, newest_results, passed_at, recorded_run, results, runs_here)
from jig.reviews.touched import Handed, Ties, handed


class Due(NamedTuple):
    """What a `jig check` has to run, and what it leaves out."""
    run: Handed
    kept: dict[str, list[str]]    # the commit a kept pass was made at -> its tests
    helpers: list[str]


class Start(NamedTuple):
    """One command to start."""
    what: str           # as the messages name it
    line: str
    tests: list[str]    # what it is handed, by the names a record holds
    limit: int
    longer: str         # where the map takes a longer limit


def due(root: Path, ties: Ties, trunk: str, systems: list[str], again: bool, held: list[str] | None) -> Due:
    """What is due on the files here: the tests of SYSTEMS, or with none those of the parts the change
    here touches, less those whose pass counts. AGAIN: none left out. HELD is what a queued run's
    passed file says, which then answers alone: a complete check goes by what it started with."""
    tree = worktree_tree(root)
    if not tree:
        die("nothing started: git can't read the files here")
    if systems:
        if unknown := [n for n in systems if n not in ties.index]:
            die(f"{', '.join(unknown)}: no such system in {SYSTEMS}", 2)
        tests, helpers = list(dict.fromkeys(t for n in systems for t in ties.tests_in(n, tree))), []
    else:
        change = owed_tests(ties, tree_of(git("merge-base", trunk, "HEAD")), tree).change
        tests, helpers = change.tests, change.helpers
    if held is not None:
        return Due(handed(ties.data, [t for t in tests if t not in held]), {}, helpers)
    got = {} if again else newest_results(ties, runs_here(), tree, tests)
    kept: dict[str, list[str]] = {}
    for t in tests:
        if t in got and got[t][0]:
            kept.setdefault(passed_at(got[t][1], t)[:12], []).append(t)
    out = {t for ts in kept.values() for t in ts}
    return Due(handed(ties.data, [t for t in tests if t not in out]), kept, helpers)


def starts(plan: Handed) -> list[Start]:
    """The commands PLAN takes: each runner once, with all its files, then each system's own check."""
    out = [Start(f"`{r.run}`", r.run.replace("{files}", " ".join(map(shlex.quote, files))), files, r.timeout or TIME_LIMIT,
                 f"`timeout` in its `test_files` entry in {SYSTEMS}") for r, files in plan.files]
    return out + [Start(name, c.cmd, [name], c.timeout or TIME_LIMIT,
                        f"`timeout` in system `{c.system}`'s `check` in {SYSTEMS}: {{\"cmd\": …, \"timeout\": <seconds>}}")
                  for name, c in plan.checks]


def bounded(s: Start, _cmd: list[str], full: bool, begin, keep: Path) -> dict:
    """run_in_slot for S: in the slot this process holds already, and for no longer than its limit."""
    held = int(os.environ.get("JIG_QUEUE_WIDTH") or 1)
    env, ended = {**os.environ, **begin(held)}, []

    def run() -> int:
        ended.append(run_bounded(s.line, keep, s.limit, env))
        return ended[0].exit
    return {**measured(held, run), "stopped": ended[0].stopped, **({"timeout": s.limit} if ended[0].late else {})}


def run_one(root: Path, ties: Ties, s: Start, held: Path | None) -> tuple[dict, dict[str, bool]]:
    """Run S, and return how it ended and what it says of each test: passed, failed, or, left out,
    nothing. HELD: the passed file of the queued run this is part of, which takes its passes in place of
    a record of its own, since that run's record answers for them."""
    if not held:
        run = recorded_run(root, "part", ["bash", "-c", s.line], s.tests, lambda _tree: {},
                           lambda cmd, full, begin, keep: bounded(s, cmd, full, begin, keep))
        return run, results(ties, run)
    with tempfile.TemporaryDirectory() as tmp:
        passed = Path(tmp) / "passed"
        passed.touch()
        run = bounded(s, [], False, lambda _held: {"JIG_PASSED": str(passed)}, Path(tmp) / "out")
        named = lines_of(passed)
    said = dict.fromkeys(named or (s.tests if run["exit"] == 0 else []), True)
    for t in said:
        append_line(held, t)
    return run, said if run["exit"] == 0 else {**dict.fromkeys(s.tests, False), **said}


def run_due(root: Path, args) -> int:
    """`jig check --changed` and `--system`: run everything due, and fail when any of it did."""
    board = Board.load(root)
    ties, held = Ties(board.data), Path(os.environ["JIG_PASSED"]) if os.environ.get("JIG_PASSED") else None
    what = due(root, ties, board.trunk, args.system or [], args.again, lines_of(held) if held else None)
    todo = starts(what.run)
    if todo and not in_a_run():
        # Itself again, inside a slot: what is due is read once the run holds it, since the files may
        # change while it waits.
        again = [*(["--system", *args.system] if args.system else ["--changed"]), *(["--again"] if args.again else [])]
        return run_in_slot([sys.executable, str(Path(__file__).resolve()), "check", *again])["exit"]
    for commit, tests in what.kept.items():
        print(f"passed at {commit}, not run: {', '.join(tests)}")
    if what.helpers:
        print(f"not run: {', '.join(what.helpers)}, which no runner in `test_files` takes, though one takes others of the same entry")
    if what.run.rest:
        print(f"can't run {', '.join(what.run.rest)}: no runner in `test_files` takes "
              f"{'them' if len(what.run.rest) > 1 else 'it'} ({SYSTEMS}). By hand: {by_hand(what.run.rest)}")
    if not todo:
        print("nothing to run")
        return 0
    os.chdir(root)
    bad = 0
    for s in todo:
        print(f"running {s.what}" + (f" on {', '.join(s.tests)}" if s.tests != [s.what] else f": {s.line}"), flush=True)
        run, said = run_one(root, ties, s, held)
        failed = [t for t in s.tests if said.get(t) is False]
        if run.get("timeout"):
            print(f"{s.what} ran past its {s.limit}s and was ended, which counts as failed. If it needs longer, set {s.longer}")
        elif run["exit"]:
            print(f"{s.what} failed (exit {run['exit']})")
        if run["exit"]:
            bad += 1
            print(f"  no pass: {', '.join(failed)}")
        if unsaid := [t for t in s.tests if t not in said]:
            print(f"  not recorded as passed: {', '.join(unsaid)}: a change touched them while they ran, or the runner named "
                  "others in $JIG_PASSED and not them")
        if run["stopped"]:
            return run["exit"]
    print(f"{len(todo) - bad} of {len(todo)} passed" if bad else "passed")
    return 1 if bad else 0


def cmd_check(root: Path, args) -> int:
    """`jig check`: the tests a change touches, or some systems', by the commands the systems map names;
    alone, or with --full, the repo's check.sh at its two levels."""
    if args.changed or args.system:
        return run_due(root, args)
    if args.again and not args.full:
        die("--again goes with --changed, --system or --full: it leaves nothing out", 2)
    return check_script(root, args.full, args.again)
