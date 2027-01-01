"""What the recorded runs settle: what a gate, trunk and a release each still owe."""
from __future__ import annotations

import os
import re
import shlex
import subprocess
import time
from datetime import date
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import CHECK, DIR, NO_CHECK
from jig.base.git import TAG_PATTERN, die, exists_at, git, git_raw, latest_tag, main_root
from jig.base.files import python, shell_word
from jig.board.board import Board, docs_only
from jig.board.map import SYSTEMS
from jig.queue.queue import run_id
from jig.reviews.checkouts import end_scratch, gate_holds, gate_scratch, here_scratch
from jig.reviews.sync import changed_since
from jig.reviews.touched import Change, Ties, handed, spends_no_check
from jig.reviews.runs import (
    check_counts, ended, failed_since, jig_vars, kept_dir, log_event, newest_complete, newest_results, passed_at,
    quick_result, run_passed, runs_here)

# The quick check, as every step that asks for it prints it.
QUICK = f"{python()} {DIR}/jig.py queue -- {CHECK}"


class Owed(NamedTuple):
    """The tests of what a change changed, by what the record says of each on its files."""
    change: Change
    run: list[str]            # no pass that counts: the ones to run
    failed: list[str]         # of those, the ones whose newest run that counts failed
    kept: dict[str, dict]     # the rest, each with the run it passed in


def tree_of(commit: str) -> str:
    return git("rev-parse", "-q", "--verify", f"{commit}^{{tree}}")


def check_due(board: Board, name: str) -> bool:
    """Whether job NAME's gate has checks to run: trunk's, or the first one, which the job adds.
    One the job only started with is gone once it takes in the trunk that removed it."""
    branch = board.branch(name)
    return bool(exists_at(board.trunk, CHECK) or exists_at(branch, CHECK)
                and not exists_at(git("merge-base", board.trunk, branch), CHECK))


def check_removed(trunk: str, name: str, rev: str) -> str:
    """Why REV, job NAME's, can't be gated: it deletes the check TRUNK has, which would skip every check.
    A repo with nothing to check has none on trunk, so the owner's removal is made there."""
    if not exists_at(trunk, CHECK) or not git("diff", "--name-only", "--no-renames", "--diff-filter=D",
                                       f"{trunk}...{rev}", "--", f":(top){CHECK}"):
        return ""
    return (f"job {name} removes {CHECK}, which {trunk} has, so its checks can't run: put it back. "
            f"If the repo is to have no check, the owner decides: remove it on {trunk}, then `jig sync` in the job")


def unchecked_since(commit: str, branch: str, board: Board) -> list[str]:
    """What a job did after the commit its gate took that could break a test: a change only in paths
    that spend no check leaves the gate standing. In a docs-only repo the pages are the product, which
    no test guards but its review does, so there every change counts."""
    since = changed_since(commit, branch, board)
    return since if docs_only(board.data) else [f for f in since if not spends_no_check(board.data, f)]


def owed_tests(ties: Ties, old: str, new: str) -> Owed:
    """The one list `jig next` and `jig gate` name: the tests of the parts the change from OLD to NEW
    changed, less those with a pass that counts on NEW's files."""
    change = ties.change(old, new) or Change([], set(), [], [], [], [], [], [])
    got = newest_results(ties, runs_here(), new, change.tests)
    kept = {t: got[t][1] for t in change.tests if t in got and got[t][0]}
    return Owed(change, [t for t in change.tests if t not in kept], [t for t in change.tests if t in got and not got[t][0]], kept)


def named(what: list[str], most: int = 8) -> str:
    return ", ".join(what[:most]) + (f" and {len(what) - most} more" if len(what) > most else "")


