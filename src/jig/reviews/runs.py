"""The record of runs: what each run of the tests ran, and on which files."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from typing import Callable, Iterable

from jig.base.paths import CHECK, NO_CHECK, node_dir
from jig.base.git import die, exists_at, git, git_raw, worktree_tree
from jig.base.files import read_text, script_cmd, write_text
from jig.board.board import Board
from jig.board.map import SYSTEMS, system_checks
from jig.queue.queue import in_a_run, run_here, run_id, run_in_slot, run_section, show_queue, where_run
from jig.systems.owners import system_index
from jig.reviews.checkouts import here_scratch
from jig.reviews.touched import Ties, test_entries, tests_of

# Set or read by jig itself, so they say nothing about what a test saw. Any other JIG_ variable
# is the repo's own switch for its check, and a pass under one value isn't one under another.
OWN_VARS = ("JIG_SKIPPED", "JIG_PASSED", "JIG_PYTHON", "JIG_PATHS", "JIG_CONFIG")


def runs_log() -> Path:
    """Every recorded run, one JSON object a line, appended and never rewritten: a line when a run
    starts, one when it ends, one when `jig checked` records it. In the git dir every worktree
    shares, so a run in a gate's checkout is read from trunk's."""
    return node_dir() / "checks.log"


def kept_dir() -> Path:
    """Where each run's output and passed file stay, named by the run, so none is overwritten."""
    return node_dir() / "checks"


def quick_log() -> Path:
    """The quick check's results, `<tree> TAB <exit code> TAB <steps skipped>` a line, the newest for
    a tree deciding: shared by every worktree, and read and written by the stop hook
    (plugin/scripts/check.sh)."""
    return node_dir() / "quick.log"


