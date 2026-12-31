"""The record of complete checks."""
from __future__ import annotations

import shlex
import subprocess
import sys
from datetime import date
from pathlib import Path

from jig.base.paths import CHECK, NO_CHECK, skipped_file
from jig.base.git import die, exists_at, git, main_root
from jig.base.files import read_text
from jig.board.board import Board
from jig.workflows.roles import role_settings
from jig.reviews.checkouts import end_scratch, gate_holds, gate_scratch, here_scratch


def checked_log() -> Path:
    """Where `jig checked` records each complete check: shared by every worktree, so a record
    made in the gate's checkout is read from trunk's, and never committed."""
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / "jig" / "checked.log"


def checked_records() -> list[dict]:
    """Every recorded run of the complete check, oldest first, with the optional steps it skipped."""
    log = checked_log()
    out = []
    for line in (read_text(log).splitlines() if log.exists() else []):
        f = line.split("\t")
        # A sixth field is a CI run's URL, from when a complete check could run on GitHub Actions.
        # A seventh is the optional steps that didn't run: that run isn't complete.
        if len(f) in (5, 6, 7) and all(x.isdigit() for x in f[1:4]):
            out.append({"commit": f[0], "tier": int(f[1]), "effort": int(f[2]),
                        "seconds": int(f[3]), "date": f[4], "url": f[5] if len(f) > 5 else "",
                        "not_run": f[6] if len(f) > 6 else ""})
    return out


def complete_records() -> list[dict]:
    """The recorded runs that ran every step, oldest first: what a gate or a release takes."""
    return [r for r in checked_records() if not r["not_run"]]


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
    """The steps COMMIT's newest recorded run skipped, when no run of it is complete."""
    runs = [r["not_run"] for r in checked_records() if r["commit"] == commit]
    return runs[-1] if runs and all(runs) else ""


def last_checked_on(rev: str) -> str | None:
    """The newest commit on REV's first-parent line that has a complete check recorded."""
    have = {r["commit"] for r in complete_records()}
    # `--` on every call naming trunk: a branch named like a folder (firmware's main/) is
    # otherwise ambiguous to git, which fails, and git() reads that as nothing found.
    for c in git("rev-list", "--first-parent", rev, "--").splitlines():
        if c in have:
            return c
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
    """Record that the complete check passed on HEAD, and the steps it skipped; with --trace, how to find the merge that
    broke trunk since its last recorded one. jig records and prints; it never runs a check."""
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
    if args.tier is None or args.effort is None or args.seconds is None:
        die("usage: jig checked --tier N --effort N --seconds S, or jig checked --trace [command]", 2)
    head = git("rev-parse", "HEAD")
    if not head:
        die("no commit to record")
    if not (root / CHECK).is_file():
        if exists_at(trunk := Board.load(root).trunk, CHECK):
            die(f"nothing recorded: there is no {CHECK} here, and {trunk} has one")
        print(f"{NO_CHECK}, so nothing is recorded")
        return 0
    gate_job(root)
    left = skipped_file()
    not_run = "; ".join(" ".join(l.split()) for l in read_text(left, errors="replace").splitlines() if l.strip()) \
        if left.is_file() else ""
    log = checked_log()
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"{head}\t{args.tier}\t{args.effort}\t{args.seconds}\t{date.today().isoformat()}"
                + (f"\t\t{not_run}" if not_run else "") + "\n")
    print(f"checked {head[:12]}: tier {args.tier}, effort {args.effort}, {args.seconds}s"
          + (f", not complete. Not run: {not_run}" if not_run else ""))
    step = role_settings(Board.load(root).data)[0]["checker"]
    if (args.tier, args.effort) != (step["tier"], step["effort"]):
        print(f"warning: recorded tier {args.tier}, effort {args.effort}; the check step is "
              f"tier {step['tier']}, effort {step['effort']}", file=sys.stderr)
    # A check's checkout is spent once its run is recorded; a gate's waits for `jig mark gated`.
    if co := here_scratch("check"):
        end_scratch(co[0], f"checked {head[:12]}")
    return 0