def owed_lines(owed: Owed) -> list[str]:
    """OWED in words: the tests to run, and those that passed already."""
    change, out = owed.change, []
    if change.systems or change.tests:
        out.append("tests: " + (", ".join(owed.run) or ("none left to run" if change.tests else "none listed"))
                   + f" (changed: {', '.join(change.systems) or 'files in no system'})")
    if owed.failed:
        out.append(f"failed when last run: {', '.join(owed.failed)}")
    if owed.kept:
        at: dict[str, list[str]] = {}
        for t, r in owed.kept.items():
            at.setdefault(passed_at(r, t)[:12], []).append(t)
        out.append("passed already, and nothing since touches them: "
                   + "; ".join(f"{', '.join(ts)} (at {c})" for c, ts in at.items()))
    if change.helpers:
        out.append(f"not run: {', '.join(change.helpers)}, which no runner in `test_files` takes, though one takes others of the "
                   "same entry")
    if change.bare:
        out.append(f"no tests listed for {', '.join(change.bare)}: list them in {SYSTEMS}")
    return out


def users_line(change: Change, trunk: str) -> str:
    """The systems that depend on what CHANGE changed, whose tests no gate runs, or ""."""
    return (f"left to the complete check on {trunk}, since they only depend on what changed: {', '.join(change.users)}"
            if change.users else "")


def left_line(change: Change) -> str:
    """What CHANGE leaves with no test for a gate to run, or "": the next complete check covers it."""
    more = len(change.loose) - 5
    left = [*(f"{n} (no tests listed)" for n in change.bare), *(f"{f} (in no system, and no test imports it)" for f in change.loose[:5]),
            *([f"{more} more such file{'s' if more > 1 else ''}"] if more > 0 else []),
            *(f"{n} (a subsystem; only its system's own code changed)" for n in change.subs)]
    return f"left to the next complete check that starts empty, or the release: {'; '.join(left)}" if left else ""


def owner_word(commit: str) -> dict | None:
    """The newest record of the owner accepting a partial check at COMMIT."""
    return next((r for r in reversed(runs_here()) if r["kind"] == "owner" and r["commit"] == commit), None)


def gate_owed(board: Board, where: Path) -> Owed:
    """What the gate checkout at WHERE owes: the job's change there is what it holds beyond the trunk
    merged into it."""
    head = git("rev-parse", "HEAD", cwd=str(where))
    return owed_tests(Ties(board.data), tree_of(git("merge-base", board.trunk, head)), tree_of(head))


def gate_commands(data: dict, scratch: str, quick: bool, tests: list[str]) -> list[str]:
    """What is still to run in the gate checkout SCRATCH, as commands: TESTS through `jig check` where the
    map DATA says what runs them, the others by hand. A subshell each: a shell left
    inside the checkout would sit in a deleted folder once it's removed."""
    inside = lambda cmd: f"(cd {shell_word(scratch)} && {cmd})"
    plan = handed(data, tests)
    return ([inside(QUICK)] if quick else []) + (
        [inside(f"{python()} {DIR}/jig.py check --changed")] if plan.files or plan.checks else []) + (
        [inside(by_hand(plan.rest))] if plan.rest else [])


def by_hand(tests: list[str]) -> str:
    """The command for TESTS that no runner in the map takes."""
    return (f"{python()} {DIR}/jig.py queue --part {' '.join(map(shell_word, tests))} -- "
            "<this repo's command for these tests, in AGENTS.md>")


def gate_waits(board: Board, name: str, where: Path) -> tuple[str, list[str]]:
    """What job NAME's gate checkout at WHERE still waits for, or "", and what it passed without: a step
    skipped, or a test the owner accepted."""
    head = git("rev-parse", "HEAD", cwd=str(where))
    quick, owed, word = quick_result(tree_of(head)), gate_owed(board, where), owner_word(head)
    said = [f"the quick check skipped {quick[1]}"] if quick and quick[1] else []
    said += dict.fromkeys(f"the run of {passed_at(r, t)[:12]} skipped {'; '.join(r['skipped'])}"
                          for t, r in owed.kept.items() if r["skipped"])
    if word and owed.run:
        never = [t for t in owed.run if t not in owed.failed]
        said.append(f"on the owner's word (\"{word['owner']}\"), the check on {board.trunk} owes "
                    + "; ".join(([f"{', '.join(never)}, not run"] if never else [])
                                + ([f"{', '.join(owed.failed)}, which failed"] if owed.failed else [])))
    tests = [] if word else owed.run
    why = [] if quick and quick[0] else ["the quick check " + ("failed" if quick else "hasn't run")]
    if tests:
        why.append(f"{len(tests)} of the {len(owed.change.tests)} tests the job touches {'has' if len(tests) == 1 else 'have'} "
                   f"no pass: {named(tests)}" + (f" ({', '.join(owed.failed)} failed)" if owed.failed else ""))
    if not why:
        return "", said
    return (f"{' and '.join(why)} in {gate_scratch(name)}: "
            + " and ".join(f"`{c}`" for c in gate_commands(board.data, gate_scratch(name), not (quick and quick[0]), tests)), said)


