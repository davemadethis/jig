"""The checkouts jig makes for a gate, a review or a check."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from jig.base.paths import CHECK, DIR
from jig.base.git import die, exists_at, git, git_common, git_raw, main_root, worktrees_dir
from jig.base.files import file_safe, python, read_text, shell_word
from jig.board.board import Board
from jig.workflows.roles import ran_as, read_tiers, role_settings
from jig.reviews.handoff import handoff_notes
from jig.reviews.steps import last_review, read_blocking

# The checkouts jig makes besides a job's worktree, by the prefix of their folder under
# worktrees_dir(), and the command that makes each. Every one is detached, and the command that
# records what was done in it removes it.
SCRATCH_MAKERS = {"gate": "`jig gate <job>`", "review": "`jig checkout review <job>`",
                  "check": "`jig checkout check [<name>]`", "publisher": "`jig checkout publish <tag>`"}
SCRATCH_PREFIXES = tuple(f"{k}-" for k in SCRATCH_MAKERS)


def gate_scratch(name: str) -> str:
    """Where `jig gate` checks a job out, relative to the primary checkout."""
    return f"{worktrees_dir()}/gate-{file_safe(name)}"


def gate_holds(board: "Board", name: str, where: Path) -> str | None:
    """Why the gate checkout at WHERE doesn't hold the commit job NAME's newest note names, or
    None when it does. A gate's check counts only for that commit: `jig gate` checks it out and
    merges trunk in, so HEAD is the note's commit or a merge whose first parent is."""
    branch = board.branch(name)
    notes = handoff_notes(branch, name)
    m = re.search(r"^Commit: (\w+)", git("show", f"{branch}:{notes[-1]}"), re.M) if notes else None
    if not m:
        return None
    want = git("rev-parse", "-q", "--verify", f"{m.group(1)}^{{commit}}") or m.group(1)
    head = git("rev-parse", "HEAD", cwd=str(where))
    # First parent only of the merge `jig gate` makes: a commit added on top of the note's
    # commit in the checkout has it as first parent too, and holds what no note named.
    merged = git("rev-parse", "-q", "--verify", "HEAD^2", cwd=str(where))
    first = git("rev-parse", "-q", "--verify", "HEAD^1", cwd=str(where)) if merged else ""
    if want in (head, first):
        return None
    return (f"{gate_scratch(name)} holds {head[:12]}, not {want[:12]} that {notes[-1]} names: "
            f"`jig gate {name}`")


def checkout_problem(where: Path, shown: str) -> str | None:
    """Why the checkout at WHERE can't be removed as jig's own (a gate's, a review's, a check's,
    a publish's), or None when it can. jig makes each detached, so a branch checked out there is
    someone's work, and so is anything `git status` shows: a tracked change or an untracked file
    that isn't ignored. Ignored files (a venv, a build) go with it."""
    top = git("rev-parse", "--show-toplevel", cwd=str(where))
    if not top or Path(top).resolve() != where.resolve():
        return f"{shown} is not a checkout jig made: look at it, then delete it"
    branch = git("symbolic-ref", "-q", "--short", "HEAD", cwd=str(where))
    if branch:
        return f"{shown} has branch {branch} checked out, so it isn't jig's own checkout: jig leaves it alone"
    remove = f"`git worktree remove --force {shell_word(shown)}`"
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=str(where)):
        return f"{shown} has a merge in progress: look at it, then {remove}"
    left = [l[3:] for l in git_raw("-c", "core.quotePath=false", "status", "--porcelain",
                                   cwd=str(where)).splitlines() if l.strip()]
    if left:
        # An install in setup.sh can rewrite a tracked lockfile, or leave a file it never ignored.
        return (f"{shown} holds what no commit carries ({', '.join(left)}), from setup.sh, a run or a "
                f"hand edit: copy what matters to a branch, ignore what setup.sh leaves, then {remove}")
    return None