def append_line(path: Path, line: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")


def log_event(event: dict) -> None:
    append_line(runs_log(), json.dumps(event, ensure_ascii=False))


def save_quick(tree: str, after: str, rc: int, skipped: list[str]) -> None:
    """Save the quick check's result on TREE. A pass counts only when the files are the same after
    it (AFTER): an edit made meanwhile may have been read by some of its steps and not by others."""
    if tree and (rc or after == tree):
        append_line(quick_log(), f"{tree}\t{rc}\t{'; '.join(skipped)}")


def quick_result(tree: str) -> tuple[bool, str] | None:
    """The newest result of the quick check on TREE: whether it passed, and the steps it skipped."""
    log = quick_log()
    for line in reversed(read_text(log, errors="replace").splitlines() if log.is_file() else []):
        at, rc, skipped = (line.split("\t") + ["", ""])[:3]
        if tree and at == tree:
            return rc == "0", skipped
    return None


def jig_vars() -> dict[str, str]:
    """The JIG_ variables set here that are the repo's own."""
    return {k: v for k, v in sorted(os.environ.items())
            if k.startswith("JIG_") and not k.startswith("JIG_QUEUE_") and k not in OWN_VARS}


def read_runs() -> list[dict]:
    """Every recorded run, in the order they started, its end and its `jig checked` joined to it.
    A line cut short, by a machine that lost power, is no record. A run with no end says what its
    kept files hold so far, so every run has the same fields but for how it ended."""
    runs: dict[str, dict] = {}
    log = runs_log()
    for line in (read_text(log, errors="replace").splitlines() if log.is_file() else []):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and isinstance(e.get("run"), str):
            runs.setdefault(e["run"], {}).update(e)
    out = [r for r in runs.values() if "tests" in r]
    for r in out:
        if not ended(r):
            r["written"], r["skipped"] = (lines_of(kept_dir() / f"{r['run']}.{k}") for k in ("passed", "skipped"))
    return out


def ended(run: dict) -> bool:
    return "exit" in run


def same_files(run: dict) -> bool:
    """Whether RUN's files were the same when it ended as when it started."""
    return bool(run["tree"]) and run.get("tree_after") == run["tree"]


def run_passed(run: dict) -> bool:
    """Whether RUN is a pass of what it ran: it ended, on the files it started on, with exit 0."""
    return ended(run) and run["exit"] == 0 and same_files(run)


def lines_of(path: Path) -> list[str]:
    return list(dict.fromkeys(l.strip() for l in (read_text(path, errors="replace").splitlines() if path.is_file() else [])
                              if l.strip()))


def held_at_end(run: dict) -> list[str]:
    """The tests RUN's passed file held at its end: what it started with, and what the runner wrote. A
    run with no end is read only when it is a complete check, whose checkout nothing else edits."""
    if ended(run):
        return run["passed"] if run["written"] else []
    return lines_of(kept_dir() / f"{run['run']}.passed") if run["kind"] == "complete" else []


def results(ties: Ties, run: dict) -> dict[str, bool]:
    """What RUN says of each test: passed, failed, or, left out, nothing. A test that a change made
    during the run touches didn't pass."""
    if not ended(run):
        return {t: True for t in held_at_end(run)}
    moved = set() if same_files(run) else ties.touched(run["tree"], run.get("tree_after") or "")
    said = {t: True for t in run["passed"] if moved is not None and t not in moved}
    # With exit 0, a test the runner didn't name was left out by the runner, not failed by it.
    return said if run["exit"] == 0 else {**said, **{t: False for t in run["tests"] if t not in run["passed"]}}


def runs_here() -> list[dict]:
    """The recorded runs with the JIG_ variables set here, oldest first."""
    here = jig_vars()
    return [r for r in read_runs() if r["vars"] == here]


def newest_complete(ties: Ties, runs: list[dict], tree: str) -> dict | None:
    """The newest complete check among RUNS on TREE's files, however it went."""
    return next((r for r in reversed(runs) if r["kind"] == "complete" and ties.same(r["tree"], tree)), None)


def failed_since(ties: Ties, run: dict, runs: list[dict]) -> list[str] | None:
    """The tests that failed on the complete check RUN's files and haven't passed there since, or None
    when a newer complete check on those files answers for them instead."""
    last = results(ties, run)
    for r in runs[runs.index(run) + 1:]:
        # Comparing files costs a git call, and with no failure to clear, a passing part says nothing.
        if r["kind"] != "complete" and r.get("exit") == 0 and all(last.values()) or not ties.same(run["tree"], r["tree"]):
            continue
        if r["kind"] == "complete":
            return None
        last.update(results(ties, r))
    return [t for t, ok in last.items() if not ok]


def check_counts(ties: Ties, run: dict, runs: list[dict]) -> bool:
    """Whether the complete check RUN counts for its files: it passed, and no test's newest run on
    them, paths that spend no check aside, is a failure."""
    return run_passed(run) and failed_since(ties, run, runs) == []


def newest_results(ties: Ties, runs: list[dict], tree: str, tests: Iterable[str]) -> dict[str, tuple[bool, dict]]:
    """For each of TESTS that has one, the result that counts on TREE: its newest run whose files
    differ from TREE's in nothing that touches it. A pass whose files git has cleaned away can't be
    compared, so it counts for nothing; a failure there still ends the passes before it."""
    left, out = set(tests), {}
    for r in reversed(runs):
        if not left:
            break
        said = {t: ok for t, ok in results(ties, r).items() if t in left}
        moved = ties.touched(r["tree"], tree) if said else set()
        for t, ok in said.items():
            if ok if moved is None else t in moved:
                continue
            out[t] = (ok, r)
            left.discard(t)
    return out


def passed_at(run: dict, test: str) -> str:
    """The commit TEST ran and passed at, for RUN's pass of it: a run may have carried it."""
    return run["carried"].get(test, run["commit"])


def part_start(ties: Ties, tree: str, tests: list[str]) -> dict[str, str]:
    """What a run of TESTS on TREE starts its passed file with, each with the commit it passed at: those
    whose pass counts, written to such a file by a runner. One that never writes gets an empty file."""
    kept = newest_results(ties, runs_here(), tree, tests)
    return {t: passed_at(kept[t][1], t) for t in tests if t in kept and kept[t][0] and kept[t][1]["written"]}


def complete_start(ties: Ties, tree: str, trunk: str) -> dict[str, str]:
    """What a complete check of TREE starts its passed file with: nothing, unless trunk's last one
    doesn't count. Then it is the tests that check's own file held at its end that still count,
    and each test whose newest run since, on TREE's own files, is a pass in a run that skipped no
    step. No other pass is carried: a job's worktree may lack the break, or hold a fix trunk hasn't."""
    runs = runs_here()
    last = next((r for r in reversed(runs) if r["kind"] == "complete" and subprocess.run(
        ["git", "merge-base", "--is-ancestor", r["commit"], trunk], capture_output=True).returncode == 0), None)
    if not last or check_counts(ties, last, runs):
        return {}
    ties = Ties(ties.data, held_at_end(last))
    kept = {t: r for t, (ok, r) in newest_results(ties, runs, tree, held_at_end(last)).items() if ok}
    since: dict[str, tuple[bool, dict]] = {}
    for r in runs[runs.index(last) + 1:]:
        if ties.same(r["tree"], tree):
            since.update({t: (ok, r) for t, ok in results(ties, r).items()})
    kept |= {t: r for t, (ok, r) in since.items() if ok and r["written"] and not r["skipped"]}
    known = {*ties.files(tree), *ties.tests(tree)}
    return {t: passed_at(r, t) for t, r in kept.items() if t in known}


def repo_files(root: Path) -> list[str]:
    """The files git tracks or would add, by their paths from the root."""
    return [f for f in git_raw("ls-files", "-z", "--cached", "--others", "--exclude-standard",
                               cwd=str(root)).split("\0") if f]


def named_tests(root: Path, data: dict, names: list[str]) -> list[str]:
    """The tests of NAMES, each a test file, an entry in a system's `tests`, a system, or a system's own
    `check` by its recorded name, which a system's name alone leaves out. A name that is
    both an entry and a system is the entry, so what a gate prints reads back as itself."""
    systems, files = system_index(data), repo_files(root)
    entries = {t for e in systems.values() for t in test_entries(e)}
    checks = system_checks(data)
    out: list[str] = []
    for n in names:
        if n in checks:
            out.append(n)
        elif n in files or n in entries:
            out += tests_of(data, [n], files)
        elif n in systems:
            out += tests_of(data, test_entries(systems[n]), files)
        else:
            die(f"{n} is no system, no file here and no entry in a system's `tests` ({SYSTEMS})", 2)
    return list(dict.fromkeys(out))


def quick_check(root: Path, cmd: list[str]) -> bool:
    """Whether CMD is the repo's quick check: its check.sh, alone or through a shell, with no
    argument."""
    script = cmd[-1]
    if len(cmd) > 2 or len(cmd) == 2 and Path(cmd[0]).name not in ("bash", "bash.exe", "sh"):
        return False
    return Path(script).name == Path(CHECK).name and Path(script).resolve() == (root / CHECK).resolve()


def recorded_run(root: Path, kind: str, cmd: list[str], tests: list[str],
                 start_with: Callable[[str], dict[str, str]], run: Callable[..., dict] = run_in_slot) -> dict:
    """Run CMD through the queue and record it, and return the record: a line as it starts and one as it ends, so a run
    killed half way is one with no end. CMD leaves out each test the file JIG_PASSED names holds,
    which starts with what START_WITH gives for the tree, and adds each that passes. It writes each
    optional step it skips to the one JIG_SKIPPED names."""
    me = run_id()
    folder = kept_dir()
    folder.mkdir(parents=True, exist_ok=True)
    out, passed, skipped = (folder / f"{me}.{k}" for k in ("out", "passed", "skipped"))
    start: dict = {}

    def begin(held: int) -> dict:
        # Read once the run holds its slot: the files may change while it waits for one.
        if kind == "complete":
            refuse_changed(root)
        tree = worktree_tree(root)
        carried = start_with(tree) if tree else {}
        start.update(run=me, kind=kind, date=date.today().isoformat(), start=int(time.time()),
                     cmd=shlex.join(cmd), where=where_run(), commit=git("rev-parse", "HEAD"),
                     tree=tree, vars=jig_vars(), tests=tests, carried=carried, held=held)
        write_text(passed, "".join(f"{t}\n" for t in carried))
        write_text(skipped, "")
        log_event(start)
        return {"JIG_PASSED": str(passed), "JIG_SKIPPED": str(skipped)}

    ran = run(cmd, full=kind == "complete", begin=begin, keep=out)
    # What the file held at the start stays passed, whatever the runner did to it.
    named, left_out = list(dict.fromkeys([*start["carried"], *lines_of(passed)])), lines_of(skipped)
    after = worktree_tree(root)
    # A bounded run past its time limit says so, with the limit.
    end = {"run": me, "end": int(time.time()), **{k: ran[k] for k in ("exit", "seconds", "used", "timeout") if k in ran},
           "passed": named or (tests if ran["exit"] == 0 else []), "written": bool(named), "skipped": left_out,
           "tree_after": after}
    log_event(end)
    if kind == "complete":
        # It ran the quick part first, so its pass is the quick check's too.
        if ran["exit"] == 0:
            save_quick(start["tree"], after, 0, left_out)
        elif tests and not named:
            print("jig can't tell which tests passed, since the test runner named none in $JIG_PASSED: "
                  "docs/queue.md in jig's own repo shows the few lines it takes", file=sys.stderr)
    return {**start, **end, "stopped": ran.get("stopped", False)}


def quick_run(root: Path, cmd: list[str], run: Callable[..., dict]) -> int:
    """Run CMD, the repo's quick check, by RUN, and save its result for the files it ran on."""
    tree, left_out = [], kept_dir() / f"{run_id()}.skipped"

    def begin(_held: int) -> dict:
        tree.append(worktree_tree(root))
        left_out.parent.mkdir(parents=True, exist_ok=True)
        write_text(left_out, "")
        return {"JIG_SKIPPED": str(left_out)}

    ran = run(cmd, begin=begin)
    save_quick(tree[0], worktree_tree(root), ran["exit"], lines_of(left_out))
    left_out.unlink(missing_ok=True)
    return ran["exit"]


def check_script(root: Path, full: bool, again: bool) -> int:
    """`jig check` and `jig check --full`: the repo's check.sh at its two levels, as `jig queue` runs and
    saves them. Inside a queued run it takes no second slot."""
    run = run_here if in_a_run() else run_in_slot
    if full:
        return complete_check(root, again, run)
    if not (root / CHECK).is_file():
        print(NO_CHECK)
        return 0
    os.chdir(root)
    return quick_run(root, script_cmd(f"./{CHECK}"), run)


def refuse_changed(root: Path) -> None:
    """Refuse a complete check where a file is changed or untracked: its record would name files no
    commit holds."""
    left = [l[3:] for l in git_raw("-c", "core.quotePath=false", "status", "--porcelain", "--ignore-submodules=none",
                                   cwd=str(root)).splitlines() if l.strip()]
    if left:
        die(f"nothing started: {', '.join(left)} changed or untracked here, and a complete check runs on a "
            "commit's own files")


def complete_check(root: Path, again: bool, run: Callable[..., dict] = run_in_slot) -> int:
    """Run the repo's `check.sh --full` in trunk's check checkout, and record it. AGAIN: with nothing
    carried, for a release whose check failed."""
    board = Board.load(root)
    if not (root / CHECK).is_file():
        if exists_at(board.trunk, CHECK):
            die(f"nothing started: there is no {CHECK} here, and {board.trunk} has one")
        print(NO_CHECK)
        return 0
    if not here_scratch("check"):
        die("nothing started: the complete check is the checker's, in the checkout `jig checkout check` makes. "
            "Here, run the quick check and the tests `jig next` names")
    refuse_changed(root)
    os.chdir(root)
    ties = Ties(board.data)
    return recorded_run(root, "complete", [*script_cmd(f"./{CHECK}"), "--full"], ties.tests(worktree_tree(root)),
                        lambda tree: {} if again else complete_start(ties, tree, board.trunk), run)["exit"]


def cmd_queue(root: Path, args) -> int:
    """Run a command holding one of the machine's slots and its tokens, and return its exit code;
    with --part, a run of the named tests, recorded; with --full, the complete check, recorded;
    with --token, one section of a run holding one token; with no command, the settings and every
    run."""
    cmd = args.command[1:] if args.command[:1] == ["--"] else args.command
    if sum(map(bool, (args.token, args.full, args.part))) > 1:
        die("--token, --full and --part each say what a run is: name one", 2)
    if args.again and not args.full:
        die("--again goes with --full: it runs the complete check with nothing carried over", 2)
    if args.token:
        if not cmd:
            die("usage: jig queue --token -- <command…>, inside a `jig queue` run", 2)
        return run_section(cmd)
    if args.full:
        if cmd:
            die(f"`jig queue --full` takes no command: it runs `./{CHECK} --full`", 2)
        return complete_check(root, args.again)
    if args.part:
        if not cmd:
            die("usage: jig queue --part <system or test>… -- <command…>", 2)
        ties = Ties(Board.load(root).data)
        tests = named_tests(root, ties.data, args.part)
        if not tests:
            die(f"nothing started: {', '.join(args.part)} name{'' if len(args.part) > 1 else 's'} no test in {SYSTEMS}")
        return recorded_run(root, "part", cmd, tests, lambda tree: part_start(ties, tree, tests))["exit"]
    if not cmd:
        return show_queue()
    if not quick_check(root, cmd):
        return run_in_slot(cmd)["exit"]
    return quick_run(root, cmd, run_in_slot)