def last_checked_on(ties: Ties, rev: str) -> str | None:
    """The newest commit on REV's first-parent line that a complete check counts for."""
    runs = runs_here()
    have = {r["tree"]: r for r in runs if r["kind"] == "complete" and r.get("checked") and run_passed(r)}
    # `--` on every call naming trunk: a branch named like a folder (firmware's main/) is
    # otherwise ambiguous to git, which fails, and git() reads that as nothing found.
    for line in (git("-c", "log.showSignature=false", "log", "--first-parent", "--format=%H %T", rev, "--").splitlines()
                 if have else []):
        commit, tree = line.split()
        if tree in have and check_counts(ties, have[tree], runs):
            return commit
    return None


def owed_merges(ties: Ties, trunk: str) -> list[tuple[str, str]]:
    """The first-parent merges on TRUNK since its last complete check that could have broken a test,
    oldest first, as (commit, subject). With none recorded, since the last release, which needed one."""
    since = last_checked_on(ties, trunk) or latest_tag([t for t in git("tag", "--list", "--merged", trunk).splitlines()
                                                        if re.fullmatch(TAG_PATTERN, t)])
    out = []
    for part in git_raw("-c", "core.quotePath=false", "-c", "log.showSignature=false", "log", "--first-parent", "-m", "--merges",
                        "--reverse", "--no-renames", "--name-only", "--format=%x00%H%x09%s",
                        f"{since}..{trunk}" if since else trunk, "--").split("\0")[1:]:
        head, *files = part.splitlines()
        if any(f and not spends_no_check(ties.data, f) for f in files):
            out.append(tuple(head.split("\t", 1)))
    return out


def trunk_step(board: Board) -> tuple[str, str] | None:
    """(step, why) for the check TRUNK is owed, or None: every merge since its last complete check
    shares the one run."""
    trunk = board.trunk
    if not exists_at(trunk, CHECK):
        return None
    ties = Ties(board.data)
    if not (merges := owed_merges(ties, trunk)):
        return None
    covers = f"{len(merges)} merge{'s' if len(merges) > 1 else ''}"
    runs, tip = runs_here(), tree_of(trunk)
    last = newest_complete(ties, runs, tip)
    if last and ended(last) and last["exit"]:
        return "trace", (f"Batch; the complete check of {last['commit'][:12]} failed: `jig checked --trace` finds which of "
                         f"{covers} broke it, then a job fixes it")
    return "check", f"Batch; one complete check on {trunk} covers {covers}: `jig checkout check`" + (
        f"; the one of {last['commit'][:12]} is running, or was stopped" if last and not ended(last) else "")


def release_waits(board: Board) -> str:
    """Why a release still owes a run of everything, or "": the newest complete check on the files of
    trunk's tip, paths that spend no check aside, must have passed, carried no test and skipped no step."""
    trunk, runs, ties = board.trunk, runs_here(), Ties(board.data)
    tip = tree_of(trunk)
    last = newest_complete(ties, runs, tip)
    run = "`jig checkout check` makes the checkout to run it in, with `jig queue --full{}`, then `jig checked`"
    if not last or not ended(last) or not last.get("checked"):
        return f"no complete check is recorded on the files of {trunk}'s tip: {run.format('')}"
    at = f"the complete check of {last['commit'][:12]}"
    if not run_passed(last):
        return f"{at} is no pass: fix it, then {run.format(' --again')}"
    if bad := failed_since(ties, last, runs):
        return f"{named(bad)} failed on the files of {at} since: fix it, then {run.format(' --again')}"
    if last["carried"]:
        return (f"{at} carried {len(last['carried'])} test{'s' if len(last['carried']) > 1 else ''} over, and a release "
                f"needs a run of everything: {run.format(' --again')}")
    if last["skipped"]:
        return f"{at} skipped {'; '.join(last['skipped'])}: install the tool, then {run.format(' --again')}"
    return ""