def remove_checkout(where: Path, shown: str) -> str | None:
    """Remove jig's checkout at WHERE once checkout_problem passes, naming the ignored files that
    go with it; the problem, or why git couldn't, when it stays."""
    problem = checkout_problem(where, shown)
    if problem:
        return problem
    ignored = git("ls-files", "--others", "--ignored", "--exclude-standard", "--directory",
                  cwd=str(where)).splitlines()
    # Run from the primary checkout: WHERE may be the folder this command was started in.
    ok = subprocess.run(["git", "worktree", "remove", "--force", str(where)], cwd=str(main_root()),
                        capture_output=True).returncode == 0
    # A folder deleted by hand leaves git's record; prune it so the next gate and update agree.
    git("worktree", "prune", cwd=str(main_root()))
    if not ok or where.exists():
        return f"git couldn't remove {shown}: `git worktree remove --force {shell_word(shown)}`"
    print(f"removed {shown}" + (f", and with it {len(ignored)} ignored file(s) or folder(s): "
                                + ", ".join(ignored[:5]) + (", …" if len(ignored) > 5 else "") if ignored else ""))
    return None


def scratch_path(kind: str, name: str) -> str:
    """Where jig's checkout of KIND (review, check, publisher) for NAME goes, relative to the
    primary checkout."""
    return f"{worktrees_dir()}/{kind}-{file_safe(name)}"


def here_scratch(kind: str) -> tuple[Path, str] | None:
    """(the folder, the name it was made for) when this command runs in jig's KIND checkout."""
    top = git("rev-parse", "--show-toplevel")
    if not top:
        return None
    here = Path(top).resolve()
    if here.parent != (main_root() / worktrees_dir()).resolve() or not here.name.startswith(f"{kind}-"):
        return None
    return here, here.name[len(kind) + 1:]


def end_scratch(where: Path, why: str) -> None:
    """Remove jig's checkout at WHERE, the work in it recorded: the record that ends a step ends
    its checkout, so finishing the step and keeping the checkout can't happen. The shell that ran
    this is left in a folder that's gone, so it says where to go."""
    shown = Path(os.path.relpath(where, main_root())).as_posix()
    os.chdir(main_root())
    problem = remove_checkout(where, shown)
    if problem:
        die(f"{why}, but {problem}")
    print(f"  (it was this command's folder: cd {shell_word(main_root())})")


def cmd_checkout(root: Path, args) -> int:
    """Make the checkout a role works in that isn't a job's own: a review of a job's commit, a
    check of trunk or another commit, a publish of a release tag. Each is detached under
    worktrees_dir(), and the command that records its work removes it."""
    board = Board.load(root)
    trunk = board.trunk
    if args.kind == "review":
        if not args.name or args.name not in board.jobs:
            die(f"`jig checkout review <job>`: {args.name or 'no job named'} is no open job")
        ref, where = args.at or board.branch(args.name), scratch_path("review", args.name)
    elif args.kind == "check":
        ref, where = args.at or trunk, scratch_path("check", args.name or trunk)
    else:
        if not args.name:
            die("`jig checkout publish <tag>`: name the release tag", 2)
        if args.at:
            die("--at goes with review and check: a publish checks out its tag")
        ref, where = f"refs/tags/{args.name}", scratch_path("publisher", args.name)
    commit = git("rev-parse", "-q", "--verify", f"{ref}^{{commit}}")
    if not commit:
        die(f"{ref} names no commit here" + (": fetch it first" if args.kind != "publish" else ""))
    if args.kind == "check" and not exists_at(commit, CHECK):
        print(f"no check: {ref} has none, so there is no checkout to run it in")
        return 0
    # Before the checkout: a setting the tiers map lacks is refused with nothing made.
    packet = (review_packet(root, board, args.name, commit, where, args.tiers)
              if args.kind == "review" and not board.jobs[args.name].get("draft") else "")
    full = main_root() / where
    git("worktree", "prune", cwd=str(main_root()))
    if full.exists():
        problem = remove_checkout(full, where)
        if problem:
            die(f"{problem}, and `jig checkout {args.kind}` again")
    # stderr passes through: the post-checkout hook sets the checkout up, as for a job.
    subprocess.run(["git", "worktree", "add", "--detach", str(full), commit], cwd=str(main_root()),
                   stdout=subprocess.DEVNULL)
    if not full.exists():
        die(f"git worktree add {where} {commit[:12]} failed")
    draft = args.kind == "review" and board.jobs[args.name].get("draft")
    ends = {"review": "`jig reviewed` in the job's worktree" if draft else "`jig reviewed` there",
            "check": "`jig checked` there",
            "publish": f"`jig export --check <public> {args.name}` passing"}[args.kind]
    print(f"{where} holds {commit[:12]} ({ref}); {ends} removes it")
    print(f"Worktree: {where}")
    # A draft's reader gets the draft's sources, which only the session that has them can give.
    if args.kind == "review" and not draft:
        print("\n--- review packet ---\n" + packet)
    return 0


