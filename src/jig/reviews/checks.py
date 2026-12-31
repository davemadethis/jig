"""What the recorded complete checks say: which commit one counts for, and what a batch owes."""
from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path

from jig.base.paths import CHECK, NO_CHECK
from jig.base.git import die, exists_at, git, main_root
from jig.board.board import Board
from jig.reviews.checkouts import end_scratch, gate_holds, gate_scratch, here_scratch
from jig.reviews.runs import (
    by_tree, ended, failed_tests, kept_dir, log_event, newest_complete, run_passed)


def complete_checks() -> dict[str, dict]:
    """The complete check that counts for each tree it counts for, in the order they ran: the
    newest on those files, recorded by `jig checked`, passed with no step skipped, and with no
    test failing on them since. It is what a gate or a release takes."""
    out = {}
    for tree, runs in by_tree().items():
        r = newest_complete(runs)
        if r and r.get("checked") and run_passed(r) and not r["skipped"] and not failed_tests(runs):
            out[tree] = r
    return dict(sorted(out.items(), key=lambda e: e[1]["run"]))


def check_at(commit: str) -> dict | None:
    """The complete check that counts for COMMIT's files."""
    return complete_checks().get(tree_of(commit))


def tree_of(commit: str) -> str:
    return git("rev-parse", "-q", "--verify", f"{commit}^{{tree}}")


def check_due(board: Board, name: str) -> bool:
    """Whether job NAME's gate has a check to run: trunk's, or the first one, which the job adds.
    One the job only started with is gone once it takes in the trunk that removed it."""
    branch = board.branch(name)
    return bool(exists_at(board.trunk, CHECK) or exists_at(branch, CHECK)
                and not exists_at(git("merge-base", board.trunk, branch), CHECK))


def check_removed(trunk: str, name: str, rev: str) -> str:
    """Why REV, job NAME's, can't be gated: it deletes the check TRUNK has, which would skip it.
    A repo with nothing to check has none on trunk, so the owner's removal is made there."""
    if not exists_at(trunk, CHECK) or not git("diff", "--name-only", "--no-renames", "--diff-filter=D",
                                       f"{trunk}...{rev}", "--", f":(top){CHECK}"):
        return ""
    return (f"job {name} removes {CHECK}, which {trunk} has, so its complete check can't run: put it back. "
            f"If the repo is to have no check, the owner decides: remove it on {trunk}, then `jig sync` in the job")


def steps_not_run(commit: str) -> str:
    """The steps the newest complete check of COMMIT's files skipped, when it passed without them and
    `jig checked` recorded it."""
    r = newest_complete(by_tree().get(tree_of(commit), []))
    return "; ".join(r["skipped"]) if r and r.get("checked") and run_passed(r) else ""


def last_checked_on(rev: str) -> str | None:
    """The newest commit on REV's first-parent line that a complete check counts for."""
    have = complete_checks()
    # `--` on every call naming trunk: a branch named like a folder (firmware's main/) is
    # otherwise ambiguous to git, which fails, and git() reads that as nothing found.
    for line in git("-c", "log.showSignature=false", "log", "--first-parent", "--format=%H %T", rev, "--").splitlines():
        commit, tree = line.split()
        if tree in have:
            return commit
    return None


def batch_merges(trunk: str) -> list[tuple[str, str]]:
    """The first-parent merges on TRUNK since its last complete check whose job's check was
    owed by the batch (`Check: batch`), oldest first, as (commit, subject)."""
    since = last_checked_on(trunk)
    out = []
    for line in git("log", "--first-parent", "--merges", "--reverse", "--format=%H%x09%s%x09%(trailers:key=Check,valueonly,separator=%x2C)",
                    f"{since}..{trunk}" if since else trunk, "--").splitlines():
        c, subject, check = (line.split("\t") + ["", ""])[:3]
        if check.strip() == "batch":
            out.append((c, subject))
    return out


def gate_job(root: Path) -> None:
    """Refuse a check recorded in a job's gate checkout that doesn't hold the commit the job's
    newest note names: `jig mark gated` and `jig merge` would read it as covering that note."""
    here = Path(git("rev-parse", "--show-toplevel") or ".").resolve()
    board = Board.load(root)
    for name in board.jobs:
        if here == (main_root() / gate_scratch(name)).resolve():
            stale = gate_holds(board, name, here)
            if stale:
                die(f"nothing recorded: {stale}, and run the complete check in the new checkout")
            return


def cmd_checked(root: Path, args) -> int:
    """Record the newest complete check that ran on HEAD's files, as `jig queue --full` saved it, and
    say how it went; with --trace, how to find the merge that broke trunk since its last recorded
    one. It never runs a check, and takes no one's word for one."""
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
        good = last_checked_on("HEAD")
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
    runs = by_tree().get(tree_of(head), [])
    r = newest_complete(runs)
    if not r:
        die(f"nothing recorded: no complete check has run on the files of {head[:12]}: `jig queue --full` here runs it")
    if not ended(r):
        die(f"nothing recorded: the complete check of {head[:12]} is still running, or was stopped before its end")
    log_event({"run": r["run"], "checked": head})
    where = shown_output(r)
    if not run_passed(r):
        why = f"failed (exit {r['exit']})" if r["exit"] else "no pass, since a file changed while it ran"
        print(f"checked {head[:12]}: {why}, {cost(r)}. Its output: {where}")
        return 1
    if bad := failed_tests(runs):
        print(f"checked {head[:12]}: no pass, since {', '.join(bad)} failed on the same files after it. Its output: {where}")
        return 1
    print(f"checked {head[:12]}: passed, {cost(r)}"
          + (f", not complete. Not run: {'; '.join(r['skipped'])}" if r["skipped"] else ""))
    # A check's checkout is spent once its run is recorded; a gate's waits for `jig mark gated`.
    if co := here_scratch("check"):
        end_scratch(co[0], f"checked {head[:12]}")
    return 0


def cost(run: dict) -> str:
    """What RUN took: its seconds, and the cores it held and used where the system says."""
    return f"{run['seconds']}s" + (f", held {run['held']} cores, used {run['used']} on average"
                                   if run["used"] is not None else "")


def shown_output(run: dict) -> str:
    """The path of RUN's kept output, from the primary checkout."""
    return Path(os.path.relpath(kept_dir() / f"{run['run']}.out", main_root())).as_posix()


def check_lines() -> list[str]:
    """`jig status`'s lines on the complete check: the newest one recorded, when it doesn't count,
    and the last that does, which is what one costs here."""
    recorded = [r for runs in by_tree().values() for r in runs if r["kind"] == "complete" and r.get("checked")]
    last = max(recorded, key=lambda r: r["run"], default=None)
    out = []
    if last and ended(last) and not run_passed(last):
        out.append(f"last check: not a pass, on {last['date']} ({last['checked'][:12]}); its output: {shown_output(last)}")
    elif last and last["skipped"]:
        out.append(f"last check: not complete, on {last['date']} ({last['checked'][:12]}); not run: {'; '.join(last['skipped'])}")
    if good := list(complete_checks().values()):
        r = good[-1]
        out.append(f"last complete check: {cost(r)}, on {r['date']} ({r['checked'][:12]})")
    return out


def one_core() -> bool:
    """Whether the newest two complete checks each held three cores or more and used about one."""
    last = list(complete_checks().values())[-2:]
    return len(last) == 2 and all(r["held"] >= 3 and r["used"] is not None and r["used"] < 1.2 for r in last)