def gate_job(root: Path) -> None:
    """Refuse a check recorded in a job's gate checkout that doesn't hold the commit the job's
    newest note names: `jig mark gated` and `jig merge` would read it as covering that note."""
    here = Path(git("rev-parse", "--show-toplevel") or ".").resolve()
    board = Board.load(root)
    for name in board.jobs:
        if here == (main_root() / gate_scratch(name)).resolve():
            stale = gate_holds(board, name, here)
            if stale:
                die(f"nothing recorded: {stale}, and run what it prints in the new checkout")
            return


def accept(root: Path, head: str, words: str) -> int:
    """Record the owner accepting a partial check at HEAD, in their words."""
    if not words.strip():
        die('nothing recorded: `jig checked --owner "<the owner\'s words>"`', 2)
    log_event({"run": run_id(), "kind": "owner", "date": date.today().isoformat(), "start": int(time.time()), "commit": head,
               "tree": tree_of(head), "vars": jig_vars(), "tests": [], "carried": {}, "owner": words.strip()})
    print(f"checked {head[:12]}: partial, on the owner's word. A release still needs a complete one")
    if here_scratch("gate"):
        for line in owed_lines(gate_owed(Board.load(root, working_tree=True), root)):
            print(f"  {line}")
    elif co := here_scratch("check"):
        end_scratch(co[0], f"checked {head[:12]}")
    return 0


