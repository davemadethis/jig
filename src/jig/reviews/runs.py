"""The record of runs: what each run of the tests ran, and on which files."""
from __future__ import annotations

import json
import os
import shlex
import sys
import time
from datetime import date
from pathlib import Path

from jig.base.paths import CHECK, NO_CHECK, node_dir
from jig.base.git import die, exists_at, git, git_raw, matches, worktree_tree
from jig.base.files import python, read_text, script_cmd, write_text
from jig.board.board import Board
from jig.board.map import SYSTEMS, walk_systems
from jig.queue.queue import run_id, run_in_slot, run_section, show_queue, where_run
from jig.systems.owners import TOOL_EXT, code_endings, system_index
from jig.reviews.checkouts import here_scratch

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
    """The quick check's results, `<tree> TAB <exit code>` a line, the newest for a tree deciding:
    shared by every worktree, and read and written by the stop hook (plugin/scripts/check.sh)."""
    return node_dir() / "quick.log"


def append_line(path: Path, line: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")


def log_event(event: dict) -> None:
    append_line(runs_log(), json.dumps(event, ensure_ascii=False))


def save_quick(tree: str, after: str, rc: int) -> None:
    """Save the quick check's result on TREE. A pass counts only when the files are the same after
    it (AFTER): an edit made meanwhile may have been read by some of its steps and not by others."""
    if tree and (rc or after == tree):
        append_line(quick_log(), f"{tree}\t{rc}")


def jig_vars() -> dict[str, str]:
    """The JIG_ variables set here that are the repo's own."""
    return {k: v for k, v in sorted(os.environ.items())
            if k.startswith("JIG_") and not k.startswith("JIG_QUEUE_") and k not in OWN_VARS}


def read_runs() -> list[dict]:
    """Every recorded run, in the order they started, its end and its `jig checked` joined to it.
    A line cut short, by a machine that lost power, is no record."""
    runs: dict[str, dict] = {}
    log = runs_log()
    for line in (read_text(log, errors="replace").splitlines() if log.is_file() else []):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and isinstance(e.get("run"), str):
            runs.setdefault(e["run"], {}).update(e)
    return [r for r in runs.values() if "tests" in r]


def ended(run: dict) -> bool:
    return "exit" in run


def same_files(run: dict) -> bool:
    """Whether RUN's files were the same when it ended as when it started."""
    return bool(run["tree"]) and run.get("tree_after") == run["tree"]


def run_passed(run: dict) -> bool:
    """Whether RUN is a pass of what it ran: it ended, on the files it started on, with exit 0."""
    return ended(run) and run["exit"] == 0 and same_files(run)


def results(run: dict) -> dict[str, bool]:
    """What RUN says of each test: passed, failed, or, left out, nothing. A run that never ended
    says nothing here, and one whose files changed says only what failed."""
    if not ended(run):
        return {}
    passed = set(run["passed"])
    said = {t: True for t in passed} if same_files(run) else {}
    # With exit 0, a test the runner didn't name was left out by the runner, not failed by it.
    return said if run["exit"] == 0 else {**said, **{t: False for t in run["tests"] if t not in passed}}


def by_tree() -> dict[str, list[dict]]:
    """The recorded runs by the tree they ran on, those with the JIG_ variables set here."""
    here = jig_vars()
    out: dict[str, list[dict]] = {}
    for r in read_runs():
        if r["tree"] and r["vars"] == here:
            out.setdefault(r["tree"], []).append(r)
    return out


def newest_complete(runs: list[dict]) -> dict | None:
    """The newest complete check among RUNS, however it went."""
    return next((r for r in reversed(runs) if r["kind"] == "complete"), None)


def failed_tests(runs: list[dict]) -> list[str]:
    """The tests whose newest result in RUNS is a failure, from the newest complete check on: that
    run was one of every test, so what failed before it says nothing now, also of a test its
    runner didn't name."""
    whole = max((i for i, r in enumerate(runs) if r["kind"] == "complete"), default=0)
    last: dict[str, bool] = {}
    for r in runs[whole:]:
        last.update(results(r))
    return [t for t, ok in last.items() if not ok]


def tests_of(root: Path, data: dict, entries: list[str], files: list[str]) -> list[str]:
    """The tests ENTRIES of a system's `tests` name, each once. An entry that names files names
    those that are code: a page or a fixture is what a test reads, not a test. Any other entry is
    the test's own name, a section of a suite say."""
    out: list[str] = []
    for e in entries:
        hit = [f for f in files if matches(f, [e])]
        if hit or any(c in e for c in "*?"):
            out += [f for f in hit if f.endswith((*code_endings(data), *TOOL_EXT))]
        else:
            out.append(e)
    return list(dict.fromkeys(out))


def test_entries(system: dict) -> list[str]:
    return [t for t in (system.get("tests") if isinstance(system.get("tests"), list) else []) if isinstance(t, str)]


def repo_files(root: Path) -> list[str]:
    """The files git tracks or would add, by their paths from the root."""
    return [f for f in git_raw("ls-files", "-z", "--cached", "--others", "--exclude-standard",
                               cwd=str(root)).split("\0") if f]


def all_tests(root: Path, data: dict) -> list[str]:
    """Every test the map names: what a complete check runs, as far as jig can name it."""
    return tests_of(root, data, [t for _, e in walk_systems(data.get("systems")) for t in test_entries(e)],
                    repo_files(root))


def named_tests(root: Path, data: dict, names: list[str]) -> list[str]:
    """The tests of NAMES, each a system, a test file, or an entry in a system's `tests`."""
    systems, files = system_index(data), repo_files(root)
    entries = {t for e in systems.values() for t in test_entries(e)}
    out: list[str] = []
    for n in names:
        if n in systems:
            out += tests_of(root, data, test_entries(systems[n]), files)
        elif n in files or n in entries:
            out += tests_of(root, data, [n], files)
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


def recorded_run(root: Path, kind: str, cmd: list[str], tests: list[str]) -> int:
    """Run CMD through the queue and record it: a line as it starts and one as it ends, so a run
    killed half way is one with no end. CMD writes each test that passes to the file JIG_PASSED
    names, and each optional step it skips to the one JIG_SKIPPED names."""
    me = run_id()
    folder = kept_dir()
    folder.mkdir(parents=True, exist_ok=True)
    out, passed, skipped = (folder / f"{me}.{k}" for k in ("out", "passed", "skipped"))
    start: dict = {}

    def begin(held: int) -> dict:
        # Read once the run holds its slot: the files may change while it waits for one.
        if kind == "complete":
            refuse_changed(root)
        start.update(run=me, kind=kind, date=date.today().isoformat(), start=int(time.time()),
                     cmd=shlex.join(cmd), where=where_run(), commit=git("rev-parse", "HEAD"),
                     tree=worktree_tree(root), vars=jig_vars(), tests=tests, held=held)
        for f in (passed, skipped):
            write_text(f, "")
        log_event(start)
        return {"JIG_PASSED": str(passed), "JIG_SKIPPED": str(skipped)}

    ran = run_in_slot(cmd, full=kind == "complete", begin=begin, keep=out)
    lines = lambda f: list(dict.fromkeys(l.strip() for l in read_text(f, errors="replace").splitlines() if l.strip()))
    named = lines(passed)
    after = worktree_tree(root)
    log_event({"run": me, "end": int(time.time()), "exit": ran["exit"], "seconds": ran["seconds"], "used": ran["used"],
               "passed": named or (tests if ran["exit"] == 0 else []), "skipped": lines(skipped), "tree_after": after})
    if kind == "complete":
        # It ran the quick part first, so its pass is the quick check's too.
        if ran["exit"] == 0:
            save_quick(start["tree"], after, 0)
        elif tests and not named:
            print("jig can't tell which tests passed, since the test runner named none in $JIG_PASSED: "
                  "docs/queue.md in jig's own repo shows the few lines it takes", file=sys.stderr)
    return ran["exit"]


def refuse_changed(root: Path) -> None:
    """Refuse a complete check where a file is changed or untracked: its record would name files no
    commit holds."""
    left = [l[3:] for l in git_raw("-c", "core.quotePath=false", "status", "--porcelain", "--ignore-submodules=none",
                                   cwd=str(root)).splitlines() if l.strip()]
    if left:
        die(f"nothing started: {', '.join(left)} changed or untracked here, and a complete check runs on a "
            "commit's own files")


def complete_check(root: Path) -> int:
    """Run the repo's `check.sh --full` in a checkout made for it, and record it."""
    data = Board.load(root).data
    if not (root / CHECK).is_file():
        if exists_at(trunk := Board.load(root).trunk, CHECK):
            die(f"nothing started: there is no {CHECK} here, and {trunk} has one")
        print(NO_CHECK)
        return 0
    if not (here_scratch("check") or here_scratch("gate")):
        die("nothing started: the complete check is the checker's, in the checkout `jig checkout check` makes, "
            "or the one `jig gate <job>` prints. Here, run the quick check and the tests the change touches")
    refuse_changed(root)
    os.chdir(root)
    return recorded_run(root, "complete", [*script_cmd(f"./{CHECK}"), "--full"], all_tests(root, data))


def cmd_queue(root: Path, args) -> int:
    """Run a command holding one of the machine's slots and its tokens, and return its exit code;
    with --part, a run of the named tests, recorded; with --full, the complete check, recorded;
    with --token, one section of a run holding one token; with no command, the settings and every
    run."""
    cmd = args.command[1:] if args.command[:1] == ["--"] else args.command
    if sum(map(bool, (args.token, args.full, args.part))) > 1:
        die("--token, --full and --part each say what a run is: name one", 2)
    if args.token:
        if not cmd:
            die("usage: jig queue --token -- <command…>, inside a `jig queue` run", 2)
        return run_section(cmd)
    if args.full:
        if cmd:
            die(f"`jig queue --full` takes no command: it runs `./{CHECK} --full`", 2)
        return complete_check(root)
    if args.part:
        if not cmd:
            die("usage: jig queue --part <system or test>… -- <command…>", 2)
        tests = named_tests(root, Board.load(root).data, args.part)
        if not tests:
            die(f"nothing started: {', '.join(args.part)} name{'' if len(args.part) > 1 else 's'} no test in {SYSTEMS}")
        return recorded_run(root, "part", cmd, tests)
    if not cmd:
        return show_queue()
    if not quick_check(root, cmd):
        return run_in_slot(cmd)["exit"]
    tree: list[str] = []
    ran = run_in_slot(cmd, begin=lambda _held: tree.append(worktree_tree(root)) or {})
    save_quick(tree[0], worktree_tree(root), ran["exit"])
    return ran["exit"]