def findings_file(commit: str) -> Path:
    """What the newest review of COMMIT found, in its reviewer's words, for the next packet."""
    return git_common() / "jig" / "findings" / f"{commit}.md"


def delta_commands(since: str, commit: str) -> list[str]:
    """The commands showing what the job did from SINCE to COMMIT, never trunk's work a sync brought."""
    out = []
    for m in git("rev-list", "--reverse", "--first-parent", "--merges", f"{since}..{commit}").splitlines():
        before = git("rev-parse", f"{m}^1")
        if before != since:
            out.append(f"git diff {since[:12]}..{before[:12]}")
        out.append(f"git show --remerge-diff {m[:12]}")
        since = m
    return out + ([f"git diff {since[:12]}..{commit[:12]}"] if since != commit else [])


def review_packet(root: Path, board: "Board", name: str, commit: str, where: str, tiers_file: str | None) -> str:
    """What a reviewer of job NAME is given, made from records alone. The builder passes it on as it
    is, with only its checks' output and its list of changed tests under it, so no account of the
    session that built the work reaches the review."""
    chain = git("rev-list", "--first-parent", commit, f"^{board.trunk}", "--").splitlines()
    last = last_review(chain) if last_review(chain, "full") else None
    setting = role_settings(board.data)[0]["reviewer"]
    model, effort = ran_as(setting, read_tiers(tiers_file))
    whole = f"git diff {board.trunk}...{commit[:12]}"
    out = [f"running {model} at {effort}",
           "If your own model is another family than this line's (the id with its version dropped), "
           "reply with only your running line and stop.",
           f"Run /jig:reviewer ({'review-change' if last else 'review-work'}) on job {name}.",
           f"Checkout: {main_root() / where} (at {commit[:12]}; edit nothing there)",
           f"Spec: {board.jobs[name].get('spec') or '(none)'}", "Rules: AGENTS.md", "Diff:"]
    if last:
        out += [f"  {c}" for c in delta_commands(last[0], commit)] or ["  (nothing since the last review)"]
        out.append(f"The whole diff, only if the delta changes what the findings don't name: {whole}")
        kept = findings_file(last[0])
        said = read_text(kept).strip() if kept.is_file() else "(their text wasn't recorded)"
        out += [f"Previous review, of {last[0][:12]}, {read_blocking(last[1])} blocking:",
                *(f"  {l}".rstrip() for l in said.splitlines())]
    else:
        out.append(f"  {whole}")
    tiers = f" --tiers {shell_word(Path(tiers_file).resolve())}" if tiers_file else ""
    out += ["Record your verdict yourself, in the checkout, your findings on stdin:",
            f"  {python()} {DIR}/jig.py reviewed{' --change' if last else ''} --tier {setting['tier']} "
            f"--effort {setting['effort']} --ran \"<your model> at {effort}\" --blocking <N>{tiers} --findings"]
    return "\n".join(out)


def abandon_gate_merge(where: Path, shown: str) -> str | None:
    """Abort the merge `jig gate` started in its checkout, then remove it by the one check."""
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=str(where)):
        git("merge", "--abort", cwd=str(where))
    return remove_checkout(where, shown)


def remove_gate_scratch(name: str, why: str) -> None:
    """Remove the job's gate checkout once it is spent. jig made it, so jig removes it: a
    printed remove command was run by nobody."""
    scratch = gate_scratch(name)
    where = main_root() / scratch
    git("worktree", "prune")
    if not where.exists():
        return
    problem = remove_checkout(where, scratch)
    if problem:
        die(f"{problem}, and {why} again")