def cmd_checked(root: Path, args) -> int:
    """Record the newest run on HEAD's files, as `jig queue` saved it, a complete check before a run of
    named tests, and say how it went; with --owner, the owner accepting a partial check; with
    --trace, how to find the merge that broke trunk since its last complete one. It never runs a
    check, and takes no one's word for one."""
    if args.trace is not None:
        trunk = Board.load(root).trunk
        # A checker runs outside the trunk checkout, in a detached checkout of its tip.
        # The hubnode may merge again while a batch's check runs, so any commit of trunk's will do.
        on_trunk = git("branch", "--show-current") == trunk or (
            not git("branch", "--show-current")
            and subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", trunk]).returncode == 0)
        if not on_trunk:
            die(f"--trace reads {trunk}'s history: run it on {trunk}, or in a detached checkout "
                f"of a commit of {trunk}'s")
        good = last_checked_on(Ties(Board.load(root).data), "HEAD")
        rng = f"{good}..HEAD" if good else "HEAD"
        merges = git("log", "--first-parent", "--merges", "--reverse", "--format=%h %s", rng).splitlines()
        print(f"merges since the last complete check ({good[:12] if good else 'none recorded'}), oldest first:")
        for m in merges or ["(none)"]:
            print(f"  {m}")
        if not good:
            print(f"no complete check is recorded on {trunk}: bisect needs a known good commit")
            return 1
        # Through sh -c, so a command with `&&` or `cd` is run whole at each step.
        cmd = f"sh -c {shlex.quote(args.trace)}" if args.trace else "<the failing command>"
        # --first-parent steps over merges only, so each step costs one run of one command.
        print("\nFind the merge that broke it, running only the failing command at each step:")
        print(f"  git bisect start --first-parent HEAD {good}")
        print(f"  git bisect run {cmd}")
        print("  git bisect reset")
        return 0
    head = git("rev-parse", "HEAD")
    if not head:
        die("no commit to record")
    if not (root / CHECK).is_file():
        if exists_at(trunk := Board.load(root).trunk, CHECK):
            die(f"nothing recorded: there is no {CHECK} here, and {trunk} has one")
        print(f"{NO_CHECK}, so nothing is recorded")
        return 0
    gate_job(root)
    if args.owner is not None:
        return accept(root, head, args.owner)
    runs = [r for r in runs_here() if r["kind"] != "owner"]
    here = [r for r in runs if r["tree"] == tree_of(head)]
    r = next((r for r in reversed(here) if r["kind"] == "complete"), here[-1] if here else None)
    if not r:
        die(f"nothing recorded: no run of the tests is on record for the files of {head[:12]}. `jig queue --full` runs the "
            "complete check, in the checkout `jig checkout check` makes, and `jig queue --part` the tests it names")
    whole = r["kind"] == "complete"
    what = "complete check" if whole else f"run of {named(r['tests'])}"
    if not ended(r):
        die(f"nothing recorded: the {what} of {head[:12]} is still running, or was stopped before its end")
    log_event({"run": r["run"], "checked": head})
    where = shown_output(r)
    if not run_passed(r):
        why = f"timed out after {r['timeout']}s" if r.get("timeout") else f"failed (exit {r['exit']})" if r["exit"] else "no pass, since a file changed while it ran"
        print(f"checked {head[:12]}: {why}, {cost(r)}. Its output: {where}")
        return 1
    if whole and (bad := failed_since(Ties(Board.load(root).data), r, runs)):
        print(f"checked {head[:12]}: no pass, since {', '.join(bad)} failed on the same files after it. Its output: {where}")
        return 1
    print(f"checked {head[:12]}: passed, {cost(r)}{'' if whole else f', the {what}'}{extras(r)}")
    # A check's checkout is spent once its run is recorded; a gate's waits for `jig mark gated`.
    if whole and (co := here_scratch("check")):
        end_scratch(co[0], f"checked {head[:12]}")
    return 0


def extras(run: dict) -> str:
    """What RUN left out: the steps it skipped, and the tests it carried with the commits they passed at."""
    at = list(dict.fromkeys(c[:12] for c in run["carried"].values()))
    return (f". Skipped: {'; '.join(run['skipped'])}" if run["skipped"] else "") + (
        f". Carried over from {named(at)}: {named(list(run['carried']))}" if at else "")


def cost(run: dict) -> str:
    """What RUN took: its seconds, and the cores it held and used where the system says."""
    return f"{run['seconds']}s" + (f", held {run['held']} cores, used {run['used']} on average"
                                   if run["used"] is not None else "")


def shown_output(run: dict) -> str:
    """The path of RUN's kept output, from the primary checkout."""
    return Path(os.path.relpath(kept_dir() / f"{run['run']}.out", main_root())).as_posix()


def check_lines(board: Board) -> list[str]:
    """`jig status`'s lines on trunk's check: the newest one recorded, when it is partial or doesn't
    count, and the last complete one that does, which is what one costs here."""
    runs, ties = runs_here(), Ties(board.data)
    recorded = [r for r in runs if r["kind"] == "owner" or r["kind"] == "complete" and r.get("checked")]
    last, out = recorded[-1] if recorded else None, []
    if last and last["kind"] == "owner":
        out.append(f"last check: partial, on the owner's word, on {last['date']} ({last['commit'][:12]}): \"{last['owner']}\"")
    elif last and ended(last) and not run_passed(last):
        out.append(f"last check: not a pass, on {last['date']} ({last['checked'][:12]}); its output: {shown_output(last)}")
    good = next((r for r in reversed(recorded) if r["kind"] == "complete" and check_counts(ties, r, runs)), None)
    if good:
        out.append(f"last complete check: {cost(good)}, on {good['date']} ({good['checked'][:12]}){extras(good)}")
    return out


def one_core() -> bool:
    """Whether the newest two complete checks each held three cores or more and used about one."""
    last = [r for r in runs_here() if r["kind"] == "complete" and r.get("checked") and run_passed(r)][-2:]
    return len(last) == 2 and all(r["held"] >= 3 and r["used"] is not None and r["used"] < 1.2 for r in last)
